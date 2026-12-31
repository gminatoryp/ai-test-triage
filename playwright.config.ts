import { defineConfig } from '@playwright/test';

// The fault runner sets BASE_URL and starts the store itself.
const baseURL = process.env.BASE_URL ?? 'http://localhost:4300';

export default defineConfig({
  testDir: './tests',
  fullyParallel: true,
  workers: 4,
  retries: 1, // one retry is enough to tell "flaky" from "always fails"
  timeout: 15_000,
  expect: { timeout: 3_000 },
  use: { baseURL, actionTimeout: 4_000, navigationTimeout: 5_000 },
  reporter: [['list'], ['json', { outputFile: process.env.RESULTS_FILE ?? 'test-results/results.json' }]],
  webServer: process.env.BASE_URL
    ? undefined
    : { command: 'npm run store', url: baseURL, reuseExistingServer: !process.env.CI },
});
