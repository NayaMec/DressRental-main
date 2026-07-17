import { PlaywrightTestConfig, devices } from '@playwright/test'
import dotenv from 'dotenv'

/**
 * Read environment variables from file.
 * https://github.com/motdotla/dotenv
 */
dotenv.config()

export const timeouts = {
  actionTimeout: 15_000,
  testTimeout: 60_000,
}

const shouldStartWebServer = process.env.PLAYWRIGHT_SKIP_WEBSERVER !== '1'

/**
 * See https://playwright.dev/docs/test-configuration.
 */
const config: PlaywrightTestConfig = {
  testDir: './tests',
  testMatch: /(.+\.)?(test|spec|e2e)\.[jt]s/,
  /* Maximum time one test can run for. */
  timeout: timeouts.testTimeout,
  expect: {
    /**
     * Maximum time expect() should wait for the condition to be met.
     * For example in `await expect(locator).toHaveText();`
     */
    timeout: timeouts.actionTimeout,
  },
  /* Number of workers to run tests on. */
  workers: 2,
  /* Run tests in files in parallel */
  fullyParallel: true,
  /* Fail the build on CI if you accidentally left test.only in the source code. */
  forbidOnly: !!process.env.CI,
  /* Reporter to use. See https://playwright.dev/docs/test-reporters */
  reporter: [
    ['html', { open: 'never' }],
    process.env.CI ? ['github', 'junit'] : ['line'],
  ],
  /* Shared settings for all the projects below. See https://playwright.dev/docs/api/class-testoptions. */
  use: {
    /* Maximum time each action such as `click()` can take. Defaults to 0 (no limit). */
    actionTimeout: timeouts.actionTimeout,

    /* Collect trace when retrying the failed test. See https://playwright.dev/docs/trace-viewer */
    trace: 'retain-on-failure',
    baseURL: 'http://127.0.0.1:3000',
  },

  /* Folder for test artifacts such as screenshots, videos, traces, etc. */
  outputDir: 'playwright-output/',

  /* Extensions only work in Chrome / Chromium. */
  projects: [
    { name: 'setup', testMatch: /.*\.setup\.ts/ },
    {
      name: 'chromium',
      use: {
        ...devices['Desktop Chrome'],
      },
      dependencies: ['setup'],
    },
  ],
  webServer: shouldStartWebServer
    ? [
        {
          command: 'yarn start',
          port: 3000,
          timeout: 120 * 1000,
          reuseExistingServer: !process.env.CI,
        },
        {
          command: 'docker compose -f ../docker-compose.full.yml up -d db app',
          url: 'http://localhost:8000/admin/login/?next=/admin/',
          timeout: 120 * 1000,
          reuseExistingServer: !process.env.CI,
        },
      ]
    : undefined
}

export default config
