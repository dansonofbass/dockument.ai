export const API = "/api/v1";
let csrf = "";
export class ApiError extends Error {
  constructor(message: string, public measurement?: {generation_requests: number; usage: Record<string, number | null>; seconds: number; code: string; suggested_output_tokens?: number}) {
    super(message);
  }
}
export async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const mutation = init?.method && !["GET", "HEAD"].includes(init.method);
  if (mutation && !path.startsWith("/public/") && path !== "/auth/login") {
    const session = await fetch(API + "/auth/session", {
      credentials: "same-origin",
      cache: "no-store",
    });
    if (!session.ok) throw new Error("Administrator login required");
    csrf = (await session.json()).csrf_token;
  }
  const response = await fetch(API + path, {
    ...init,
    credentials: "same-origin",
    headers: {
      ...(init?.body instanceof FormData
        ? {}
        : { "Content-Type": "application/json" }),
      ...(csrf && mutation && !path.startsWith("/public/")
        ? { "X-CSRF-Token": csrf }
        : {}),
      ...init?.headers,
    },
  });
  if (!response.ok) {
    let detail = "Request failed";
    try {
      detail = (await response.json()).detail || detail;
    } catch {}
    if (typeof detail === "object" && detail !== null && "message" in detail) {
      const value = detail as {message: string; generation_requests: number; usage: Record<string, number | null>; seconds: number; code: string};
      throw new ApiError(value.message, value);
    }
    throw new ApiError(typeof detail === "string" ? detail : JSON.stringify(detail));
  }
  return response.status === 204 ? (undefined as T) : response.json();
}
export async function download(path: string, name: string) {
  const r = await fetch(API + path, {
    credentials: "same-origin",
  });
  if (!r.ok) throw new Error("Download failed");
  saveBlob(await r.blob(), name);
}
export function saveBlob(blob: Blob, name: string) {
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
