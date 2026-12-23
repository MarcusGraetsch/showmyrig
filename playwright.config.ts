import { defineConfig, devices } from "@playwright/test";

export default defineConfig({
  testDir: "./packages/web/e2e",
  timeout: 30_000,
  use: { ...devices["Desktop Chrome"], baseURL: "http://127.0.0.1:4173", headless: true, executablePath: "/snap/bin/chromium", launchOptions: { args: ["--no-sandbox"] } },
  webServer: { command: "corepack pnpm --filter @showmyrig/web preview", url: "http://127.0.0.1:4173", reuseExistingServer: false, timeout: 30_000 }
});
