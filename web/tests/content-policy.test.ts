import { expect, test } from 'vitest'
import { contentPolicy } from '../server/utils/content-policy'

test('only the inline scripts in the page are allowed', () => {
  const policy = contentPolicy(
    '<script>alert(1)</script><script type="module" src="/_nuxt/a.js"></script>',
  )
  // printf 'alert(1)' | openssl dgst -sha256 -binary | base64
  expect(policy).toContain(
    "script-src 'self' 'sha256-bhHHL3z2vDgxUt0W3dWQOrprscmda2Y5pLsLg4GF+pI=';",
  )
  expect(policy).not.toContain('unsafe')
})
