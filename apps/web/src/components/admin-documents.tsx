"use client";

import { useEffect, useRef, useState } from "react";
import { API, download, request } from "@/lib/api";
import type { Extraction, Evidence } from "@/lib/types";
import ModelPicker, { type EligibleModel } from "./model-picker";
import PdfViewer from "./pdf-viewer";

type Canonical = {
  id: string;
  filename: string;
  pages: { number: number; text: string }[];
};
type Choice = { provider: string; model: string };
type OwnerRun = {
  id: string;
  state: string;
  last_error?: string;
  configuration: {
    document_id: string;
    name: string;
    categories: string[];
    models: Choice[];
  };
  progress: Record<string, number>;
  models: Record<string, Extraction[]>;
  metrics: Record<string, Record<string, unknown>>;
  document: { id: string; filename: string; pages: number };
  reviews: {
    model_key: string;
    category: string;
    status: string;
    normalized_value?: string;
    note: string;
    created_at: string;
  }[];
};

export default function AdminDocuments() {
  const [provider, setProvider] = useState("groq"),
    [models, setModels] = useState<EligibleModel[]>([]),
    [model, setModel] = useState(""),
    [choices, setChoices] = useState<Choice[]>([]),
    [file, setFile] = useState<File>(),
    [document, setDocument] = useState<Canonical>(),
    [run, setRun] = useState<OwnerRun>(),
    [runs, setRuns] = useState<
      { id: string; configuration: { name: string }; state: string }[]
    >([]),
    [view, setView] = useState(""),
    [categories, setCategories] = useState<{ id: string; name: string }[]>([]),
    [selected, setSelected] = useState<string[]>([]),
    [consent, setConsent] = useState(false),
    [ack, setAck] = useState(false),
    [precise, setPrecise] = useState(true),
    [busy, setBusy] = useState(false),
    [error, setError] = useState(""),
    [notice, setNotice] = useState(""),
    [page, setPage] = useState(1),
    [highlight, setHighlight] = useState<Evidence>();
  const [review, setReview] = useState(""),
    [decision, setDecision] = useState("accepted"),
    [value, setValue] = useState(""),
    [note, setNote] = useState("");
  const stopped = useRef(false);
  useEffect(() => {
    void request<{ categories: { id: string; name: string }[] }>(
      "/public/policy",
    )
      .then((p) => {
        setCategories(p.categories);
        setSelected(p.categories.map((c) => c.id));
      })
      .catch((e) => setError(e.message));
    void request<typeof runs>("/admin/document-runs")
      .then(setRuns)
      .catch((e) => setError(e.message));
    return () => {
      stopped.current = true;
    };
  }, []);
  async function load(id: string) {
    const saved = await request<OwnerRun>("/admin/document-runs/" + id);
    setRun(saved);
    setView((previous) =>
      previous in saved.models ? previous : Object.keys(saved.models)[0] || "",
    );
    return saved;
  }
  async function action(work: () => Promise<void>) {
    setError("");
    setBusy(true);
    try {
      await work();
    } catch (e) {
      setError((e as Error).message);
      setNotice(
        "Stopped. Saved checkpoints remain available; resolve the error and resume.",
      );
    } finally {
      setBusy(false);
    }
  }
  async function connect() {
    await action(async () => {
      const catalog = await request<{ models: EligibleModel[] }>(
        "/admin/providers/" + provider + "/refresh",
        { method: "POST" },
      );
      setModels(catalog.models);
      setModel(catalog.models.find((m) => m.eligible)?.id || "");
      setNotice(
        "Server credential authenticated. No API key was sent to this browser.",
      );
    });
  }
  async function parse() {
    if (!file) return;
    await action(async () => {
      const data = new FormData();
      data.append("file", file);
      const parsed = await request<Canonical>("/admin/documents/parse", {
        method: "POST",
        body: data,
      });
      setDocument(parsed);
      setRun(undefined);
      setPage(1);
      setNotice(
        "Private PDF and canonical text saved durably. No document text has been sent to a provider.",
      );
    });
  }
  async function execute(id: string) {
    stopped.current = false;
    while (!stopped.current) {
      const unit = await request<{ state: string }>(
        "/admin/benchmarks/" + id + "/step",
        { method: "POST" },
      );
      await load(id);
      if (!["queued", "running"].includes(unit.state)) break;
    }
    if (stopped.current) {
      const latest = await request<{state: string}>("/admin/benchmarks/" + id);
      if (["queued", "running"].includes(latest.state)) await request("/admin/benchmarks/" + id + "/pause", { method: "POST" });
      await load(id);
    }
    setNotice(
      "Execution stopped or completed. Every completed batch is durably saved.",
    );
  }
  async function start() {
    if (!document || !choices.length || !consent || !ack) return;
    await action(async () => {
      const created = await request<{ id: string }>("/admin/benchmarks", {
        method: "POST",
        body: JSON.stringify({
          name: document.filename + " comparison",
          profile: "private",
          document_id: document.id,
          models: choices,
          categories: selected,
          extraction: {
            strategy: "retrieval_grouped",
            retrieval: precise ? "hybrid" : "bm25",
            context_chars: 10000,
            output_tokens: precise ? 2048 : 1536,
            group_size: precise ? 4 : 12,
            temperature: 0,
            timeout_seconds: 45,
            concurrency: 1,
            evidence_method: precise ? "source_spans" : "source_ids",
          },
          max_requests: 100,
          max_tokens: 1000000,
          consent: true,
          free_tier_acknowledged: true,
        }),
      });
      await load(created.id);
      await request("/admin/benchmarks/" + created.id + "/start", {
        method: "POST",
      });
      await execute(created.id);
      setRuns(await request<typeof runs>("/admin/document-runs"));
    });
  }
  const results = run?.models[view] || [];
  const docId = run?.document?.id || document?.id;
  const pages = run?.document?.pages || document?.pages.length || 1;
  const disagreements = run
    ? selected.filter((category) => {
        const values = Object.values(run.models)
          .map((rows) => rows.find((r) => r.category === category))
          .filter(Boolean);
        return (
          new Set(
            values.map((r) =>
              JSON.stringify([
                r?.status,
                r?.values.map((v) => v.normalized_value),
              ]),
            ),
          ).size > 1
        );
      })
    : [];
  return (
    <div>
      <h2>Private document extraction</h2>
      <p>
        Use configured server credentials, select one or several exact eligible
        models, and checkpoint bounded extraction units. Public users continue
        to use their own BYOK. Hosted native limit: 3 MiB, 20 pages.
        Scanned/sparse PDFs need the native OCR workflow.
      </p>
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
        <h3>Provider and models</h3>
        <label>
          Server provider
          <select
            value={provider}
            disabled={busy}
            onChange={(e) => {
              setProvider(e.target.value);
              setModels([]);
              setModel("");
            }}
          >
            {["gemini", "groq", "openrouter"].map((p) => (
              <option key={p}>{p}</option>
            ))}
          </select>
        </label>
        <button
          className="button"
          disabled={busy}
          onClick={() => void connect()}
        >
          Test server connection and discover models
        </button>
        <ModelPicker
          models={models}
          value={model}
          disabled={busy}
          onChange={setModel}
        />
        <button
          className="button outline"
          disabled={
            busy ||
            !models.find((m) => m.id === model)?.eligible ||
            choices.length >= 6
          }
          onClick={() =>
            setChoices((previous) =>
              previous.some((c) => c.provider === provider && c.model === model)
                ? previous
                : [...previous, { provider, model }],
            )
          }
        >
          Add model to comparison
        </button>
        {choices.map((c) => (
          <p key={c.provider + ":" + c.model}>
            {c.provider}:{c.model}{" "}
            <button
              disabled={busy}
              onClick={() =>
                setChoices((previous) => previous.filter((v) => v !== c))
              }
            >
              Remove
            </button>
          </p>
        ))}
      </section>
      <section className="admin-card">
        <h3>Upload and authorize</h3>
        <label>
          Private PDF
          <input
            type="file"
            accept="application/pdf,.pdf"
            disabled={busy}
            onChange={(e) => {
              setFile(e.target.files?.[0]);
              setDocument(undefined);
              setRun(undefined);
              setConsent(false);
            }}
          />
        </label>
        <button
          className="button"
          disabled={busy || !file}
          onClick={() => void parse()}
        >
          Upload and read private PDF
        </button>
        {document && (
          <p>
            {document.filename} · {document.pages.length} native pages
          </p>
        )}
        <label>
          Official categories
          <select
            multiple
            size={6}
            value={selected}
            disabled={busy}
            onChange={(e) =>
              setSelected(Array.from(e.target.selectedOptions, (o) => o.value))
            }
          >
            {categories.map((c) => (
              <option key={c.id} value={c.id}>
                {c.name}
              </option>
            ))}
          </select>
        </label>
        <label className="consent">
          <input type="checkbox" checked={precise} disabled={busy} onChange={(e) => {setPrecise(e.target.checked);setConsent(false);}} />
          Exact evidence spans with category-balanced retrieval (experimental)
        </label>
        <p>Precise mode uses smaller groups to preserve clause qualifiers within bounded output limits. Saved runs retain their frozen configuration; machine agreement is not ground truth.</p>
        <label className="consent">
          <input
            type="checkbox"
            checked={consent}
            disabled={busy}
            onChange={(e) => setConsent(e.target.checked)}
          />
          I authorize sending this document’s bounded text excerpts to each
          selected provider/model and have reviewed their privacy terms.
        </label>
        <label className="consent">
          <input
            type="checkbox"
            checked={ack}
            disabled={busy}
            onChange={(e) => setAck(e.target.checked)}
          />
          I confirm account eligibility for each model’s documented free tier.
          The application cannot guarantee provider billing status.
        </label>
        <button
          className="button"
          disabled={
            busy ||
            !document ||
            !choices.length ||
            !selected.length ||
            !consent ||
            !ack
          }
          onClick={() => void start()}
        >
          Extract and compare selected models
        </button>
        <button
          className="button outline"
          disabled={!busy}
          onClick={() => {
            stopped.current = true;
            setNotice(
              "Stopping new units after the in-flight bounded request checkpoints.",
            );
          }}
        >
          Stop new units
        </button>
      </section>
      <section className="admin-card">
        <h3>Saved private runs</h3>
        {runs.length ? (
          runs.map((saved) => (
            <p key={saved.id}>
              <button
                disabled={busy}
                onClick={() =>
                  void action(async () => {
                    await load(saved.id);
                    setPage(1);
                  })
                }
              >
                {saved.configuration.name} · {saved.state}
              </button>
            </p>
          ))
        ) : (
          <p>No saved document runs yet.</p>
        )}
      </section>
      {run && (
        <section>
          <h3>
            {run.document.filename} · {run.state}
          </h3>
          {run.last_error && (
            <p role="alert" className="error">
              {run.last_error}
            </p>
          )}
          <p>
            {run.progress.completed_categories}/
            {run.progress.tasks
              ? run.configuration.categories.length *
                run.configuration.models.length
              : 0}{" "}
            category-model units completed · {run.progress.generation_requests}{" "}
            measured generation requests · {run.progress.tokens_reported}{" "}
            reported tokens. Unlabelled documents have no calculated precision,
            recall or F1.
          </p>
          <div className="actions">
            <button
              disabled={
                busy ||
                ["completed", "cancelled", "imported"].includes(run.state)
              }
              onClick={() =>
                void action(async () => {
                  await request("/admin/benchmarks/" + run.id + "/resume", {
                    method: "POST",
                  });
                  await execute(run.id);
                })
              }
            >
              Resume remaining units
            </button>
            <button
              className="button destructive"
              disabled={busy || ["completed", "cancelled"].includes(run.state)}
              onClick={() =>
                void action(async () => {
                  await request("/admin/benchmarks/" + run.id + "/cancel", {
                    method: "POST",
                  });
                  await load(run.id);
                })
              }
            >
              Cancel run
            </button>
            {["json", "csv"].map((format) => (
              <button
                key={format}
                onClick={() =>
                  void download(
                    "/admin/document-runs/" + run.id + "/export/" + format,
                    "private-document-results." + format,
                  ).catch((e) => setError(e.message))
                }
              >
                Export {format.toUpperCase()}
              </button>
            ))}
          </div>
          <div className="table-scroll">
            <table>
              <thead>
                <tr>
                  <th>Model</th>
                  <th>Processed</th>
                  <th>Found</th>
                  <th>Not found</th>
                  <th>Source verified</th>
                </tr>
              </thead>
              <tbody>
                {Object.entries(run.metrics).map(([key, m]) => (
                  <tr key={key}>
                    <th>{key}</th>
                    {[
                      "processed_categories",
                      "found",
                      "not_found",
                      "source_verified",
                    ].map((k) => (
                      <td key={k}>{String(m[k] ?? "Unavailable")}</td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p>
            Human-review checklist: {disagreements.length} categories have
            differing statuses or source selections. Disagreement and found
            counts are not accuracy scores.
          </p>
          {disagreements.map((id) => (
            <details key={id}>
              <summary>
                {categories.find((c) => c.id === id)?.name || id}
              </summary>
              {Object.entries(run.models).map(([key, rows]) => (
                <p key={key}>
                  {key}: {rows.find((r) => r.category === id)?.status} ·{" "}
                  {rows
                    .find((r) => r.category === id)
                    ?.values.map((v) => v.normalized_value)
                    .join("; ")}
                </p>
              ))}
            </details>
          ))}
          <label>
            View model results
            <select value={view} onChange={(e) => setView(e.target.value)}>
              {Object.keys(run.models).map((key) => (
                <option key={key}>{key}</option>
              ))}
            </select>
          </label>
        </section>
      )}
      {docId && (
        <div className="review-layout">
          <section>
            <h3>Machine results and append-only review</h3>
            {results.map((result) => (
              <article className="admin-card" key={result.category}>
                <h4>
                  {categories.find((c) => c.id === result.category)?.name ||
                    result.category}
                </h4>
                <p>
                  {result.status} ·{" "}
                  {result.source_verified
                    ? "Source exists; semantic review still required"
                    : "No verified evidence accepted"}
                </p>
                {result.values.map((v, i) => (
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
                    setReview(result.category);
                    setValue(
                      result.values.map((v) => v.normalized_value).join("; "),
                    );
                    setNote("");
                  }}
                >
                  Add review
                </button>
                {run?.reviews
                  .filter(
                    (r) =>
                      r.model_key === view && r.category === result.category,
                  )
                  .map((r, i) => (
                    <p key={i}>
                      {r.created_at} · {r.status} · {r.normalized_value} ·{" "}
                      {r.note}
                    </p>
                  ))}
              </article>
            ))}
            {review && run && (
              <form
                className="admin-card"
                onSubmit={(e) => {
                  e.preventDefault();
                  void action(async () => {
                    await request(
                      "/admin/document-runs/" + run.id + "/reviews",
                      {
                        method: "POST",
                        body: JSON.stringify({
                          model_key: view,
                          category: review,
                          review: {
                            status: decision,
                            normalized_value: value,
                            note,
                          },
                        }),
                      },
                    );
                    await load(run.id);
                    setReview("");
                  });
                }}
              >
                <h4>Append human review</h4>
                <label>
                  Review decision
                  <select
                    value={decision}
                    onChange={(e) => setDecision(e.target.value)}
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
                    value={value}
                    onChange={(e) => setValue(e.target.value)}
                  />
                </label>
                <label>
                  Review note
                  <textarea
                    maxLength={2000}
                    value={note}
                    onChange={(e) => setNote(e.target.value)}
                  />
                </label>
                <button className="button" disabled={busy}>
                  Append review
                </button>
              </form>
            )}
          </section>
          <section>
            <h3>Private source PDF</h3>
            <label>
              Page
              <input
                type="number"
                min={1}
                max={pages}
                value={page}
                onChange={(e) => {
                  setPage(Math.max(1, Math.min(pages, Number(e.target.value))));
                  setHighlight(undefined);
                }}
              />
            </label>
            <PdfViewer
              url={API + "/admin/documents/" + docId + "/file"}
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
            <p className="caption">
              PDF and canonical text are retained privately in PostgreSQL. No
              geometry is invented. Embedded signatures and table relationships
              require separate visual review.
            </p>
          </section>
        </div>
      )}
    </div>
  );
}
