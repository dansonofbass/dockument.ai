import { describe, it, expect, vi, afterEach } from "vitest";
import { request } from "./api";
afterEach(() => vi.unstubAllGlobals());
describe("API errors", () => {
  it("keeps server error details", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        new Response(JSON.stringify({ detail: "Model unavailable" }), {
          status: 503,
        }),
      ),
    );
    await expect(request("/readiness")).rejects.toThrow("Model unavailable");
  });
  it("handles empty deletion response", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValueOnce(new Response(JSON.stringify({csrf_token:"test-csrf"}), {status:200})).mockResolvedValueOnce(new Response(null, { status: 204 })),
    );
    await expect(
      request("/documents/id", { method: "DELETE" }),
    ).resolves.toBeUndefined();
  });
});
