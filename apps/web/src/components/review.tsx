"use client";
import { useCallback, useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";
import { API, download, request } from "@/lib/api";
import type { Document, Extraction, Evidence } from "@/lib/types";
import PdfViewer from "./pdf-viewer";
export default function ReviewWorkspace() {
  return <LocalReview />;
}
function LocalReview() {
  const id = useSearchParams().get("id");
  const [doc, setDoc] = useState<Document | null>(null);
  const [results, setResults] = useState<Extraction[]>([]);
  const [error, setError] = useState("");
  const [starting, setStarting] = useState(false);
  const [provider, setProvider] = useState("baseline");
  const [transmissionConsent, setTransmissionConsent] = useState(false);
  const [parser, setParser] = useState("auto");
  const [page, setPage] = useState(1);
  const [zoom, setZoom] = useState(100);
  const [filter, setFilter] = useState("");
  const [pdf, setPdf] = useState("");
  const [highlight, setHighlight] = useState<{
    page: number;
    box: number[];
    origin: string;
  } | null>(null);
  const load = useCallback(async () => {
    if (!id) return;
    try {
      const [document, extractions] = await Promise.all([
        request<Document>("/documents/" + id),
        request<Extraction[]>("/documents/" + id + "/extractions"),
      ]);
      setDoc(document);
      setResults(extractions);
      setError("");
    } catch (e) {
      setError((e as Error).message);
    }
  }, [id]);
  useEffect(() => {
    // load awaits both HTTP responses before state updates; this starts the subscription.
    // eslint-disable-next-line react-hooks/set-state-in-effect
    void load();
    const t = setInterval(() => void load(), 2500);
    return () => clearInterval(t);
  }, [load]);
  useEffect(() => {
    if (!id) return;
    let url = "";
    fetch(API + "/documents/" + id + "/file", { credentials: "same-origin" })
      .then(async (r) => {
        if (!r.ok) throw Error("Could not load PDF");
        url = URL.createObjectURL(await r.blob());
        setPdf(url);
      })
      .catch((e) => setError(e.message));
    return () => {
      if (url) URL.revokeObjectURL(url);
    };
  }, [id]);
  async function startProcessing() {
    setStarting(true);
    try {
      await request("/documents/" + id + "/process", {
        method: "POST",
        body: JSON.stringify({
          provider,
          parser,
          retry: true,
          consent: transmissionConsent,
        }),
      });
      await load();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setStarting(false);
    }
  }
  if (!id)
    return (
      <p className="wrap section">Select a document from the workspace.</p>
    );
  const latest = doc?.job?.id;
  const visible = results.filter(
    (r) =>
      (!latest || r.job_id === latest) &&
      r.category.includes(filter.toLowerCase().replaceAll(" ", "_")),
  );
  return (
    <div className="wrap section">
      <p className="eyebrow">CONTRACT REVIEW</p>
      <h1 className="page-title">{doc?.filename || "Loading document…"}</h1>
      {error && (
        <p className="error" role="alert">
          {error}
        </p>
      )}
      <div className="toolbar">
        <label>
          Extraction
          <select
            value={provider}
            onChange={(e) => setProvider(e.target.value)}
          >
            <option value="gemini">Gemini</option>
            <option value="groq">Groq</option>
            <option value="openrouter">OpenRouter</option>
            <option value="baseline">Deterministic baseline</option>
          </select>
        </label>
        <label>
          Parser
          <select value={parser} onChange={(e) => setParser(e.target.value)}>
            <option value="auto">Automatic routing</option>
            <option value="pypdf">pypdf native</option>
            <option value="docling">Docling + OCR</option>
          </select>
        </label>
        <button
          className="button"
          disabled={
            starting || ["running", "queued"].includes(doc?.job?.state || "")
          }
          onClick={() => void startProcessing()}
        >
          {starting ? "Starting…" : "Process / retry"}
        </button>
        {doc?.job && ["queued", "running"].includes(doc.job.state) && (
          <button
            onClick={async () => {
              await request("/jobs/" + doc.job!.id + "/cancel", {
                method: "POST",
              });
              await load();
            }}
          >
            Cancel job
          </button>
        )}
      </div>
      {provider !== "baseline" && (
        <label className="consent">
          <input
            type="checkbox"
            checked={transmissionConsent}
            onChange={(e) => setTransmissionConsent(e.target.checked)}
          />
          I consent to sending document evidence to the selected online provider
          and model configured in admin settings.
        </label>
      )}
      {starting ? (
        <p className="notice" role="status">
          Starting processing…
        </p>
      ) : (
        doc?.job && (
          <p className="notice" role="status">
            {doc.job.state} · {doc.job.stage} · attempt {doc.job.attempts}
            {doc.job.error && " · " + doc.job.error}
          </p>
        )
      )}
      {doc?.canonical?.warnings.map((w) => (
        <p key={w} className="notice">
          {w}
        </p>
      ))}
      <div className="review-grid">
        <section className="pdf-pane" aria-label="Original PDF">
          <div className="toolbar">
            <label>
              Page
              <input
                type="number"
                min="1"
                max={doc?.page_count || 1}
                value={page}
                onChange={(e) =>
                  setPage(
                    Math.max(
                      1,
                      Math.min(doc?.page_count || 1, Number(e.target.value)),
                    ),
                  )
                }
              />
            </label>
            <label>
              Zoom
              <select
                value={zoom}
                onChange={(e) => setZoom(Number(e.target.value))}
              >
                {[75, 100, 125, 150].map((z) => (
                  <option key={z} value={z}>
                    {z}%
                  </option>
                ))}
              </select>
            </label>
          </div>
          {pdf && (
            <PdfViewer
              url={pdf}
              page={page}
              zoom={zoom}
              highlight={highlight?.page === page ? highlight : null}
            />
          )}
          <details>
            <summary>Parsed source text · page {page}</summary>
            <pre className="source-text">
              {doc?.canonical?.pages.find((p) => p.number === page)?.text ||
                "Parse the document to view text."}
            </pre>
          </details>
        </section>
        <section aria-label="Extraction review">
          <div className="toolbar">
            <label>
              Category filter
              <input
                value={filter}
                onChange={(e) => setFilter(e.target.value)}
                placeholder="e.g. governing law"
              />
            </label>
            <button
              onClick={() =>
                download(
                  "/documents/" + id + "/exports/json",
                  "results.json",
                ).catch((e) => setError(e.message))
              }
            >
              JSON
            </button>
            <button
              onClick={() =>
                download(
                  "/documents/" + id + "/exports/csv",
                  "results.csv",
                ).catch((e) => setError(e.message))
              }
            >
              CSV
            </button>
          </div>
          {!visible.length && (
            <p className="empty">
              No matching extraction results. Start processing or change the
              filter.
            </p>
          )}
          {visible.map((r) => (
            <ResultCard
              key={r.id}
              result={r}
              onPage={(e) => {
                setPage(e.page);
                setHighlight(
                  e.bounding_box && e.bounding_box_origin
                    ? {
                        page: e.page,
                        box: e.bounding_box,
                        origin: e.bounding_box_origin,
                      }
                    : null,
                );
              }}
              onSaved={load}
            />
          ))}
        </section>
      </div>
    </div>
  );
}
function ResultCard({
  result: r,
  onPage,
  onSaved,
}: {
  result: Extraction;
  onPage: (e: Evidence) => void;
  onSaved: () => Promise<void>;
}) {
  const [value, setValue] = useState(
    r.reviews?.at(-1)?.normalized_value ??
      r.values.map((v) => v.normalized_value).join(" | "),
  );
  const [note, setNote] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  async function save(status: string) {
    setBusy(true);
    try {
      await request("/extractions/" + r.id + "/review", {
        method: "PATCH",
        body: JSON.stringify({ status, normalized_value: value, note }),
      });
      await onSaved();
      setError("");
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  return (
    <article className="result-card">
      <div className="result-title">
        <h3>{r.category.replaceAll("_", " ")}</h3>
        <span className="tag">{r.status.replaceAll("_", " ")}</span>
      </div>
      <p className="caption">
        {r.source_verified ? "Source verified" : "No verified value"} ·{" "}
        {r.method} · human review {r.reviews?.at(-1)?.status || "pending"}
      </p>
      {r.warning && <p className="error">{r.warning}</p>}
      {r.values
        .flatMap((v) => v.evidence)
        .map((e, i) => (
          <blockquote key={i}>
            <p>{e.quote}</p>
            <button onClick={() => onPage(e)}>View page {e.page}</button>
          </blockquote>
        ))}
      <label>
        Reviewed value
        <textarea value={value} onChange={(e) => setValue(e.target.value)} />
      </label>
      <label>
        Review note
        <input value={note} onChange={(e) => setNote(e.target.value)} />
      </label>
      <div className="actions">
        {["accepted", "rejected", "edited", "missing"].map((s) => (
          <button disabled={busy} key={s} onClick={() => void save(s)}>
            {s === "edited"
              ? "Save edit"
              : s === "missing"
                ? "Mark missing"
                : s === "accepted"
                  ? "Accept"
                  : "Reject"}
          </button>
        ))}
      </div>
      {error && (
        <p role="alert" className="error">
          {error}
        </p>
      )}
      <details>
        <summary>Machine JSON & review history</summary>
        <pre className="json">{JSON.stringify(r, null, 2)}</pre>
      </details>
    </article>
  );
}
