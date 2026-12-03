import { test, expect } from "@playwright/test";
import {ownerLogin} from "./support";
test("API loading and failure states are visible", async ({ page }) => {
  let release!: () => void;
  const gate = new Promise<void>((resolve) => {
    release = resolve;
  });
  await page.route("**/api/v1/documents?*", async (route) => {
    await gate;
    await route.fulfill({
      status: 503,
      json: { detail: "Verification API unavailable" },
    });
  });
  await ownerLogin(page);
  await page.goto("/admin/documents");
  await page.getByText("Self-hosted native / optional OCR workspace",{exact:true}).click();
  await expect(
    page.getByRole("heading", { name: "Your documents." }),
  ).toBeVisible();
  await expect(
    page.getByText("No documents yet. Upload a PDF to begin."),
  ).toHaveCount(0);
  release();
  await expect(page.locator("p[role=alert]")).toContainText(
    "Verification API unavailable",
  );
});
test("missing review identifier has a recovery message", async ({ page }) => {
  await page.goto("/documents/review");
  await expect(
    page.getByText("Select a document from the workspace."),
  ).toBeVisible();
});
