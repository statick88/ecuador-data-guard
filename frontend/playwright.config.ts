/**
 * Playwright Configuration for E2E Tests.
 *
 * Configures Playwright for E2E testing with
 * chromium, firefox, and webkit.
 *
 * Author: Ecuador Data Guard Team
 * Version: 1.0.0
 */

import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  // Test directory
  testDir: './tests/e2e',

  // Fully parallelize tests
  fullyParallel: true,

  // Fail tests on flakiness
  forbidOnly: !!process.env.CI,

  // Retry failures
  retries: process.env.CI ? 2 : 0,

  // Workers for parallelization
  workers: process.env.CI ? 1 : undefined,

  // Reporter
  reporter: [
    ['html', { outputFolder: 'playwright-report' }],
    ['list'],
    ['json', { outputFile: 'test-results.json' }],
  ],

  // Shared settings for all projects
  use: {
    // Base URL for tests
    baseURL: 'http://localhost:3000',

    // Trace collection
    trace: 'on-first-retry',

    // Screenshot on failure
    screenshot: 'only-on-failure',

    // Video on failure
    video: 'retain-on-failure',

    // Action timeout
    actionTimeout: 10000,

    // Navigation timeout
    navigationTimeout: 30000,

    // Test ID attribute
    testIdAttribute: 'data-testid',
  },

  // Projects for different browsers
  projects: [
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'] },
    },
    {
      name: 'firefox',
      use: { ...devices['Desktop Firefox'] },
    },
    {
      name: 'webkit',
      use: { ...devices['Desktop Safari'] },
    },
    // Mobile tests
    {
      name: 'mobile-chrome',
      use: { ...devices['Pixel 5'] },
    },
    {
      name: 'mobile-safari',
      use: { ...devices['iPhone 12'] },
    },
  ],

  // Web server configuration
  webServer: {
    command: 'npm run dev',
    url: 'http://localhost:3000',
    reuseExistingServer: !process.env.CI,
    timeout: 120000,
  },

  // Folder for artifacts
  outputDir: 'test-results/',

  // Snapshot directory
  snapshotDir: 'tests/snapshots',

  // Update snapshots
  updateSnapshots: 'missing',
});
