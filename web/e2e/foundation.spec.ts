import AxeBuilder from '@axe-core/playwright'
import { expect, type Page, test } from '@playwright/test'

const live = !!process.env.SITE_URL
const wake = { timeout: live ? 150_000 : 10_000 }

/** Fails the test on any page error or anything the content policy blocks. */
function watch(page: Page) {
  const problems: string[] = []
  page.on('pageerror', (error) => problems.push(error.message))
  page.on('console', (message) => {
    if (/content security policy/i.test(message.text())) problems.push(message.text())
  })
  return problems
}

async function checkLayout(page: Page) {
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([])
  const overflow = await page.evaluate(
    () => document.documentElement.scrollWidth - window.innerWidth,
  )
  expect(overflow).toBeLessThanOrEqual(0)
}

test('the home page loads and finds the server', async ({ page }) => {
  const problems = watch(page)
  await page.goto('/')
  await expect(page).toHaveTitle(/Export Passport/)
  await expect(page.getByRole('heading', { level: 1 })).toBeVisible()
  await expect(page.getByText('The server is ready.')).toBeVisible(wake)
  await checkLayout(page)
  expect(problems).toEqual([])
})

test('a missing mark is said in words', async ({ page }) => {
  await page.goto('/')
  await expect(page.getByRole('article')).toContainText('Missing: Not uploaded')
  await expect(page.getByRole('article')).toContainText('4 of 7 marks painted')
})

test('a sleeping server is explained, and can be tried again', async ({ page }) => {
  await page.clock.install()
  let awake = false
  await page.route('**/api/v1/status', (route) =>
    awake ? route.fulfill({ json: {} }) : route.abort(),
  )
  await page.goto('/')
  await expect(page.getByText('The server is waking up.')).toBeVisible()
  for (let i = 0; i < 30; i++) await page.clock.runFor(5_000)
  await expect(page.getByText('The server is not answering.')).toBeVisible()
  await checkLayout(page)
  awake = true
  await page.getByRole('button', { name: 'Try again' }).click()
  await expect(page.getByText('The server is ready.')).toBeVisible()
})

test('an unknown page says so', async ({ page }) => {
  const problems = watch(page)
  const response = await page.goto('/nothing-here')
  expect(response?.status()).toBe(404)
  await expect(page.getByRole('heading', { name: 'No page at this address' })).toBeVisible()
  await checkLayout(page)
  expect(problems).toEqual([])
  await page.getByRole('link', { name: 'Go to the home page' }).click()
  await expect(page).toHaveURL('/')
})

test('every kind of answer carries security headers', async ({ request }) => {
  for (const path of ['/', '/nothing-here', '/api/v1/nothing']) {
    const response = await request.get(path)
    const headers = response.headers()
    expect(headers['x-content-type-options'], path).toBe('nosniff')
    expect(headers['x-frame-options'], path).toBe('DENY')
    expect(headers['strict-transport-security'], path).toContain('max-age=')
  }
  const api = await request.get('/api/v1/nothing')
  expect(api.status()).toBe(404)
  expect(api.headers()['content-type']).toBe('application/problem+json')
})

test('a cookie survives the round trip, and a visit from another site', async ({ page }) => {
  await page.goto('/')
  await expect(page.getByText('The server is ready.')).toBeVisible(wake)
  const ask = (method: string) =>
    page.evaluate(
      async (method) => (await fetch('/api/v1/session-check', { method })).json(),
      method,
    )
  expect(await ask('GET')).toEqual({ remembered: false })
  expect(await ask('POST')).toEqual({ remembered: true })
  expect(await ask('GET')).toEqual({ remembered: true })

  const [cookie] = await page.context().cookies()
  expect(cookie).toMatchObject({
    name: '__Host-ep_session',
    httpOnly: true,
    secure: true,
    sameSite: 'Lax',
  })

  // Google sign-in returns people this way: a link followed from a different site.
  await page.route('https://elsewhere.example/', (route) =>
    route.fulfill({
      contentType: 'text/html',
      body: `<a href="${new URL('/api/v1/session-check', page.url())}">Back</a>`,
    }),
  )
  await page.goto('https://elsewhere.example/')
  await page.getByRole('link', { name: 'Back' }).click()
  await expect(page.locator('body')).toContainText('"remembered":true')
})
