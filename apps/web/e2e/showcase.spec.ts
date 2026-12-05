import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import { readFile } from "node:fs/promises";

test("supplied duck logo and favicon are used without changing the artwork", async ({
  page,
  request,
}) => {
  await page.goto("/");
  for (const area of ["header", "footer"]) {
    const logo = page.locator(`${area} .brand-image`);
    await expect(logo).toHaveAttribute("src", "/brand/logo-transparent.png");
    await expect(logo).toHaveAttribute("alt", "dockument.ai");
    expect(
      await logo.evaluate(
        (img: HTMLImageElement) => img.complete && img.naturalWidth === 1672,
      ),
    ).toBe(true);
    const background = await logo
      .locator("..")
      .evaluate((el) => ({
        color: getComputedStyle(el).backgroundColor,
        border: getComputedStyle(el).borderTopWidth,
      }));
    expect(background).toEqual({ color: "rgba(0, 0, 0, 0)", border: "0px" });
  }
  await expect(page.locator('link[rel="icon"]')).toHaveAttribute(
    "href",
    "/brand/favicon-duck.png",
  );
  for (const asset of ["logo-transparent.png", "favicon-duck.png"]) {
    const response = await request.get("/brand/" + asset);
    expect(response.status()).toBe(200);
    expect(response.headers()["content-type"]).toContain("image/png");
    expect(await response.body()).toEqual(
      await readFile("public/brand/" + asset),
    );
  }
});
import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { VerifiedPerformanceComparison } from "../src/components/verified-performance";
import {
  performanceConfiguration,
  verifiedPerformance,
} from "../src/lib/performance";

test("verified comparison fixture is responsive and accessible without publishing scores", async ({
  page,
}, info) => {
  // Isolated in-memory component fixture, never a public application route.
  const comparison = verifiedPerformance({
    ...performanceConfiguration,
    benchmark: {
      status: "verified",
      baselineScore: 60,
      currentScore: 66,
      evidence: {
        reportHref: "/docs/evaluation",
        verifiedOn: "2026-12-05",
        baselineRunId: "synthetic-baseline",
        modelRunId: "synthetic-model",
        scopeLabel: "Synthetic component fixture",
      },
    },
  })!;
  await page.goto("/");
  const css = await readFile("src/app/globals.css", "utf8");
  const markup = renderToStaticMarkup(
    createElement(VerifiedPerformanceComparison, { comparison }),
  );
  await page.setContent(
    `<!doctype html><html lang="en"><head><title>Synthetic benchmark component fixture</title><style>${css}</style></head><body><main class="wrap section"><p class="eyebrow">SYNTHETIC COMPONENT TEST · NOT PUBLISHED BENCHMARK RESULTS</p><h1>Measured improvement.</h1>${markup}</main></body></html>`,
  );
  await page.evaluate(() => document.fonts.ready);
  await expect(page.locator(".benchmark-improvement strong")).toHaveText(
    "+10.00%",
  );
  await expect(page.locator(".benchmark-improvement")).toContainText(
    "+6.00 percentage points",
  );
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBe(true);
  expect(
    (
      await new AxeBuilder({ page })
        .withTags(["wcag2a", "wcag2aa", "wcag21aa"])
        .analyze()
    ).violations,
  ).toEqual([]);
  await page.screenshot({
    path: `../../runtime/verified-performance-${info.project.name}.png`,
    fullPage: true,
    animations: "disabled",
  });
});

test("performance publishes only verified measurements", async ({ page }) => {
  await page.goto("/");
  const section = page.locator("#performance");
  await expect(section).toContainText("Verified comparison pending.");
  await expect(section).not.toContainText("89.54");
  await expect(section).not.toContainText("92.67");
  await expect(section).not.toContainText("14%");
  await expect(section.locator(".benchmark-bars")).toHaveCount(0);
  await page.goto("/docs/evaluation");
  await expect(page.locator("article")).toContainText("Verified results only");
  await expect(page.locator("article")).not.toContainText("89.54");
  await expect(page.locator("article")).not.toContainText("92.67");
});

test("landing, responsive navigation and section screenshots", async ({
  page,
}, info) => {
  const external: string[] = [];
  page.on("request", (r) => {
    if (
      !r.url().startsWith(info.config.projects[0].use.baseURL as string) &&
      /^https?:/.test(r.url())
    )
      external.push(r.url());
  });
  await page.goto("/");
  await expect(page.getByRole("heading", { level: 1 })).toHaveText(
    "Contract intelligence.Without compromising privacy.",
  );
  await expect(
    page.getByRole("link", { name: "Explore interactive demo", exact: true }),
  ).toBeVisible();
  await expect(page.locator("input[type=file]")).toHaveCount(0);
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({
    path: `../../design/screenshots/showcase-home-${info.project.name}.png`,
    fullPage: true,
    animations: "disabled",
  });
  for (const id of ["product", "architecture", "performance"])
    await page.locator(`#${id}`).screenshot({
      path: `../../design/screenshots/showcase-${id}-${info.project.name}.png`,
      animations: "disabled",
    });
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBe(true);
  if ((page.viewportSize()?.width ?? 1440) <= 900) {
    await page.getByRole("button", { name: "Menu", exact: true }).click();
    await expect(
      page.getByRole("button", { name: "Close menu" }),
    ).toHaveAttribute("aria-expanded", "true");
    await page
      .getByRole("navigation", { name: "Main navigation" })
      .getByRole("link", { name: "Interactive demo", exact: true })
      .click();
    await expect(page).toHaveURL(/\/demo$/);
    await expect(
      page.getByRole("button", { name: "Menu", exact: true }),
    ).toHaveAttribute("aria-expanded", "false");
  }
  expect(external).toEqual([]);
});

test("demo source selection, pages, zoom, search and details", async ({
  page,
}, info) => {
  const calls: string[] = [];
  page.on("request", (r) => {
    if (r.url().includes("/api/")) calls.push(r.url());
  });
  await page.goto("/demo");
  await page
    .getByRole("button", { name: /Governing law\s*Identified/ })
    .click();
  await expect(page.getByLabel("Sample agreement page 3")).toBeVisible();
  await expect(page.locator(".document-clause.selected")).toContainText(
    "England and Wales",
  );
  await page
    .getByRole("button", { name: "Previous page", exact: true })
    .click();
  await expect(page.getByLabel("Sample agreement page 2")).toBeVisible();
  await page
    .getByRole("button", { name: "Select evidence: 5. Intellectual property" })
    .click();
  await expect(
    page.getByRole("button", {
      name: /Intellectual property ownership\s*Identified/,
    }),
  ).toHaveAttribute("aria-pressed", "true");
  const originalWidth = await page
    .locator(".contract-paper")
    .evaluate((el) => el.getBoundingClientRect().width);
  await page.getByRole("button", { name: "Zoom in", exact: true }).click();
  expect(
    await page
      .locator(".contract-paper")
      .evaluate((el) => el.getBoundingClientRect().width),
  ).toBeGreaterThan(originalWidth);
  await expect(page.getByLabel("Document zoom")).toHaveText("125%");
  await page.getByRole("button", { name: "Zoom out", exact: true }).click();
  await expect(page.getByLabel("Document zoom")).toHaveText("100%");
  await page.getByLabel("Search sample contract").fill("England and Wales");
  await expect(page.getByLabel("Sample agreement page 3")).toBeVisible();
  await expect(page.locator(".document-clause mark")).toHaveText(
    "England and Wales",
  );
  await page.getByLabel("Search sample contract").fill("unfindable phrase");
  await expect(page.getByText("0 clauses", { exact: true })).toBeVisible();
  await page.getByLabel("Search sample contract").fill("");
  await page.getByRole("button", { name: "Details", exact: true }).click();
  await page.getByLabel("Select a field").selectOption("assignment");
  await expect(page.getByLabel("Sample agreement page 3")).toBeVisible();
  await expect(page.locator(".finding-details")).toContainText(
    "business-successor exception",
  );
  await page.getByRole("button", { name: "Overview", exact: true }).click();
  await page.evaluate(() => {
    (document.activeElement as HTMLElement)?.blur();
    window.scrollTo({ top: 0, behavior: "instant" });
  });
  await page.screenshot({
    path: `../../design/screenshots/showcase-demo-${info.project.name}.png`,
    fullPage: true,
    animations: "disabled",
  });
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBe(true);
  expect(calls).toEqual([]);
});

test("pause, resume, step, completion and replay are deterministic", async ({
  page,
}) => {
  await page.goto("/demo");
  await page
    .getByRole("button", { name: "Start demonstration", exact: true })
    .click();
  await page.getByRole("button", { name: "Pause", exact: true }).click();
  await expect(
    page.getByText("Demonstration paused", { exact: true }),
  ).toBeVisible();
  const progress = page.getByRole("progressbar");
  const before = await progress.getAttribute("aria-valuenow");
  await page.waitForTimeout(1800);
  await expect(progress).toHaveAttribute("aria-valuenow", before!);
  await page.getByRole("button", { name: "Next stage", exact: true }).click();
  await expect(progress).toHaveAttribute(
    "aria-valuenow",
    String(Number(before) + 1),
  );
  await page.getByRole("button", { name: "Resume", exact: true }).click();
  await expect(
    page.getByRole("button", { name: "Pause", exact: true }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Pause", exact: true }).click();
  for (let i = Number(await progress.getAttribute("aria-valuenow")); i < 6; i++)
    await page.getByRole("button", { name: "Next stage", exact: true }).click();
  await expect(
    page.getByText("Demonstration complete", { exact: true }),
  ).toBeVisible();
  await expect(
    page.getByRole("button", { name: "Next stage", exact: true }),
  ).toBeDisabled();
  await page.getByRole("button", { name: "Replay", exact: true }).click();
  await expect(progress).toHaveAttribute("aria-valuenow", "0");
  await expect(
    page.getByRole("button", { name: "Pause", exact: true }),
  ).toBeVisible();
});

test("sample reviews append and downloads retain immutable source", async ({
  page,
}) => {
  await page.goto("/demo");
  await page.getByRole("button", { name: "Review", exact: true }).click();
  await page.getByLabel("Finding to review").selectOption("liability");
  await page.getByLabel("Review decision").selectOption("Flagged");
  await page
    .getByLabel("Review note")
    .fill("Inspect the exceptions in Section 9.");
  await page.getByRole("button", { name: "Append sample review" }).click();
  await expect(page.locator(".sample-review li")).toHaveCount(1);
  await page
    .getByLabel("Review note")
    .fill("Second sample decision; keep the first.");
  await page.getByRole("button", { name: "Append sample review" }).click();
  await expect(page.locator(".sample-review li")).toHaveCount(2);
  const reportPromise = page.waitForEvent("download");
  await page
    .getByRole("button", { name: "Download sample report", exact: true })
    .click();
  const report = await reportPromise;
  expect(report.suggestedFilename()).toBe("dockument-sample-report.txt");
  expect(await readFile((await report.path())!, "utf8")).toContain(
    "Second sample decision",
  );
  await page.getByRole("button", { name: "JSON", exact: true }).click();
  const downloadPromise = page.waitForEvent("download");
  await page
    .getByRole("button", { name: "Download JSON", exact: true })
    .click();
  const download = await downloadPromise;
  const json = JSON.parse(await readFile((await download.path())!, "utf8"));
  expect(json.document.synthetic).toBe(true);
  expect(json.reviews).toHaveLength(2);
  expect(
    json.results.find((r: { id: string }) => r.id === "liability").status,
  ).toBe("Requires review");
});

test("real early-access validation, submission and duplicate acknowledgement", async ({
  page,
  request,
}, info) => {
  const email = `showcase-${info.project.name}-${Date.now()}@example.test`;
  await page.goto("/early-access");
  await page.screenshot({
    path: `../../design/screenshots/showcase-form-${info.project.name}.png`,
    fullPage: true,
    animations: "disabled",
  });
  await page.getByRole("button", { name: "Send request", exact: true }).click();
  await expect(
    page.getByRole("heading", { name: "You’re on the list." }),
  ).toHaveCount(0);
  await page.getByLabel("Full name").fill("Synthetic Browser Tester");
  await page.getByLabel("Email address").fill(email);
  await page.getByLabel("Company or organization").fill("Synthetic Example");
  await page.getByLabel("Role", { exact: false }).fill("Engineer");
  await page
    .getByLabel("Primary use case")
    .fill("Evaluate source evidence in the local product.");
  await page
    .getByLabel("Deployment preference")
    .selectOption("Evaluation and research");
  await page.getByRole("checkbox").check();
  await page.getByRole("button", { name: "Send request", exact: true }).click();
  await expect(
    page.getByRole("heading", { name: "You’re on the list." }),
  ).toBeVisible();
  const response = await request.post("/api/v1/early-access", {
    headers: { origin: new URL(page.url()).origin },
    data: {
      full_name: "Duplicate Synthetic",
      email,
      organization: "Synthetic Example",
      role: "Engineer",
      use_case: "Evaluate source evidence locally",
      deployment: "Evaluation and research",
      purpose: "Join early access",
      message: "",
      consent: true,
      website: "",
    },
  });
  expect(response.status()).toBe(202);
  expect((await response.json()).message).toContain(
    "original request is retained",
  );
  await page.screenshot({
    path: `../../design/screenshots/showcase-early-access-${info.project.name}.png`,
    fullPage: true,
    animations: "disabled",
  });
});

test("early-access server errors are accessible and retryable", async ({
  page,
}) => {
  await page.route("**/api/v1/early-access", (route) =>
    route.fulfill({
      status: 503,
      json: {
        detail: "Registration temporarily unavailable. Please try again.",
      },
    }),
  );
  await page.goto("/early-access");
  await page.getByLabel("Full name").fill("Synthetic Tester");
  await page.getByLabel("Email address").fill("synthetic@example.test");
  await page.getByLabel("Company or organization").fill("Example Team");
  await page.getByLabel("Role", { exact: false }).fill("Engineer");
  await page
    .getByLabel("Primary use case")
    .fill("Evaluate contract evidence locally");
  await page.getByLabel("Deployment preference").selectOption("Other");
  await page.getByRole("checkbox").check();
  await page.getByRole("button", { name: "Send request", exact: true }).click();
  await expect(page.locator(".early-access-form [role=alert]")).toContainText(
    "temporarily unavailable",
  );
  await expect(
    page.getByRole("button", { name: "Send request", exact: true }),
  ).toBeEnabled();
});

test("documentation routes, release truthfulness and SEO", async ({
  page,
  request,
}) => {
  await page.goto("/docs");
  await page.getByRole("link", { name: /Offline installation/ }).click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText(
    "Offline installation",
  );
  await expect(page.locator("article")).toContainText(
    "currently no published application package",
  );
  await page
    .getByRole("complementary", { name: "Documentation navigation" })
    .getByRole("link", { name: "API reference", exact: true })
    .click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText(
    "API reference",
  );
  expect((await request.get("/docs/nonexistent")).status()).toBe(404);
  const robots = await request.get("/robots.txt");
  expect(await robots.text()).toContain("https://dockument.ai/sitemap.xml");
  const sitemap = await request.get("/sitemap.xml");
  expect(await sitemap.text()).toContain("https://dockument.ai/demo");
  await page.goto("/");
  await expect(page).toHaveTitle(
    "dockument.ai — Private Offline Contract Intelligence",
  );
  await expect(page.locator('link[rel="canonical"]')).toHaveAttribute(
    "href",
    "https://dockument.ai",
  );
});

test("legacy inference is closed at proxy and backend, independent of auth", async ({
  request,
}) => {
  for (const path of [
    "public/extract",
    "public/parse",
    "public/providers/test",
    "documents",
    "admin/settings",
    "jobs/sample",
    "auth/login",
  ]) {
    const response = await request.post(`/api/v1/${path}`, { data: {} });
    expect(response.status()).toBe(410);
  }
  for (const route of ["/admin", "/admin/login", "/admin/providers"]) {
    expect((await request.get(route)).status()).toBe(404);
  }
  for (const route of ["/documents", "/documents/review", "/playground"]) {
    expect((await request.get(route)).url()).toContain("/demo");
  }
  expect((await request.get("/api/v1/early-access")).status()).toBe(410);
});

test("keyboard entry, reduced motion and WCAG checks", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/");
  await page.keyboard.press("Tab");
  await expect(
    page.getByRole("link", { name: "Skip to content", exact: true }),
  ).toBeFocused();
  expect(
    await page
      .locator(".scan-beam")
      .first()
      .evaluate((el) => getComputedStyle(el).display),
  ).toBe("none");
  for (const route of ["/", "/demo", "/early-access", "/docs/architecture"]) {
    await page.goto(route);
    const result = await new AxeBuilder({ page })
      .withTags(["wcag2a", "wcag2aa", "wcag21aa"])
      .analyze();
    expect(
      result.violations.map((v) => ({
        id: v.id,
        nodes: v.nodes.map((n) => n.target),
      })),
    ).toEqual([]);
  }
  await page.goto("/demo");
  await page
    .getByRole("button", { name: "Start demonstration", exact: true })
    .click();
  await page.getByRole("button", { name: "Pause", exact: true }).click();
  expect(await page.locator(".document-scroll .scan-beam").count()).toBe(0);
});
