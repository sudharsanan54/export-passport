export default defineNuxtConfig({
  compatibilityDate: '2026-12-01',
  modules: ['@nuxt/eslint'],
  telemetry: false,
  devtools: { enabled: false },
  css: [
    '@fontsource-variable/saira',
    '@fontsource-variable/big-shoulders-stencil',
    '~/assets/main.css',
  ],
  app: {
    head: {
      htmlAttrs: { lang: 'en' },
      meta: [{ name: 'theme-color', content: '#083f3d' }],
      link: [{ rel: 'icon', type: 'image/svg+xml', href: '/favicon.svg' }],
    },
  },
  // Keeps styles in files, so the content policy can forbid inline ones.
  features: { inlineStyles: false },
  routeRules: {
    '/': { prerender: true },
    '/**': {
      headers: {
        'Permissions-Policy': 'camera=(), geolocation=(), microphone=()',
        'Referrer-Policy': 'no-referrer',
        'Strict-Transport-Security': 'max-age=31536000',
        'X-Content-Type-Options': 'nosniff',
        'X-Frame-Options': 'DENY',
      },
    },
  },
  typescript: { strict: true },
  eslint: { config: { stylistic: false } },
})
