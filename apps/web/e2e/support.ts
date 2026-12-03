import { expect, type Page, type Cookie } from "@playwright/test";
let session: Cookie[] | undefined;
export async function ownerLogin(page: Page) {
  if (session) {
    await page.context().addCookies(session);
    return;
  }
  const password = process.env.E2E_ADMIN_PASSWORD;
  if (!password)
    throw new Error(
      "Use scripts/browser_ci.py for isolated authenticated browser tests",
    );
  const response = await page.request.post("/api/v1/auth/login", {
    headers: { Origin: process.env.PLAYWRIGHT_BASE_URL || "http://127.0.0.1:3000" },
    data: { username: "ADMIN", password },
  });
  expect(response.status()).toBe(200);
  session = await page.context().cookies();
}
