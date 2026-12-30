import { contentPolicy } from '../utils/content-policy'

// In the page itself, not a header: Netlify's headers can't differ for each built page,
// and Nuxt's small start-up script needs its own hash.
export default defineNitroPlugin((nitro) => {
  if (import.meta.dev) return
  nitro.hooks.hook('render:html', (html) => {
    const everything = [html.head, html.bodyPrepend, html.body, html.bodyAppend].flat().join('')
    html.head.unshift(
      `<meta http-equiv="Content-Security-Policy" content="${contentPolicy(everything)}">`,
    )
  })
})
