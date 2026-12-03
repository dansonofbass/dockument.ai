import { test, expect } from "@playwright/test";
import path from "node:path";
test("BYOK upload is explicit and key is transient", async ({ page }, info) => {
  const transmissions: string[] = [];
  page.on("request", (r) => {
    if (r.method() === "POST") transmissions.push(r.url());
  });
  await page.goto("/documents");
  await expect(
    page.getByRole("heading", { name: "Review a contract", exact: true }),
  ).toBeVisible();
  await page
    .getByLabel("Your API key", { exact: true })
    .fill("browser-test-key-only");
  await page
    .locator("input[type=file]")
    .setInputFiles(path.resolve("public/samples/contract.pdf"));
  expect(transmissions).toEqual([]);
  await page
    .getByRole("button", { name: "Upload and read PDF text", exact: true })
    .click();
  await expect(page.getByRole("status")).toContainText(
    "Native PDF text parsed",
  );
  await expect(page.locator('canvas[data-rendered="true"]')).toBeVisible();
  expect(transmissions.every((u) => u.endsWith("/public/parse"))).toBeTruthy();
  expect(
    await page.evaluate(() => ({
      local: localStorage.length,
      session: sessionStorage.length,
    })),
  ).toEqual({ local: 0, session: 0 });
  await page.getByRole("button", { name: "Disconnect and clear key" }).click();
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= window.innerWidth,
    ),
  ).toBeTruthy();
  const checkbox = page.locator(".consent input").first();
  expect((await checkbox.boundingBox())!.width).toBeLessThanOrEqual(24);
  await expect(page.getByLabel("Your API key", { exact: true })).toHaveValue(
    "",
  );
  await page.screenshot({
    path: `../../design/screenshots/v3-byok-${info.project.name}.png`,
    fullPage: true,
  });
});
test("private page redirects and direct API rejects anonymous access", async ({
  page,
}) => {
  await page.goto("/admin");
  await expect(page).toHaveURL(/\/admin\/login/);
  expect((await page.request.get("/api/v1/admin/settings")).status()).toBe(401);
});
