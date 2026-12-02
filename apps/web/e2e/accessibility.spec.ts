import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
test("accessible primary routes", async ({ page }) => {
  test.setTimeout(90000);
  for (const route of [
    "/",
    "/playground",
    "/documents",
    "/evaluations",
    "/docs",
  ]) {
    await page.goto(route);
    await page.evaluate(() => document.fonts.ready);
    const result = await new AxeBuilder({ page })
      .withTags(["wcag2a", "wcag2aa", "wcag21aa"])
      .analyze();
    expect(
      result.violations.map((v) => ({
        id: v.id,
        nodes: v.nodes.map((n) => n.target),
      })),
      route,
    ).toEqual([]);
  }
});
