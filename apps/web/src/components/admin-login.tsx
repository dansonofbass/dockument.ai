"use client";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { request } from "@/lib/api";
export function AdminLogin() {
  const router = useRouter();
  const [user, setUser] = useState("ADMIN"),
    [password, setPassword] = useState(""),
    [error, setError] = useState(""),
    [busy, setBusy] = useState(false);
  return (
    <form
      onSubmit={async (e) => {
        e.preventDefault();
        setBusy(true);
        try {
          await request("/auth/login", {
            method: "POST",
            body: JSON.stringify({ username: user, password }),
          });
          setPassword("");
          router.push("/admin");
        } catch (err) {
          setError((err as Error).message);
        } finally {
          setBusy(false);
        }
      }}
    >
      <label>
        Username
        <input
          autoComplete="username"
          value={user}
          onChange={(e) => setUser(e.target.value)}
          required
        />
      </label>
      <label>
        Password
        <input
          type="password"
          autoComplete="current-password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
        />
      </label>
      <button className="button" disabled={busy}>
        {busy ? "Signing inâ€¦" : "Sign in"}
      </button>
      {error && (
        <p role="alert" className="error">
          {error}
        </p>
      )}
    </form>
  );
}
