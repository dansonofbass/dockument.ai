"use client";
import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { request } from "@/lib/api";
import type { Document } from "@/lib/types";
export default function Documents() {
  return process.env.NEXT_PUBLIC_DEMO_ONLY === "1" ? (
    <PublicDocuments />
  ) : (
    <LocalDocuments />
  );
}
function PublicDocuments() {
  if (process.env.NEXT_PUBLIC_DEMO_ONLY === "1")
    return (
      <div className="wrap section prose">
        <p className="eyebrow">PUBLIC SAMPLE MODE</p>
        <h1 className="page-title">Process your own files locally.</h1>
        <p>
          Uploads are disabled on this hosted demonstration. The sample
          playground uses synthetic, precomputed data.
        </p>
        <Link href="/docs/quickstart" className="button">
          Set up the local workspace
        </Link>
      </div>
    );
  return null;
}
function LocalDocuments() {
  const [docs, setDocs] = useState<Document[]>([]);
  const [q, setQ] = useState("");
  const [filter, setFilter] = useState("all");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [loaded, setLoaded] = useState(false);
  const load = useCallback(async () => {
    try {
      setDocs(
        await request<Document[]>("/documents?q=" + encodeURIComponent(q)),
      );
      setError("");
      setLoaded(true);
    } catch (e) {
      setError(
        (e as Error).message + " — start the local API at 127.0.0.1:8000.",
      );
    }
  }, [q]);
  useEffect(() => {
    // load awaits HTTP before updating state; subscribe immediately, then poll.
    // eslint-disable-next-line react-hooks/set-state-in-effect
    void load();
    const t = setInterval(() => void load(), 3000);
    return () => clearInterval(t);
  }, [load]);
  async function upload(file?: File) {
    if (!file) return;
    setBusy(true);
    try {
      const data = new FormData();
      data.append("file", file);
      await request("/documents", { method: "POST", body: data });
      await load();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  return (
    <div className="wrap section">
      <p className="eyebrow">LOCAL WORKSPACE</p>
      <h1 className="page-title">Your documents.</h1>
      <p>
        Upload English commercial contracts. Files remain on the machine running
        your API.
      </p>
      <div
        className="upload"
        onDragOver={(e) => e.preventDefault()}
        onDrop={(e) => {
          e.preventDefault();
          void upload(e.dataTransfer.files[0]);
        }}
      >
        <h2>Drop a contract here.</h2>
        <p>PDF only · up to 20 MiB · up to 100 pages</p>
        <label className="button">
          {busy ? "Uploading…" : "Choose a PDF"}
          <input
            type="file"
            accept="application/pdf"
            disabled={busy}
            onChange={(e) => void upload(e.target.files?.[0])}
          />
        </label>
      </div>
      <details className="connection">
        <summary>API connection settings</summary>
        <label>
          Bearer token (optional; kept in this tab)
          <input
            type="password"
            onChange={(e) =>
              sessionStorage.setItem("dockument-token", e.target.value)
            }
            autoComplete="off"
          />
        </label>
      </details>
      {error && (
        <p className="error" role="alert">
          {error}
        </p>
      )}
      <div className="toolbar">
        <label>
          Search filename
          <input
            value={q}
            onChange={(e) => setQ(e.target.value)}
            placeholder="Find a contract"
          />
        </label>
        <label>
          Status
          <select value={filter} onChange={(e) => setFilter(e.target.value)}>
            {[
              "all",
              "unprocessed",
              "queued",
              "running",
              "completed",
              "failed",
              "cancelled",
            ].map((s) => (
              <option key={s}>{s}</option>
            ))}
          </select>
        </label>
        <button onClick={() => void load()}>Refresh</button>
      </div>
      <div className="document-list">
        {docs
          .filter(
            (d) =>
              filter === "all" || (d.job?.state || "unprocessed") === filter,
          )
          .map((d) => (
            <article key={d.id}>
              <div>
                <Link href={"/documents/review?id=" + d.id}>
                  <h3>{d.filename}</h3>
                </Link>
                <span>
                  {d.page_count} pages ·{" "}
                  {new Date(d.created_at).toLocaleDateString()}
                </span>
              </div>
              <span className="tag">{d.job?.state || "unprocessed"}</span>
              <button
                onClick={async () => {
                  try {
                    await request("/documents/" + d.id, { method: "DELETE" });
                    await load();
                  } catch (e) {
                    setError((e as Error).message);
                  }
                }}
              >
                Delete
              </button>
            </article>
          ))}
        {loaded && !docs.length && (
          <p className="empty">No documents yet. Upload a PDF to begin.</p>
        )}
      </div>
    </div>
  );
}
