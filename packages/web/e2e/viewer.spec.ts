import { test, expect } from "@playwright/test";

test("loads a local rig and supports IST/SOLL editing", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("button", { name: "Load OpenClaw example" }).click();
  await expect(page.getByText("Local cluster")).toBeVisible();
  await page.getByRole("button", { name: "Fork IST → SOLL" }).click();
  await page.getByRole("button", { name: "+ Node" }).click();
  await expect(page.getByText("New component")).toBeVisible();
  await page.getByRole("button", { name: "Show diff" }).click();
  await expect(page.getByText(/IST → SOLL:/)).toBeVisible();
  await expect(page.getByText("+ 1 added")).toBeVisible();
});

test("opens prompt and public-share review panels", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("button", { name: "Load OpenClaw example" }).click();
  await page.getByRole("button", { name: "Export prompt" }).click();
  await expect(page.getByText("AI-agent execution prompt")).toBeVisible();
  await expect(page.getByText("ShowMyRig execution prompt")).toBeVisible();
  await page.getByRole("button", { name: "Public share review" }).click();
  await expect(page.getByRole("heading", { name: "Public Share Review" })).toBeVisible();
  await expect(page.getByText(/Review every change before download/i)).toBeVisible();
});

test("switches to workflow view and exposes graph exports", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("button", { name: "Load OpenClaw example" }).click();
  await page.getByRole("button", { name: "Workflow view" }).click();
  await expect(page.getByText("Detected RAG:")).toBeVisible();
  await expect(page.getByRole("button", { name: "Download Mermaid" })).toBeVisible();
  await expect(page.getByRole("button", { name: "SVG" })).toBeVisible();
  await expect(page.getByRole("button", { name: "PNG" })).toBeVisible();
});
