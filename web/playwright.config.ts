import { defineConfig, devices } from '@playwright/test'

const live = process.env.SITE_URL

// Locally: `NITRO_PRESET=node-server npm run build` first, and the API from api/compose.yaml.
export default defineConfig({
  testDir: 'e2e',
  forbidOnly: !!process.env.CI,
  timeout: live ? 180_000 : 30_000,
  use: {
    baseURL: live ?? 'http://localhost:4173',
    launchOptions: { executablePath: process.env.CHROMIUM_PATH },
  },
  projects: [
    { name: 'desktop', use: { ...devices['Desktop Chrome'] } },
    { name: 'phone', use: { ...devices['Pixel 7'] } },
  ],
  webServer: live
    ? undefined
    : [
        { command: 'node .output/server/index.mjs', port: 3000, env: { PORT: '3000' } },
        { command: 'node e2e/gateway.mjs', port: 4173 },
      ],
})
