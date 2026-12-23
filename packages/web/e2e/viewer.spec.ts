import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import fs from "node:fs/promises";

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

test("downloads valid SVG, PNG, prompt and public JSON artifacts", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("button", { name: "Load OpenClaw example" }).click();
  const [svgDownload] = await Promise.all([page.waitForEvent("download"), page.getByRole("button", { name: "SVG" }).click()]);
  assertFilename(svgDownload.suggestedFilename(), "showmyrig-architecture.svg");
  const svg = await fs.readFile(await svgDownload.path(), "utf8");
  expect(svg).toContain("<svg");
  expect(svg).toContain("Local cluster");

  const [pngDownload] = await Promise.all([page.waitForEvent("download"), page.getByRole("button", { name: "PNG" }).click()]);
  assertFilename(pngDownload.suggestedFilename(), "showmyrig-architecture.png");
  const png = await fs.readFile(await pngDownload.path());
  expect(png.subarray(0, 8).toString("hex")).toBe("89504e470d0a1a0a");

  await page.getByRole("button", { name: "Export prompt" }).click();
  const [promptDownload] = await Promise.all([page.waitForEvent("download"), page.getByRole("button", { name: "Download" }).click()]);
  assertFilename(promptDownload.suggestedFilename(), "showmyrig-full.md");
  expect(await fs.readFile(await promptDownload.path(), "utf8")).toContain("ShowMyRig execution prompt");

  await page.getByRole("button", { name: "Public share review" }).click();
  await page.getByRole("checkbox").check();
  const [publicDownload] = await Promise.all([page.waitForEvent("download"), page.getByRole("button", { name: "Download public JSON" }).click()]);
  assertFilename(publicDownload.suggestedFilename(), "showmyrig-public.json");
  expect(JSON.parse(await fs.readFile(await publicDownload.path(), "utf8")).meta.mode).toBe("public");
});

function assertFilename(actual: string, expected: string) { expect(actual).toBe(expected); }

test.describe("mobile viewer", () => {
  test.use({ viewport: { width: 390, height: 844 } });
  test("keeps core controls usable on a mobile viewport", async ({ page }) => {
    await page.goto("/");
    await page.getByRole("button", { name: "Load OpenClaw example" }).click();
    await page.getByRole("button", { name: "Workflow view" }).click();
    await expect(page.getByRole("button", { name: "Export prompt" })).toBeVisible();
    await expect(page.getByText("Detected RAG:")).toBeVisible();
  });
});

test("has no critical or serious accessibility violations on the main viewer", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("button", { name: "Load OpenClaw example" }).click();
  const results = await new AxeBuilder({ page }).analyze();
  const severe = results.violations.filter((violation) => ["critical", "serious"].includes(violation.impact ?? ""));
  expect(severe, severe.map((violation) => `${violation.id}: ${violation.help}`).join("\n")).toEqual([]);
});

test("core actions are reachable by keyboard", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("button", { name: "Load OpenClaw example" }).focus();
  await expect(page.getByRole("button", { name: "Load OpenClaw example" })).toBeFocused();
  await page.keyboard.press("Tab");
  await expect(page.getByRole("button", { name: "Auto layout" })).toBeFocused();
  await page.keyboard.press("Tab");
  await expect(page.getByRole("button", { name: "Workflow view" })).toBeFocused();
});
