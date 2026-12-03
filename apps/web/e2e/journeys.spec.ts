import { test, expect } from "@playwright/test";
import path from "node:path";
import {ownerLogin} from "./support";
test("landing, sample evidence and export", async ({ page }, testInfo) => {
  await page.goto("/");
  await expect(
    page.getByRole("heading", { name: "From contracts to structured data." }),
  ).toBeVisible();
  await expect(page.getByText("Source verified", { exact: true })).toBeVisible();
  await page.screenshot({
    path: `../../design/screenshots/landing-${testInfo.project.name}.png`,
    fullPage: true,
  });
  await page
    .getByRole("link", { name: "Try a sample contract", exact: true })
    .click();
  await page.waitForURL("**/playground");
  await expect(
    page.getByText("Source verified", { exact: true }),
  ).toBeVisible();
  await page.getByLabel("Extracted category").selectOption("2");
  await page.getByRole("tab", { name: "JSON", exact: true }).click();
  await expect(page.locator("pre.json")).toContainText("source_verified");
  const download = page.waitForEvent("download");
  await page.getByRole("button", { name: "Export sample JSON" }).click();
  expect((await download).suggestedFilename()).toBe("sample-results.json");
  await page.screenshot({
    path: `../../design/screenshots/playground-${testInfo.project.name}.png`,
    fullPage: true,
  });
});
test("upload, process, review and export", async ({ page }) => {
  await ownerLogin(page);
  await page.goto("/admin/documents");
  await page.getByText("Self-hosted native / optional OCR workspace",{exact:true}).click();
  const registration = page.waitForResponse(response => response.request().method() === "POST" && response.url().endsWith("/api/v1/documents"));
  await page
    .getByRole("heading",{name:"Your documents.",exact:true}).locator("..").locator("input[type=file]")
    .setInputFiles(path.resolve("public/samples/contract.pdf"));
  const uploaded = await (await registration).json();
  // Checksum deduplication preserves the first stored filename; follow the actual document ID.
  const link = page.locator(`a[href="/documents/review?id=${uploaded.id}"]`);
  await expect(link).toBeVisible();
  await link.click();
  await page.waitForURL("**/documents/review?id=*");
  await expect(page.locator('canvas[data-rendered="true"]')).toBeVisible();
  await page
    .getByRole("combobox", { name: "Extraction", exact: true })
    .selectOption("baseline");
  await page.getByRole("button", { name: "Process / retry" }).click();
  await expect(page.getByRole("status")).toContainText("completed", {
    timeout: 30000,
  });
  await page.getByLabel("Category filter").fill("governing law");
  const result = page.locator(".result-card");
  await expect(result).toHaveCount(1);
  await result.getByLabel("Reviewed value").fill("New York");
  await result.getByRole("button", { name: "Save edit" }).click();
  await expect(result).toContainText("human review edited");
  await page.reload();
  await page.getByLabel("Category filter").fill("governing law");
  await expect(
    page.locator(".result-card").getByLabel("Reviewed value"),
  ).toHaveValue("New York");
  await result.getByRole("button", { name: "View page 1" }).click();
  const download = page.waitForEvent("download");
  await page.getByRole("button", { name: "CSV", exact: true }).click();
  expect((await download).suggestedFilename()).toBe("results.csv");
});
test("responsive widths do not overflow", async ({ page }) => {
  for (const width of [320, 375, 768, 1024, 1440]) {
    await page.setViewportSize({ width, height: 900 });
    await page.goto("/");
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= window.innerWidth,
      ),
    ).toBeTruthy();
  }
});
