import { cookies } from "next/headers";
import { redirect } from "next/navigation";
export async function requireAdmin() {
  const base =
    process.env.BACKEND_INTERNAL_URL ||
    (process.env.VERCEL ? "" : "http://127.0.0.1:8000");
  if (!base) redirect("/admin/login?reason=configuration");
  let session;
  try {
    const response = await fetch(new URL("/api/v1/auth/session", base), {
      headers: { cookie: (await cookies()).toString() },
      cache: "no-store",
    });
    if (response.ok) session = await response.json();
  } catch {
    /* Authorization remains fail-closed when the backend is unavailable. */
  }
  if (!session) redirect("/admin/login");
  return session as { username: string; csrf_token: string };
}
