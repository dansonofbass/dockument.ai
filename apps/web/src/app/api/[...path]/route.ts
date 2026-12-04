import { NextRequest } from "next/server";
import { publicEndpoint } from "@/lib/showcase-policy";
export const runtime = "nodejs";
export const dynamic = "force-dynamic";
export const maxDuration = 30;
async function proxy(
  request: NextRequest,
  context: { params: Promise<{ path: string[] }> },
) {
  const parts = (await context.params).path;
  if (!publicEndpoint(parts, request.method))
    return Response.json(
      {
        detail:
          "This product showcase does not accept contracts or run analysis.",
      },
      { status: 410 },
    );
  if (parts.some((p) => !/^[a-zA-Z0-9_-]+$/.test(p)))
    return Response.json({ detail: "Invalid API path" }, { status: 400 });
  const endpoint =
    process.env.BACKEND_INTERNAL_URL ||
    (process.env.VERCEL ? "" : "http://127.0.0.1:8000");
  if (!endpoint)
    return Response.json(
      { detail: "Backend service binding is not configured" },
      { status: 503 },
    );
  const destination = new URL(
    "/api/" + parts.join("/") + request.nextUrl.search,
    endpoint,
  );
  const headers = new Headers();
  for (const name of ["content-type", "origin"]) {
    const value = request.headers.get(name);
    if (value) headers.set(name, value);
  }
  try {
    const reader = request.body?.getReader();
    const chunks: Uint8Array[] = [];
    let size = 0;
    if (reader) {
      while (true) {
        const { value, done } = await reader.read();
        if (done) break;
        size += value.byteLength;
        if (size > 16 * 1024) {
          await reader.cancel();
          break;
        }
        chunks.push(value);
      }
    }
    if (size > 16 * 1024)
      return Response.json(
        { detail: "Request exceeds deployment size limit" },
        { status: 413 },
      );
    const body = Buffer.concat(chunks);
    const upstream = await fetch(destination, {
      method: request.method,
      headers,
      body,
      cache: "no-store",
      redirect: "manual",
      signal: AbortSignal.timeout(15000),
    });
    const output = new Headers({ "cache-control": "no-store" });
    for (const name of ["content-type", "content-disposition", "retry-after"]) {
      const value = upstream.headers.get(name);
      if (value) output.set(name, value);
    }
    for (const cookie of upstream.headers.getSetCookie())
      output.append("set-cookie", cookie);
    return new Response(upstream.body, {
      status: upstream.status,
      headers: output,
    });
  } catch {
    console.error(JSON.stringify({ event: "backend_request_failed" }));
    return Response.json(
      {
        detail:
          "Backend service unavailable; check local startup or Vercel service configuration",
      },
      { status: 503 },
    );
  }
}
export {
  proxy as GET,
  proxy as POST,
  proxy as PUT,
  proxy as PATCH,
  proxy as DELETE,
};
