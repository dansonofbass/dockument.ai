import { test, expect } from "@playwright/test";
import path from "node:path";
import {ownerLogin} from "./support";
test("real scanned PDF, durable OCR and geometry navigation", async ({
  page,
}, testInfo) => {
  test.skip(
    process.env.RUN_LAYOUT_E2E !== "1",
    "Requires native Docling/Tesseract services and local models",
  );
  test.setTimeout(180000);
  await ownerLogin(page);
  await page.goto("/admin/documents");
  await page.getByText("Self-hosted native / optional OCR workspace",{exact:true}).click();
  await page
    .getByRole("heading",{name:"Your documents.",exact:true}).locator("..").locator("input[type=file]")
    .setInputFiles(
      path.resolve("../../data/fixtures/synthetic/scanned-contract.pdf"),
    );
  await page
    .getByRole("link", { name: "scanned-contract.pdf", exact: true })
    .click();
  await page.waitForURL("**/documents/review?id=*");
  await page
    .getByRole("combobox", { name: "Extraction", exact: true })
    .selectOption("baseline");
  await page.getByRole("button", { name: "Process / retry" }).click();
  await expect(page.getByRole("status")).toContainText("completed", {
    timeout: 150000,
  });
  await page.getByLabel("Category filter").fill("governing law");
  await page.getByRole("button", { name: "View page 1", exact: true }).click();
  await expect(
    page.getByLabel("Verified source block highlight"),
  ).toBeVisible();
  await expect(page.locator("canvas[data-rendered=true]")).toBeVisible();
  await page.screenshot({
    path: `../../design/screenshots/ocr-review-${testInfo.project.name}.png`,
    fullPage: true,
  });
});
test("repository links, fonts and saved evaluation run", async ({ page }) => {
  await page.goto("/");
  await expect(
    page.locator(
      'header a[href="https://github.com/dansonofbass/dockument.ai"]',
    ),
  ).toHaveText("GitHub");
  await expect(
    page.locator(
      'footer a[href="https://github.com/dansonofbass/dockument.ai"]',
    ),
  ).toBeVisible();
  expect(
    await page.locator("body").evaluate((e) => getComputedStyle(e).fontFamily),
  ).toContain("Ubuntu");
  await page.goto("/evaluations");
  await page
    .getByLabel("Saved run")
    .selectOption("baseline-full-test-structure.json");
  await expect(
    page.getByText("102 contracts · 4182 questions.", { exact: false }),
  ).toBeVisible();
});
