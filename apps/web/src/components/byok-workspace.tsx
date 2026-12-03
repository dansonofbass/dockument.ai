"use client";

import { useEffect, useRef, useState } from "react";
import PdfViewer from "./pdf-viewer";
import ModelPicker, { type EligibleModel } from "./model-picker";
import { ApiError, request, saveBlob } from "@/lib/api";
import type { Evidence, Extraction } from "@/lib/types";

type Canonical = {
  id: string;
  filename: string;
  pages: { number: number; text: string }[];
};
type Model = EligibleModel;
type Policy = {
  providers: { id: string; key_link: string; privacy: string }[];
  categories: { id: string; name: string }[];
};
type Review = {
  category: string;
  status: string;
  note: string;
  value: string;
  created_at: string;
};
type Batch = {
  results: Extraction[];
  requests: number;
  seconds: number;
  source_scope?:{included_blocks:number;available_blocks:number;note?:string};
  usage: Record<string, number | null>;
  requested_model: string;
  resolved_model: string | null;
  configuration?: Record<string, unknown>;
  requested_output_tokens?: number;
  effective_output_tokens?: number;
  output_adjustments?: unknown[];
  successful_requests?: number;
  failed_requests?: number;
  request_outcomes?: unknown[];
};

export default function ByokWorkspace() {
  const [policy, setPolicy] = useState<Policy>();
  const [provider, setProvider] = useState("gemini");
  const [key, setKey] = useState("");
  const [models, setModels] = useState<Model[]>([]);
  const [model, setModel] = useState("");
  const [file, setFile] = useState<File>();
  const [document, setDocument] = useState<Canonical>();
  const [pdf, setPdf] = useState("");
  const [page, setPage] = useState(1);
  const [highlight, setHighlight] = useState<Evidence>();
  const [selected, setSelected] = useState<string[]>([]);
  const [consent, setConsent] = useState(false);
  const [freeAck, setFreeAck] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [results, setResults] = useState<Extraction[]>([]);
  const [batches, setBatches] = useState<Batch[]>([]);
  const [precise, setPrecise] = useState(true);
  const [retrySize, setRetrySize] = useState(8);
  const [outputCap, setOutputCap] = useState(4096);
  const [failedBatches, setFailedBatches] = useState<{message: string; measurement?: ApiError["measurement"]}[]>([]);
  const [reviews, setReviews] = useState<Review[]>([]);
  const [reviewCategory, setReviewCategory] = useState("");
  const [reviewStatus, setReviewStatus] = useState("accepted");
  const [reviewValue, setReviewValue] = useState("");
  const [reviewNote, setReviewNote] = useState("");
  const abort = useRef<AbortController | null>(null);
  const generation = useRef(0);
  useEffect(() => {
    void request<Policy>("/public/policy")
      .then((p) => {
        setPolicy(p);
        setSelected(p.categories.map((c) => c.id));
      })
      .catch((e) => setError(e.message));
    return () => {
      abort.current?.abort();
    };
  }, []);
  useEffect(
    () => () => {
      if (pdf) URL.revokeObjectURL(pdf);
    },
    [pdf],
  );
  function disconnect() {
    generation.current++;
    abort.current?.abort();
    setKey("");
    setModels([]);
    setModel("");
    setConsent(false);
    setFreeAck(false);
    setBusy(false);
    setNotice("Disconnected. Your key has been cleared from this workspace.");
  }
  async function connect() {
    const attempt = ++generation.current;
    setBusy(true);
    setError("");
    setConsent(false);
    setFreeAck(false);
    try {
      const response = await request<{ models: Model[] }>(
        "/public/providers/test",
        { method: "POST", body: JSON.stringify({ provider, api_key: key }) },
      );
      if (attempt !== generation.current) return;
      setModels(response.models);
      setModel(response.models.find((m) => m.eligible)?.id || "");
      setNotice(
        "Credential authenticated. Model access does not establish free-tier eligibility.",
      );
    } catch (e) {
      if (attempt === generation.current) setError((e as Error).message);
    } finally {
      if (attempt === generation.current) setBusy(false);
    }
  }
  async function parse() {
    if (!file) return;
    setBusy(true);
    setError("");
    try {
      const body = new FormData();
      body.append("file", file);
      setDocument(
        await request<Canonical>("/public/parse", { method: "POST", body }),
      );
      setNotice(
        "Native PDF text parsed. Nothing has been sent to an AI provider.",
      );
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  async function extract() {
    if (!document || !consent || !freeAck || !model || !key) return;
    const controller = new AbortController();
    abort.current = controller;
    setBusy(true);
    setError("");
    if (!models.find((m) => m.id === model)?.eligible) {
      setError("Select a verified eligible model before extraction.");
      setBusy(false);
      return;
    }
    const completed = new Set(
      results
        .filter((r) => r.status !== "validation_failed")
        .map((r) => r.category),
    );
    const pending = selected.filter((id) => !completed.has(id));
    try {
      for (let i = 0; i < pending.length; i += retrySize) {
        if (controller.signal.aborted) break;
        setNotice(
          `Validating and submitting remaining categories ${i + 1}–${Math.min(i + retrySize, pending.length)} of ${pending.length}. Completed batches are preserved.`,
        );
        const batch = await request<Batch>("/public/extract", {
          method: "POST",
          signal: controller.signal,
          body: JSON.stringify({
            provider,
            api_key: key,
            model,
            document,
            category_ids: pending.slice(i, i + retrySize),
            config: {
              strategy: "retrieval_grouped",
              retrieval: precise ? "hybrid" : "bm25",
              context_chars: precise || provider === "groq" ? 10000 : 14000,
              output_tokens: Math.min(outputCap, precise ? (provider === "groq" ? 2048 : 4096) : (provider === "groq" ? 1536 : 2048)),
              temperature: 0,
              group_size: retrySize,
              timeout_seconds: 60,
              concurrency: 1,
              evidence_method: precise ? "source_spans" : "source_ids",
            },
            consent: true,
            free_tier_acknowledged: true,
          }),
        });
        setResults((previous) => [...previous, ...batch.results]);
        setBatches((previous) => [...previous, batch]);
      }
      setNotice(
        controller.signal.aborted
          ? "Stopped. Completed results remain available."
          : "Selected categories completed. Every result requires human review.",
      );
    } catch (e) {
      if (!controller.signal.aborted) {
        if (e instanceof ApiError && ["output_token_limit", "provider_context_or_token_limit", "provider_output_token_limit"].includes(e.measurement?.code || "")) {
          setRetrySize((previous) => Math.max(1, Math.floor(previous / 2)));
          if (e.measurement?.suggested_output_tokens) setOutputCap(e.measurement.suggested_output_tokens);
        }
        setFailedBatches((previous) => [...previous, {message: (e as Error).message, measurement: e instanceof ApiError ? e.measurement : undefined}]);
        setError((e as Error).message);
        setNotice(
          "Stopped before all selected categories completed. Completed results are preserved. Retry the remaining categories after resolving the error.",
        );
      } else
        setNotice(
          "Stopped. An already submitted provider request may still finish.",
        );
    } finally {
      setBusy(false);
    }
  }
  function exportJson() {
    saveBlob(
      new Blob(
        [
          JSON.stringify(
            {
              document: document && {
                id: document.id,
                filename: document.filename,
              },
              provider,
              model,
              machine_outputs: results,
              human_reviews: reviews,
              failed_batches: failedBatches,
              measured_batches: batches.map((b) => ({
                requested_model: b.requested_model,
                resolved_model: b.resolved_model,
                requests: b.requests,
                seconds: b.seconds,
                usage: b.usage,
                source_scope:b.source_scope,
                configuration: b.configuration,
                requested_output_tokens: b.requested_output_tokens,
                effective_output_tokens: b.effective_output_tokens,
                output_adjustments: b.output_adjustments,
                successful_requests: b.successful_requests,
                failed_requests: b.failed_requests,
                request_outcomes: b.request_outcomes,
              })),
            },
            null,
            2,
          ),
        ],
        { type: "application/json" },
      ),
      "dockument-review.json",
    );
  }
  function exportCsv() {
    const cell = (value: string) =>
      '"' +
      (value.trimStart().match(/^[=+@-]/) ? "'" + value : value).replaceAll(
        '"',
        '""',
      ) +
      '"';
    const lines = [
      [
        "category",
        "machine_status",
        "value",
        "evidence",
        "latest_review",
        "reviewed_value",
        "review_note",
      ],
      ...results.map((r) => {
        const review = reviews.filter((v) => v.category === r.category).at(-1);
        return [
          r.category,
          r.status,
          r.values.map((v) => v.normalized_value).join("; "),
          r.values
            .flatMap((v) => v.evidence.map((e) => `Page ${e.page}: ${e.quote}`))
            .join("; "),
          review?.status || "unreviewed",
          review?.value || "",
          review?.note || "",
        ];
      }),
    ];
    saveBlob(
      new Blob([lines.map((row) => row.map(cell).join(",")).join("\r\n")], {
        type: "text/csv",
      }),
      "dockument-review.csv",
    );
  }
  const metadata = policy?.providers.find((p) => p.id === provider);
  return (
    <div className="workspace byok-workspace">
      <header>
        <p className="eyebrow">PUBLIC · BRING YOUR OWN KEY</p>
        <h1>Review a contract</h1>
        <p>
          Your key stays in this page’s memory and is transmitted over HTTPS to
          this application and your selected provider. There is no
          administrator-key fallback. Refreshing clears this transient
          workspace; download results to retain them.
        </p>
      </header>
      {error && (
        <p className="error" role="alert">
          {error}
        </p>
      )}
      {notice && (
        <p className="notice" role="status">
          {notice}
        </p>
      )}
      <section className="admin-card">
        <h2>1. Connect your provider</h2>
        <label>
          Provider
          <select
            value={provider}
            disabled={busy}
            onChange={(e) => {
              disconnect();
              setProvider(e.target.value);
              setResults([]);
              setBatches([]);
              setOutputCap(4096);
              setRetrySize(8);
              setFailedBatches([]);
              setReviews([]);
            }}
          >
            {["gemini", "groq", "openrouter"].map((p) => (
              <option key={p}>{p}</option>
            ))}
          </select>
        </label>
        <p>
          {metadata && (
            <>
              <a
                className="text-link"
                href={metadata.key_link}
                target="_blank"
                rel="noreferrer"
              >
                Create an API key
              </a>{" "}
              ·{" "}
              <a
                className="text-link"
                href={metadata.privacy}
                target="_blank"
                rel="noreferrer"
              >
                Provider privacy terms
              </a>
            </>
          )}
        </p>
        <label>
          Your API key
          <input
            type="password"
            autoComplete="off"
            spellCheck={false}
            value={key}
            onChange={(e) => {
              setKey(e.target.value);
              setFreeAck(false);
              setModels([]);
              setResults([]);
              setBatches([]);
              setOutputCap(4096);
              setRetrySize(8);
              setFailedBatches([]);
              setReviews([]);
              setConsent(false);
            }}
            disabled={busy}
          />
        </label>
        <div className="actions">
          <button
            className="button"
            onClick={() => void connect()}
            disabled={busy || !key}
          >
            Test connection and list models
          </button>
          <button className="button outline" onClick={disconnect}>
            Disconnect and clear key
          </button>
        </div>
        <ModelPicker
          models={models}
          value={model}
          disabled={busy}
          onChange={(id) => {
            setModel(id);
            setFreeAck(false);
            setConsent(false);
            setResults([]);
            setBatches([]);
              setOutputCap(4096);
              setRetrySize(8);
              setFailedBatches([]);
            setReviews([]);
          }}
        />
        <p className="caption">
          Unknown pricing is blocked unless the owner has reviewed the exact
          model. Free-tier access and provider billing terms depend on your
          account. Automatic model routing is disabled.
        </p>
      </section>
      <section className="admin-card">
        <h2>2. Read a native PDF</h2>
        <label>
          PDF, up to 3 MiB and 20 pages
          <input
            type="file"
            accept="application/pdf,.pdf"
            disabled={busy}
            onChange={(e) => {
              setFile(e.target.files?.[0]);
              setPdf(
                e.target.files?.[0]
                  ? URL.createObjectURL(e.target.files[0])
                  : "",
              );
              setDocument(undefined);
              setResults([]);
              setReviews([]);
              setConsent(false);
              setPage(1);
            }}
          />
        </label>
        <button
          className="button"
          disabled={busy || !file}
          onClick={() => void parse()}
        >
          Upload and read PDF text
        </button>
        <p className="caption">
          Selecting a file does not upload it. Reading sends it to this
          application for transient native text parsing. Scanned or sparse PDFs
          require the self-hosted OCR workflow.
        </p>
      </section>
      <section className="admin-card">
        <h2>3. Authorize extraction</h2>
        <label className="consent">
          <input type="checkbox" checked={precise} disabled={busy || results.length > 0} onChange={(e) => {setPrecise(e.target.checked);setConsent(false);setRetrySize(8);}} />
          Exact evidence spans with category-balanced retrieval (experimental)
        </label>
        <p>Groups fragments belonging to one answer and verifies exact source anchors. It can use more tokens; semantic correctness still requires review. Existing results keep their original configuration. After an output-limit error, Retry uses smaller remaining batches.</p>
        <label>
          Official CUAD categories
          <select
            multiple
            size={7}
            value={selected}
            disabled={busy}
            onChange={(e) => {
              setSelected(Array.from(e.target.selectedOptions, (o) => o.value));
              setConsent(false);
            }}
          >
            {policy?.categories.map((c) => (
              <option key={c.id} value={c.id}>
                {c.name}
              </option>
            ))}
          </select>
        </label>
        <p>
          Destination:{" "}
          <strong>
            {provider} / {model || "no model selected"}
          </strong>
          . The application sends bounded text excerpts and selected category
          definitions. It does not send the PDF file to the provider.
        </p>
        <label className="consent">
          <input
            type="checkbox"
            checked={consent}
            disabled={busy}
            onChange={(e) => setConsent(e.target.checked)}
          />
          I authorize sending this document’s text excerpts to the selected
          provider and have reviewed its privacy terms.
        </label>
        <label className="consent">
          <input
            type="checkbox"
            checked={freeAck}
            disabled={busy}
            onChange={(e) => setFreeAck(e.target.checked)}
          />
          I have checked my account’s free-tier eligibility and understand that
          this application cannot override provider billing terms.
        </label>
        <div className="actions">
          <button
            className="button"
            disabled={
              busy ||
              !document ||
              !consent ||
              !freeAck ||
              !selected.length ||
              !models.length
            }
            onClick={() => void extract()}
          >
            Extract selected categories
          </button>
          {results.length > 0 && (
            <button
              className="button outline"
              disabled={busy || !document || !consent || !freeAck}
              onClick={() => void extract()}
            >
              Retry remaining categories
            </button>
          )}
          <button
            className="button outline"
            disabled={!busy}
            onClick={() => abort.current?.abort()}
          >
            Stop new requests
          </button>
        </div>
      </section>
      {document && (
        <div className="review-layout">
          <section>
            <h2>Immutable machine results</h2>
            <p>
              {results.length} categories completed ·{" "}
              {batches.reduce((n, b) => n + b.requests, 0)} measured generation
              requests · {batches.reduce((n, b) => n + b.seconds, 0).toFixed(1)}{" "}
              seconds. Failed or interrupted requests may consume provider
              quota.
            </p>
            {failedBatches.length > 0 && <p>{failedBatches.length} failed batch attempts · {failedBatches.reduce((n, b) => n + (b.measurement?.generation_requests || 0), 0)} reported failed generation requests. Missing measurements are unknown; reported usage is included in the JSON export.</p>}
            <div className="actions">
              <button disabled={!results.length} onClick={exportJson}>
                Download JSON with review history
              </button>
              <button disabled={!results.length} onClick={exportCsv}>
                Download CSV
              </button>
            </div>
            {results.map((r, attempt) => (
              <article className="admin-card" key={r.category + ":" + attempt}>
                <h3>
                  {policy?.categories.find((c) => c.id === r.category)?.name ||
                    r.category}
                </h3>
                <p>
                  {r.status} ·{" "}
                  {r.source_verified ? "source verified" : "review required"}
                </p>
                {r.warning && <p>{r.warning}</p>}
                {r.values.map((v, i) => (
                  <div key={i}>
                    <p>{v.normalized_value}</p>
                    {v.evidence.map((e, j) => (
                      <button
                        className="evidence-link"
                        key={j}
                        onClick={() => {
                          setPage(e.page);
                          setHighlight(e);
                        }}
                      >
                        Page {e.page}: {e.quote}
                      </button>
                    ))}
                  </div>
                ))}
                <button
                  onClick={() => {
                    setReviewCategory(r.category);
                    setReviewValue(
                      r.values.map((v) => v.normalized_value).join("; "),
                    );
                  }}
                >
                  Add human review
                </button>
                {reviews
                  .filter((v) => v.category === r.category)
                  .map((v, i) => (
                    <p key={i}>
                      {v.created_at}: {v.status} · {v.value} · {v.note}
                    </p>
                  ))}
              </article>
            ))}
            {reviewCategory && (
              <form
                className="admin-card"
                onSubmit={(e) => {
                  e.preventDefault();
                  setReviews((previous) => [
                    ...previous,
                    {
                      category: reviewCategory,
                      status: reviewStatus,
                      note: reviewNote,
                      value: reviewValue,
                      created_at: new Date().toISOString(),
                    },
                  ]);
                  setReviewCategory("");
                  setReviewNote("");
                }}
              >
                <h3>Append review: {reviewCategory}</h3>
                <label>
                  Decision
                  <select
                    value={reviewStatus}
                    onChange={(e) => setReviewStatus(e.target.value)}
                  >
                    {["accepted", "rejected", "edited", "missing"].map((v) => (
                      <option key={v}>{v}</option>
                    ))}
                  </select>
                </label>
                <label>
                  Reviewed value
                  <textarea
                    maxLength={10000}
                    value={reviewValue}
                    onChange={(e) => setReviewValue(e.target.value)}
                  />
                </label>
                <label>
                  Review note
                  <textarea
                    maxLength={2000}
                    value={reviewNote}
                    onChange={(e) => setReviewNote(e.target.value)}
                  />
                </label>
                <button className="button">Append review</button>
              </form>
            )}
          </section>
          <section>
            <h2>Source PDF</h2>
            <label>
              Page
              <input
                type="number"
                min={1}
                max={document.pages.length}
                value={page}
                onChange={(e) => {
                  setPage(
                    Math.max(
                      1,
                      Math.min(document.pages.length, Number(e.target.value)),
                    ),
                  );
                  setHighlight(undefined);
                }}
              />
            </label>
            {pdf && (
              <PdfViewer
                url={pdf}
                page={page}
                zoom={100}
                highlight={
                  highlight?.bounding_box && highlight.bounding_box_origin
                    ? {
                        box: highlight.bounding_box,
                        origin: highlight.bounding_box_origin,
                      }
                    : null
                }
              />
            )}
            <p className="caption">
              Native text evidence preserves page and character offsets. No
              bounding box is invented when geometry is unavailable.
            </p>
          </section>
        </div>
      )}
    </div>
  );
}
