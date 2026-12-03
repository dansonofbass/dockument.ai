"use client";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { useEffect, useState } from "react";
import { request, download } from "@/lib/api";
import PrivateDocuments from "./private-documents";
import AdminDocuments from "./admin-documents";

type Model = {
  id: string;
  provider: string;
  name: string;
  context_length: number | null;
  structured_output: boolean;
  free_status: string;
  eligible?: boolean;
  eligibility_label?: string;
  pricing_url?: string;
  rate_limits?: Record<string, unknown>;
  modalities: string[];
};
type Provider = {
  id: string;
  configured: boolean;
  key_link: string;
  privacy: string;
  catalog: { authenticated: boolean; models: Model[] } | null;
  cache_expires_at: string | null;
};
type ExtractionSettings = {
  strategy: string;
  retrieval: string;
  context_chars: number;
  output_tokens: number;
  temperature: number;
  group_size: number;
  timeout_seconds: number;
  concurrency: number;
  evidence_method: string;
};
type Settings = {
  version?: number;
  provider: string;
  model: string;
  extraction: ExtractionSettings;
  approved_free_models: string[];
  free_review_note: string;
};
type Metrics = {
  precision?: number;
  recall?: number;
  f1?: number;
  positive_token_f1?: number;
  exact_match?: number;
  questions?: number;
  completed_tasks?: number;
  latency_median_seconds?: number | null;
  latency_p95_seconds?: number | null;
  category_metrics?: Record<string, Metrics>;
};
type Run = {
  id: string;
  state: string;
  created_at: string;
  configuration: {
    name?: string;
    profile?: string;
    split?: string;
    historical?: boolean;
    models?: { provider: string; model: string }[];
  };
  metrics: Record<string, Metrics>;
  last_error?: string | null;
  progress?: Record<string, number>;
  budgets?: Record<string, number>;
  tasks?: { id: string; state: string; model: string; error: string | null }[];
};
type Overview = {
  providers: Record<string, boolean>;
  active_provider: string;
  active_model: string | null;
  completed_benchmarks: number;
  generation_requests: number;
  reported_tokens: number;
  deployment_mode: string;
  usage_scope: string;
  processed_documents?: number;
  dataset_profiles: {
    id: string;
    contracts: number;
    available: boolean;
    split: string;
  }[];
};
const blank: Settings = {
  provider: "gemini",
  model: "",
  extraction: {
    strategy: "retrieval_grouped",
    retrieval: "bm25",
    context_chars: 14000,
    output_tokens: 2048,
    temperature: 0,
    group_size: 8,
    timeout_seconds: 45,
    concurrency: 1,
    evidence_method: "source_ids",
  },
  approved_free_models: [],
  free_review_note: "",
};
const nav = [
  "overview",
  "providers",
  "models",
  "benchmarks",
  "documents",
  "settings",
  "logs",
];

export function AdminConsole({
  section,
  identifier,
}: {
  section: string;
  identifier?: string;
}) {
  const router = useRouter();
  const [settings, setSettings] = useState<Settings>(blank),
    [providers, setProviders] = useState<Provider[]>([]),
    [overview, setOverview] = useState<Overview | null>(null),
    [runs, setRuns] = useState<Run[]>([]),
    [run, setRun] = useState<Run | null>(null),
    [logs, setLogs] = useState<unknown[]>([]),
    [error, setError] = useState(""),
    [notice, setNotice] = useState(""),
    [busy, setBusy] = useState(false),
    [automatic, setAutomatic] = useState(false);
  const [chosen, setChosen] = useState<string[]>(["baseline:deterministic-v1"]),
    [profile, setProfile] = useState("synthetic"),
    [budget, setBudget] = useState(25),
    [tokenBudget, setTokenBudget] = useState(200000),
    [consent, setConsent] = useState(false),
    [name, setName] = useState("Contract comparison"),
    [sort, setSort] = useState("model"),
    [categories, setCategories] = useState<{ id: string; name: string }[]>([]),
    [selectedCategories, setSelectedCategories] = useState<string[]>([]);
  async function load() {
    const [s, p, o, r, policy] = await Promise.all([
      request<Settings>("/admin/settings"),
      request<Provider[]>("/admin/providers"),
      request<Overview>("/admin/overview"),
      request<Run[]>("/admin/benchmarks"),
      request<{ categories: { id: string; name: string }[] }>("/public/policy"),
    ]);
    setSettings(s);
    setProviders(p);
    setOverview(o);
    setRuns(r);
    setCategories(policy.categories);
    setSelectedCategories((ids) =>
      ids.length ? ids : policy.categories.map((c) => c.id),
    );
    if (identifier)
      setRun(await request<Run>("/admin/benchmarks/" + identifier));
    if (section === "logs") setLogs(await request<unknown[]>("/admin/logs"));
  }
  useEffect(() => {
    let active = true;
    Promise.resolve().then(() => {
      if (active) load().catch((e) => setError(e.message));
    });
    return () => {
      active = false;
    };
  }, [section, identifier]); // eslint-disable-line react-hooks/exhaustive-deps
  async function act(action: () => Promise<unknown>) {
    setBusy(true);
    setError("");
    try {
      await action();
      await load();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  useEffect(() => {
    if (!automatic || !identifier) return;
    let stopped = false;
    async function continueUnits() {
      try {
        while (!stopped) {
          const value = await request<Run>(
            "/admin/benchmarks/" + identifier + "/step",
            { method: "POST" },
          );
          if (stopped) break;
          setRun(value);
          if (!["running", "queued"].includes(value.state)) {
            setAutomatic(false);
            break;
          }
        }
      } catch (e) {
        if (!stopped) {
          setError((e as Error).message);
          setAutomatic(false);
        }
      }
    }
    void continueUnits();
    return () => {
      stopped = true;
    };
  }, [automatic, identifier]);
  const [freeOnly, setFreeOnly] = useState(true);
  const models = providers.flatMap((p) => p.catalog?.models || []);
  const selectedProfile = overview?.dataset_profiles.find(
    (p) => p.id === profile,
  );
  const groups =
    settings.extraction.strategy === "single"
      ? selectedCategories.length
      : settings.extraction.strategy === "full_document"
        ? 1
        : Math.ceil(selectedCategories.length / settings.extraction.group_size);
  const expected =
    (selectedProfile?.contracts || 0) *
    chosen.filter((k) => !k.startsWith("baseline:")).length *
    groups;
  function comparison(value: Run) {
    let rows = Object.entries(value.metrics);
    if (sort !== "model")
      rows = rows.sort(
        (a, b) =>
          (Number(b[1][sort as keyof Metrics]) || 0) -
          (Number(a[1][sort as keyof Metrics]) || 0),
      );
    return (
      <div
        className="table-scroll"
        tabIndex={0}
        role="region"
        aria-label="Model comparison"
      >
        <table>
          <thead>
            <tr>
              <th>Model</th>
              <th>Questions</th>
              <th>Precision</th>
              <th>Recall</th>
              <th>Presence F1</th>
              <th>Positive token F1</th>
              <th>Exact match</th>
              <th>Median unit seconds</th>
            </tr>
          </thead>
          <tbody>
            {rows.map(([key, m]) => (
              <tr key={key}>
                <th>{key}</th>
                <td>{m.questions ?? "Unavailable"}</td>
                {[
                  m.precision,
                  m.recall,
                  m.f1,
                  m.positive_token_f1,
                  m.exact_match,
                  m.latency_median_seconds,
                ].map((n, i) => (
                  <td key={i}>
                    {typeof n === "number" ? n.toFixed(4) : "Unavailable"}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    );
  }
  return (
    <div className="admin-layout wrap section">
      <aside className="admin-sidebar">
        <p className="eyebrow">OWNER CONSOLE</p>
        <nav aria-label="Administrator">
          {nav.map((key) => (
            <Link
              key={key}
              aria-current={section === key ? "page" : undefined}
              href={key === "overview" ? "/admin" : "/admin/" + key}
            >
              {key}
            </Link>
          ))}
        </nav>
        <button
          className="button ghost"
          onClick={() =>
            void act(async () => {
              await request("/auth/logout", { method: "POST" });
              router.push("/admin/login");
            })
          }
        >
          Logout
        </button>
      </aside>
      <section className="admin-content">
        <p className="eyebrow">PRIVATE ADMINISTRATION</p>
        <h1 className="page-title">
          {section === "benchmark"
            ? "Benchmark run."
            : section[0].toUpperCase() + section.slice(1) + "."}
        </h1>
        {error && (
          <p role="alert" className="error">
            {error}
          </p>
        )}
        {notice && (
          <p role="status" className="notice">
            {notice}
          </p>
        )}
        {!overview && !error && <p role="status">Loading private records…</p>}
        {section === "overview" && overview && (
          <>
            <div className="metric-grid">
              {[
                [
                  "Configured providers",
                  Object.values(overview.providers).filter(Boolean).length,
                ],
                ["Completed benchmarks", overview.completed_benchmarks],
                ["Recorded requests", overview.generation_requests],
                ["Reported tokens", overview.reported_tokens],
                [
                  "Processed documents",
                  overview.processed_documents ?? "Unavailable",
                ],
                ["Deployment mode", overview.deployment_mode],
              ].map(([label, value]) => (
                <article className="admin-card" key={label}>
                  <h2>{label}</h2>
                  <p>{value}</p>
                </article>
              ))}
            </div>
            <p>
              Active owner provider: {overview.active_provider}. Model:{" "}
              {overview.active_model || "Not selected"}.
            </p>
            <p className="caption">
              Usage scope: {overview.usage_scope}. Provider connection status
              requires an explicit test; a configured key is not proof of
              access.
            </p>
            <h2>Recent benchmarks</h2>
            {runs.slice(0, 10).map((r) => (
              <p key={r.id}>
                <Link className="text-link" href={"/admin/benchmarks/" + r.id}>
                  {r.configuration.name || r.id}
                </Link>{" "}
                · {r.state} · {r.configuration.profile}
              </p>
            ))}
          </>
        )}
        {["providers", "models"].includes(section) && (
          <>
            <label className="consent">
              <input
                type="checkbox"
                checked={freeOnly}
                onChange={(e) => setFreeOnly(e.target.checked)}
              />
              Free models only
            </label>
            {providers.map((p) => (
              <article className="admin-card" key={p.id}>
                <h2>{p.id}</h2>
                <p>
                  {p.configured
                    ? "Owner credential configured"
                    : "Owner credential not configured"}
                  .{" "}
                  {p.catalog?.authenticated
                    ? "Last connection test passed."
                    : "Not tested."}
                </p>
                <p className="caption">
                  Metadata expires: {p.cache_expires_at || "Unavailable"}.
                  Account free-tier eligibility cannot be inferred from catalog
                  access.
                </p>
                <div className="actions">
                  <a
                    className="button outline"
                    href={p.key_link}
                    target="_blank"
                    rel="noreferrer"
                  >
                    Create or rotate key
                  </a>
                  <button
                    className="button"
                    disabled={busy || !p.configured}
                    onClick={() =>
                      void act(async () => {
                        await request("/admin/providers/" + p.id + "/refresh", {
                          method: "POST",
                        });
                        setNotice(
                          "Provider tested and model catalog refreshed.",
                        );
                      })
                    }
                  >
                    Test connection / refresh
                  </button>
                </div>
                {p.catalog && (
                  <div
                    className="table-scroll"
                    tabIndex={0}
                    role="region"
                    aria-label={p.id + " models"}
                  >
                    <table>
                      <thead>
                        <tr>
                          <th>Exact model</th>
                          <th>Context</th>
                          <th>Schema support</th>
                          <th>Free status</th>
                          <th>Action</th>
                        </tr>
                      </thead>
                      <tbody>
                        {p.catalog.models
                          .filter((m) => !freeOnly || m.eligible)
                          .map((m) => (
                            <tr key={m.id}>
                              <th>{m.id}</th>
                              <td>{m.context_length ?? "Unavailable"}</td>
                              <td>
                                {m.structured_output
                                  ? "Native schema"
                                  : "Application validation"}
                              </td>
                              <td>
                                {m.eligibility_label || m.free_status}
                                {m.pricing_url && (
                                  <a
                                    className="text-link"
                                    href={m.pricing_url}
                                    target="_blank"
                                    rel="noreferrer"
                                  >
                                    {" "}
                                    Official limits
                                  </a>
                                )}
                                <p>
                                  {m.modalities?.join(", ") ||
                                    "Modalities not reported"}
                                </p>
                              </td>
                              <td>
                                <button
                                  disabled={busy}
                                  onClick={() =>
                                    void act(async () => {
                                      await request("/admin/settings", {
                                        method: "PUT",
                                        body: JSON.stringify({
                                          ...settings,
                                          version: undefined,
                                          provider: p.id,
                                          model: m.id,
                                        }),
                                      });
                                      setNotice(
                                        "Active model saved. Existing benchmark configurations remain unchanged.",
                                      );
                                    })
                                  }
                                >
                                  Use model
                                </button>
                              </td>
                            </tr>
                          ))}
                      </tbody>
                    </table>
                  </div>
                )}
              </article>
            ))}
          </>
        )}
        {section === "settings" && (
          <form
            className="admin-card"
            onSubmit={(e) => {
              e.preventDefault();
              void act(async () => {
                const payload = { ...settings };
                delete payload.version;
                await request("/admin/settings", {
                  method: "PUT",
                  body: JSON.stringify(payload),
                });
                setNotice("Versioned settings saved.");
              });
            }}
          >
            <h2>Owner extraction configuration</h2>
            <label>
              Provider
              <select
                value={settings.provider}
                onChange={(e) =>
                  setSettings({
                    ...settings,
                    provider: e.target.value,
                    model: "",
                  })
                }
              >
                {["gemini", "groq", "openrouter"].map((p) => (
                  <option key={p}>{p}</option>
                ))}
              </select>
            </label>
            <label>
              Exact model
              <input
                value={settings.model}
                onChange={(e) =>
                  setSettings({ ...settings, model: e.target.value })
                }
              />
            </label>
            <label>
              Strategy
              <select
                value={settings.extraction.strategy}
                onChange={(e) =>
                  setSettings({
                    ...settings,
                    extraction: {
                      ...settings.extraction,
                      strategy: e.target.value,
                    },
                  })
                }
              >
                {[
                  "single",
                  "grouped",
                  "full_document",
                  "retrieval_grouped",
                ].map((s) => (
                  <option key={s}>{s}</option>
                ))}
              </select>
            </label>
            <label>
              Retrieval
              <select
                value={settings.extraction.retrieval}
                onChange={(e) =>
                  setSettings({
                    ...settings,
                    extraction: {
                      ...settings.extraction,
                      retrieval: e.target.value,
                    },
                  })
                }
              >
                  {["bm25", "keyword", "structure", "hybrid", "heading", "expanded", "neighbors"].map((s) => (
                  <option key={s}>{s}</option>
                ))}
              </select>
            </label>
              <label>
                Evidence selection
                <select value={settings.extraction.evidence_method} onChange={(e) => setSettings({...settings, extraction: {...settings.extraction, evidence_method:e.target.value}})}>
                  <option value="source_ids">Whole source blocks (legacy)</option>
                  <option value="source_spans">Exact anchored spans (experimental)</option>
                </select>
              </label>
            {(
              [
                "context_chars",
                "output_tokens",
                "group_size",
                "timeout_seconds",
                "temperature",
              ] as const
            ).map((key) => (
              <label key={key}>
                {key.replaceAll("_", " ")}
                <input
                  type="number"
                  step={key === "temperature" ? "0.1" : "1"}
                  value={settings.extraction[key]}
                  onChange={(e) =>
                    setSettings({
                      ...settings,
                      extraction: {
                        ...settings.extraction,
                        [key]: Number(e.target.value),
                      },
                    })
                  }
                />
              </label>
            ))}
            <p>
              Concurrency is bounded to one. Evidence uses existing source IDs.
              Free-only restrictions are enforced on the server.
            </p>
            <label>
              Reviewed free-tier model IDs (provider:model, one per line)
              <textarea
                value={settings.approved_free_models.join("\n")}
                onChange={(e) =>
                  setSettings({
                    ...settings,
                    approved_free_models: e.target.value
                      .split("\n")
                      .map((s) => s.trim())
                      .filter(Boolean),
                  })
                }
              />
            </label>
            <label>
              Official pricing source and account-tier review note
              <textarea
                value={settings.free_review_note}
                onChange={(e) =>
                  setSettings({ ...settings, free_review_note: e.target.value })
                }
              />
            </label>
            <p className="caption">
              Review does not change a provider account’s billing. Unknown
              pricing stays blocked until reviewed. Never enter API keys here;
              rotate them in server environment settings.
            </p>
            <button className="button" disabled={busy}>
              Save configuration
            </button>
          </form>
        )}
        {section === "documents" && (
          <>
            <AdminDocuments />
            <details>
              <summary>Self-hosted native / optional OCR workspace</summary>
              <PrivateDocuments />
            </details>
          </>
        )}
        {section === "logs" && (
          <>
            <p>
              Sanitized owner audit events. Raw keys and provider error bodies
              are excluded.
            </p>
            {logs.length ? (
              <pre className="json">{JSON.stringify(logs, null, 2)}</pre>
            ) : (
              <p>No recorded events.</p>
            )}
          </>
        )}
        {section === "benchmarks" && (
          <>
            <form
              className="admin-card"
              onSubmit={(e) => {
                e.preventDefault();
                void act(async () => {
                  const created = await request<Run>("/admin/benchmarks", {
                    method: "POST",
                    body: JSON.stringify({
                      name,
                      profile,
                      models: chosen.map((k) => {
                        const i = k.indexOf(":");
                        return {
                          provider: k.slice(0, i),
                          model: k.slice(i + 1),
                        };
                      }),
                      categories: selectedCategories,
                      extraction: settings.extraction,
                      max_requests: budget,
                      max_tokens: tokenBudget,
                      consent,
                      free_tier_acknowledged: consent,
                    }),
                  });
                  router.push("/admin/benchmarks/" + created.id);
                });
              }}
            >
              <h2>Create a comparison</h2>
              <label>
                Name
                <input value={name} onChange={(e) => setName(e.target.value)} />
              </label>
              <label>
                Dataset profile
                <select
                  value={profile}
                  onChange={(e) => setProfile(e.target.value)}
                >
                  {overview?.dataset_profiles.map((p) => (
                    <option key={p.id} value={p.id} disabled={!p.available}>
                      {p.id} · {p.contracts} contracts ·{" "}
                      {p.available ? p.split : "local CLI / import required"}
                    </option>
                  ))}
                </select>
              </label>
              <fieldset>
                <legend>Exact models</legend>
                {[
                  {
                    id: "deterministic-v1",
                    provider: "baseline",
                    name: "Deterministic baseline",
                  },
                  ...models.filter((m) => m.eligible),
                ].map((m) => {
                  const key = m.provider + ":" + m.id;
                  return (
                    <label className="consent" key={key}>
                      <input
                        type="checkbox"
                        checked={chosen.includes(key)}
                        onChange={(e) =>
                          setChosen(
                            e.target.checked
                              ? [...chosen, key]
                              : chosen.filter((v) => v !== key),
                          )
                        }
                      />
                      {key}
                    </label>
                  );
                })}
              </fieldset>
              <label>
                Categories
                <select
                  multiple
                  size={7}
                  value={selectedCategories}
                  onChange={(e) =>
                    setSelectedCategories(
                      Array.from(e.target.selectedOptions, (o) => o.value),
                    )
                  }
                >
                  {categories.map((c) => (
                    <option key={c.id} value={c.id}>
                      {c.name}
                    </option>
                  ))}
                </select>
              </label>
              <label>
                Generation request budget
                <input
                  type="number"
                  min={1}
                  max={1000}
                  value={budget}
                  onChange={(e) => setBudget(Number(e.target.value))}
                />
              </label>
              <label>
                Token budget
                <input
                  type="number"
                  min={1000}
                  max={5000000}
                  value={tokenBudget}
                  onChange={(e) => setTokenBudget(Number(e.target.value))}
                />
              </label>
              <p className="notice">
                Estimate: {chosen.length} models ×{" "}
                {selectedProfile?.contracts || 0} contracts ={" "}
                {chosen.length * (selectedProfile?.contracts || 0)}{" "}
                contract-model evaluations. About {expected} generation requests
                before retries. Token usage is unavailable until measured. A
                smaller budget pauses rather than silently exceeding it.
              </p>
              <label className="consent">
                <input
                  type="checkbox"
                  checked={consent}
                  onChange={(e) => setConsent(e.target.checked)}
                />
                I authorize transmission of these selected inputs to the
                selected online providers and have reviewed their privacy and
                free-tier terms.
              </label>
              <button
                className="button"
                disabled={busy || !chosen.length || !selectedCategories.length}
              >
                Create durable draft
              </button>
            </form>
            <h2>Saved runs</h2>
            {runs.map((r) => (
              <article className="admin-card" key={r.id}>
                <Link className="text-link" href={"/admin/benchmarks/" + r.id}>
                  {r.configuration.name || r.id}
                </Link>
                <p>
                  {r.state} · {r.configuration.profile} ·{" "}
                  {r.configuration.split}
                  {r.configuration.historical
                    ? " · historical; different pipeline"
                    : ""}
                </p>
                {comparison(r)}
              </article>
            ))}
            <h2>Import approved aggregate results</h2>
            <p>
              No raw predictions or source documents are included in aggregate
              imports.
            </p>
            <label>
              Aggregate JSON
              <input
                type="file"
                accept="application/json"
                onChange={async (e) => {
                  const file = e.target.files?.[0];
                  if (file)
                    void act(async () => {
                      await request("/admin/import", {
                        method: "POST",
                        body: await file.text(),
                      });
                      setNotice(
                        "Historical aggregate imported with its original scope.",
                      );
                    });
                }}
              />
            </label>
          </>
        )}
        {section === "benchmark" && run && (
          <>
            <p className="notice">
              {run.state} · {run.configuration.profile} ·{" "}
              {run.configuration.split}
            </p>
            {run.last_error && (
              <p role="alert" className="error">
                {run.last_error}
              </p>
            )}
            <pre className="json">
              {JSON.stringify(
                { progress: run.progress, budgets: run.budgets },
                null,
                2,
              )}
            </pre>
            <div className="actions">
              {["start", "pause", "resume", "cancel", "retry"].map((action) => (
                <button
                  key={action}
                  disabled={
                    busy || ["completed", "cancelled"].includes(run.state)
                  }
                  className={
                    action === "cancel"
                      ? "button destructive"
                      : "button outline"
                  }
                  onClick={() => {
                    setAutomatic(false);
                    void act(async () => {
                      setRun(
                        await request<Run>(
                          "/admin/benchmarks/" + run.id + "/" + action,
                          { method: "POST" },
                        ),
                      );
                    });
                  }}
                >
                  {action}
                </button>
              ))}
              <button
                className="button"
                disabled={busy || !["running", "queued"].includes(run.state)}
                onClick={() =>
                  void act(async () =>
                    setRun(
                      await request<Run>(
                        "/admin/benchmarks/" + run.id + "/step",
                        { method: "POST" },
                      ),
                    ),
                  )
                }
              >
                Run one bounded unit
              </button>
              <button
                className="button outline"
                disabled={!["running", "queued"].includes(run.state)}
                onClick={() => setAutomatic((v) => !v)}
              >
                {automatic
                  ? "Stop tab orchestration"
                  : "Continue while this tab stays open"}
              </button>
            </div>
            <p className="caption">
              There is no permanent hosted background worker. Closing this tab
              stops new units; an in-flight bounded unit may finish and
              checkpoint. Completed work survives refresh. Resume queued work
              manually or with the local online CLI. Partial metrics are not
              final rankings.
            </p>
            <label>
              Sort this run’s model rows
              <select value={sort} onChange={(e) => setSort(e.target.value)}>
                {[
                  "model",
                  "precision",
                  "recall",
                  "f1",
                  "positive_token_f1",
                  "exact_match",
                ].map((s) => (
                  <option key={s}>{s}</option>
                ))}
              </select>
            </label>
            {comparison(run)}
            <form
              className="admin-card"
              onSubmit={(e) => {
                e.preventDefault();
                const values = new FormData(e.currentTarget);
                void act(async () =>
                  setRun(
                    await request<Run>(
                      "/admin/benchmarks/" + run.id + "/budgets",
                      {
                        method: "PUT",
                        body: JSON.stringify({
                          max_requests: Number(values.get("requests")),
                          max_tokens: Number(values.get("tokens")),
                        }),
                      },
                    ),
                  ),
                );
              }}
            >
              <h2>Adjust paused-run budgets</h2>
              <p>
                Reservations already consumed cannot be reduced. Changes are
                audited; extraction configuration remains frozen.
              </p>
              <label>
                Maximum generation requests
                <input
                  name="requests"
                  type="number"
                  min={1}
                  max={1000}
                  defaultValue={run.budgets?.max_requests || 25}
                />
              </label>
              <label>
                Maximum tokens
                <input
                  name="tokens"
                  type="number"
                  min={1000}
                  max={5000000}
                  defaultValue={run.budgets?.max_tokens || 200000}
                />
              </label>
              <button
                className="button"
                disabled={
                  busy ||
                  ![
                    "draft",
                    "paused",
                    "quota_exhausted",
                    "partially_completed",
                  ].includes(run.state)
                }
              >
                Save budgets
              </button>
            </form>
            <h2>Aggregate exports</h2>
            <div className="actions">
              {["json", "csv", "markdown"].map((format) => (
                <button
                  key={format}
                  onClick={() =>
                    void download(
                      "/admin/benchmarks/" + run.id + "/export/" + format,
                      "benchmark." + (format === "markdown" ? "md" : format),
                    ).catch((e) => setError(e.message))
                  }
                >
                  {format}
                </button>
              ))}
            </div>
            <details>
              <summary>Frozen configuration</summary>
              <pre className="json">
                {JSON.stringify(run.configuration, null, 2)}
              </pre>
            </details>
            <details>
              <summary>Task checkpoints and failures</summary>
              <pre className="json">{JSON.stringify(run.tasks, null, 2)}</pre>
            </details>
            {Object.entries(run.metrics).map(([model, m]) => (
              <details key={model}>
                <summary>{model} · category breakdown</summary>
                <pre className="json">
                  {JSON.stringify(m.category_metrics, null, 2)}
                </pre>
              </details>
            ))}
          </>
        )}
      </section>
    </div>
  );
}
