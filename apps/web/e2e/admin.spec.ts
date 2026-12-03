import { test, expect } from "@playwright/test";
import { ownerLogin } from "./support";
test("owner can create and checkpoint a real baseline benchmark", async ({
  page,
}, info) => {
  await ownerLogin(page);
  await page.goto("/admin/benchmarks");
  await page
    .getByLabel("Categories", { exact: true })
    .selectOption("governing_law");
  await page
    .getByRole("button", { name: "Create durable draft", exact: true })
    .click();
  await expect(page).toHaveURL(/\/admin\/benchmarks\/[a-f0-9-]+/);
  await page.getByRole("button", { name: "start", exact: true }).click();
  await expect(
    page.getByRole("button", { name: "Run one bounded unit" }),
  ).toBeEnabled();
  await page.getByRole("button", { name: "Run one bounded unit" }).click();
  await expect(page.locator(".notice").first()).toContainText("completed");
  await page.reload();
  await expect(page.locator(".notice").first()).toContainText("completed");
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= window.innerWidth,
    ),
  ).toBeTruthy();
  await page.screenshot({
    path: `../../design/screenshots/v3-admin-${info.project.name}.png`,
    fullPage: true,
  });
});
test("button computed contrast, stable hover and Ubuntu typography", async ({
  page,
}) => {
  await page.goto("/documents");
  const button = page.getByRole("button", { name: "Disconnect and clear key" });
  const before = await button.evaluate((e) => {
    const s = getComputedStyle(e);
    return {
      background: s.backgroundColor,
      color: s.color,
      font: s.fontFamily,
    };
  });
  expect(before.color).toBe("rgb(255, 255, 255)");
  expect(before.font).toContain("Ubuntu");
  await button.hover();
  const after = await button.evaluate((e) => {
    const s = getComputedStyle(e);
    return {
      background: s.backgroundColor,
      color: s.color,
      decoration: s.textDecorationLine,
    };
  });
  expect(after.background).toBe(before.background);
  expect(after.color).toBe(before.color);
  expect(after.decoration).toContain("underline");
  const primary = page.getByRole("button", {
    name: "Upload and read PDF text",
  });
  const ratio = await primary.evaluate((e) => {
    const s = getComputedStyle(e);
    const lum = (v: string) => {
      const a = v
        .match(/\d+/g)!
        .slice(0, 3)
        .map(Number)
        .map((n) => {
          const c = n / 255;
          return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
        });
      return a[0] * 0.2126 + a[1] * 0.7152 + a[2] * 0.0722;
    };
    const a = lum(s.color),
      b = lum(s.backgroundColor);
    return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
  });
  expect(ratio).toBeGreaterThanOrEqual(4.5);
});
