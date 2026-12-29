import { afterEach, beforeEach, expect, test, vi } from 'vitest'
import { type ServerStatus, wakeServer } from '../app/composables/useServerStatus'

const answer = (status: number) => Promise.resolve(new Response(null, { status }))
let seen: ServerStatus[]
const report = (status: ServerStatus) => seen.push(status)

beforeEach(() => {
  seen = []
  vi.useFakeTimers()
})
afterEach(() => {
  vi.useRealTimers()
  vi.unstubAllGlobals()
})

test('a server that is awake is ready at once', async () => {
  vi.stubGlobal('fetch', () => answer(200))
  await wakeServer(report)
  expect(seen).toEqual(['checking', 'ready'])
})

test('a sleeping server shows waking, then ready', async () => {
  const fetch = vi
    .fn()
    .mockRejectedValueOnce(new Error('timeout'))
    .mockReturnValueOnce(answer(503))
    .mockReturnValueOnce(answer(200))
  vi.stubGlobal('fetch', fetch)
  const done = wakeServer(report)
  await vi.runAllTimersAsync()
  await done
  expect(seen).toEqual(['checking', 'waking', 'waking', 'ready'])
})

test('it gives up within two minutes, and tries gently', async () => {
  const fetch = vi.fn(() => Promise.reject(new Error('offline')))
  vi.stubGlobal('fetch', fetch)
  const start = Date.now()
  const done = wakeServer(report)
  await vi.runAllTimersAsync()
  await done
  expect(seen.at(-1)).toBe('unavailable')
  expect(Date.now() - start).toBeLessThanOrEqual(120_000)
  expect(fetch.mock.calls.length).toBeLessThan(20)
})

test('it stops when the page is left', async () => {
  const fetch = vi.fn(() => Promise.reject(new Error('offline')))
  vi.stubGlobal('fetch', fetch)
  let left = false
  const done = wakeServer(report, () => left)
  await vi.advanceTimersByTimeAsync(1_000)
  left = true
  await vi.runAllTimersAsync()
  await done
  expect(fetch).toHaveBeenCalledTimes(1)
})
