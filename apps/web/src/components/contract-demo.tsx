"use client";
import { useEffect, useReducer, useRef, useState } from "react";
import {
  clauses,
  findings,
  sampleContract,
  type Finding,
} from "@/lib/demo/contract";
import { demoReducer, initialState, stages } from "@/lib/demo/state";
import {
  downloadSample,
  reportText,
  sampleOutput,
  type SampleReview,
} from "@/lib/demo/export";

function Highlight({
  text,
  quote,
  query,
}: {
  text: string;
  quote?: string | null;
  query: string;
}) {
  const target = query.trim() || quote || "";
  if (!target) return <>{text}</>;
  const start = text.toLowerCase().indexOf(target.toLowerCase());
  if (start < 0) return <>{text}</>;
  return (
    <>
      {text.slice(0, start)}
      <mark>{text.slice(start, start + target.length)}</mark>
      {text.slice(start + target.length)}
    </>
  );
}
export function ContractDemo() {
  const [state, dispatch] = useReducer(demoReducer, initialState);
  const [selected, setSelected] = useState("effective");
  const [page, setPage] = useState(1);
  const [zoom, setZoom] = useState(100);
  const [query, setQuery] = useState("");
  const [mode, setMode] = useState<"Overview" | "Details" | "JSON" | "Review">(
    "Overview",
  );
  const [reviews, setReviews] = useState<readonly SampleReview[]>([]);
  const [note, setNote] = useState("");
  const [announcement, setAnnouncement] = useState("");
  const [decision, setDecision] = useState<"Accepted" | "Flagged">("Accepted");
  const documentRef = useRef<HTMLDivElement>(null);
  const resultsRef = useRef<HTMLDivElement>(null);
  const active = findings.find((f) => f.id === selected)!;
  const matches = query.trim()
    ? clauses.filter((c) =>
        `${c.heading} ${c.text}`
          .toLowerCase()
          .includes(query.trim().toLowerCase()),
      )
    : [];
  useEffect(() => {
    if (!state.running) return;
    const timer = setTimeout(() => dispatch({ type: "tick" }), 1600);
    return () => clearTimeout(timer);
  }, [state.running, state.step]);
  useEffect(() => {
    const viewer = documentRef.current;
    const evidence = viewer?.querySelector<HTMLElement>(
      ".document-clause.selected",
    );
    if (!viewer) return;
    viewer.scrollTo({
      top: evidence
        ? Math.max(0, evidence.offsetTop - viewer.clientHeight / 4)
        : 0,
      behavior: window.matchMedia("(prefers-reduced-motion: reduce)").matches
        ? "instant"
        : "smooth",
    });
  }, [selected, page, zoom]);
  useEffect(() => {
    const results = resultsRef.current;
    const finding = results?.querySelector<HTMLElement>(".finding.active");
    if (!results || !finding) return;
    const top =
      finding.getBoundingClientRect().top -
      results.getBoundingClientRect().top +
      results.scrollTop;
    results.scrollTo({
      top: Math.max(0, top - 16),
      behavior: window.matchMedia("(prefers-reduced-motion: reduce)").matches
        ? "instant"
        : "smooth",
    });
  }, [selected, mode]);
  function select(finding: Finding, focus = false) {
    setSelected(finding.id);
    const clause = clauses.find((c) => c.id === finding.clauseId);
    if (clause) setPage(clause.page);
    setAnnouncement(
      clause
        ? `${finding.label}, evidence on page ${clause.page}.`
        : `${finding.label}: no evidence found.`,
    );
    if (focus)
      requestAnimationFrame(() =>
        documentRef.current?.focus({ preventScroll: true }),
      );
  }
  function changePage(next: number) {
    setPage(Math.max(1, Math.min(sampleContract.pageCount, next)));
  }
  const progress = (state.step / stages.length) * 100;
  return (
    <div className="contract-demo">
      <div className="demo-controls">
        <div className="demo-status">
          <span
            className={state.running ? "status-dot running" : "status-dot"}
          />
          <span role="status">
            {state.step === 6
              ? "Demonstration complete"
              : state.running
                ? "Playing sample workflow"
                : state.started
                  ? "Demonstration paused"
                  : "Ready to explore"}
          </span>
          <span className="tag">Precomputed sample</span>
        </div>
        <div className="control-buttons">
          <button
            className="button small"
            onClick={() =>
              dispatch({ type: state.running ? "pause" : "start" })
            }
          >
            {state.running
              ? "Pause"
              : state.started && state.step < 6
                ? "Resume"
                : "Start demonstration"}
          </button>
          <button
            className="quiet-button"
            onClick={() => dispatch({ type: "next" })}
            disabled={state.step === 6}
          >
            Next stage
          </button>
          <button
            className="quiet-button"
            onClick={() => dispatch({ type: "replay" })}
          >
            Replay
          </button>
        </div>
      </div>
      <div className="demo-workspace">
        <section
          className="document-panel"
          aria-label="Contract document viewer"
        >
          <div className="viewer-heading">
            <div>
              <span className="eyebrow">SOURCE DOCUMENT</span>
              <h2>Services agreement</h2>
            </div>
            <span className="mono">PDF-STYLE VIEW</span>
          </div>
          <div className="viewer-toolbar">
            <div className="page-controls">
              <button
                aria-label="Previous page"
                disabled={page === 1}
                onClick={() => changePage(page - 1)}
              >
                ‹
              </button>
              <span className="mono" aria-live="polite">
                Page {page} / 3
              </span>
              <button
                aria-label="Next page"
                disabled={page === 3}
                onClick={() => changePage(page + 1)}
              >
                ›
              </button>
            </div>
            <div className="zoom-controls">
              <button
                aria-label="Zoom out"
                disabled={zoom === 75}
                onClick={() => setZoom((z) => z - 25)}
              >
                −
              </button>
              <output aria-label="Document zoom">{zoom}%</output>
              <button
                aria-label="Zoom in"
                disabled={zoom === 150}
                onClick={() => setZoom((z) => z + 25)}
              >
                +
              </button>
            </div>
          </div>
          <div className="document-search">
            <label className="sr-only" htmlFor="contract-search">
              Search sample contract
            </label>
            <input
              id="contract-search"
              type="search"
              placeholder="Search this agreement…"
              value={query}
              onChange={(e) => {
                setQuery(e.target.value);
                const match = clauses.find((c) =>
                  `${c.heading} ${c.text}`
                    .toLowerCase()
                    .includes(e.target.value.trim().toLowerCase()),
                );
                if (match && e.target.value.trim()) setPage(match.page);
              }}
            />
            <span className="mono" role="status">
              {query.trim()
                ? `${matches.length} clause${matches.length === 1 ? "" : "s"}`
                : "3 pages"}
            </span>
          </div>
          {matches.length > 1 ? (
            <div className="search-matches">
              {matches.map((c) => (
                <button key={c.id} onClick={() => setPage(c.page)}>
                  {c.heading} · p.{c.page}
                </button>
              ))}
            </div>
          ) : null}
          <div
            className={`document-scroll ${state.running ? "is-scanning" : ""}`}
            ref={documentRef}
            tabIndex={0}
            aria-label={`Sample agreement page ${page}`}
          >
            <div
              className="contract-paper"
              style={{
                width: `${zoom}%`,
                minWidth: `${zoom}%`,
                fontSize: `${zoom / 100}rem`,
              }}
            >
              <div className="paper-header">
                <span>NORTHSTAR / MERIDIAN</span>
                <span>SYNTHETIC AGREEMENT</span>
              </div>
              <h3>
                {page === 1
                  ? "Software Development\nServices Agreement"
                  : page === 2
                    ? "Rights & responsibilities"
                    : "General provisions"}
              </h3>
              {clauses
                .filter((c) => c.page === page)
                .map((c) => {
                  const selectedClause = active.clauseId === c.id;
                  return (
                    <button
                      className={`document-clause ${selectedClause ? "selected" : ""}`}
                      key={c.id}
                      style={{
                        top: `${c.region.top}%`,
                        left: `${c.region.left}%`,
                        width: `${c.region.width}%`,
                        minHeight: `${c.region.height}%`,
                      }}
                      onClick={() => {
                        const field = selectedClause
                          ? active
                          : findings.find((f) => f.clauseId === c.id);
                        if (field) select(field);
                      }}
                      aria-label={`Select evidence: ${c.heading}`}
                      aria-pressed={selectedClause}
                    >
                      <strong>{c.heading}</strong>
                      <span>
                        <Highlight
                          text={c.text}
                          quote={selectedClause ? active.quote : null}
                          query={query}
                        />
                      </span>
                      {selectedClause ? (
                        <i className="evidence-pin">EVIDENCE</i>
                      ) : null}
                    </button>
                  );
                })}
              <div className="paper-footer">
                <span>Demonstration only · Fictional parties</span>
                <span>{page} / 3</span>
              </div>
              {state.running ? <div className="scan-beam" /> : null}
            </div>
          </div>
          <div className="document-footnote">
            Authored HTML facsimile · selectable evidence regions
          </div>
        </section>
        <section
          className="workflow-panel"
          aria-label="Processing visualization"
        >
          <p className="eyebrow">LOCAL WORKFLOW</p>
          <div
            className="workflow-progress"
            role="progressbar"
            aria-label="Demonstration stage progress"
            aria-valuemin={0}
            aria-valuemax={6}
            aria-valuenow={state.step}
          >
            <span style={{ height: `${progress}%`, width: `${progress}%` }} />
          </div>
          <ol>
            {stages.map((stage, index) => (
              <li
                key={stage}
                className={
                  index < state.step
                    ? "done"
                    : index === state.step && state.started
                      ? "current"
                      : ""
                }
              >
                <span className="stage-indicator">
                  {index < state.step
                    ? "✓"
                    : String(index + 1).padStart(2, "0")}
                </span>
                <div>
                  <strong>{stage}</strong>
                  <small>
                    {index < state.step
                      ? "Illustrated"
                      : index === state.step && state.running
                        ? "In progress"
                        : "Sample workflow"}
                  </small>
                </div>
              </li>
            ))}
          </ol>
          <div className="workflow-note">
            <svg
              width="35"
              height="35"
              viewBox="0 0 36 36"
              fill="none"
              stroke="currentColor"
              aria-hidden="true"
            >
              <rect x="7" y="15" width="22" height="17" rx="3" />
              <path d="M12 15V9a6 6 0 0 1 12 0v6" />
            </svg>
            <p>
              Inside your
              <br />
              privacy boundary.
            </p>
            <small>
              Conceptual animation.
              <br />
              No inference requests.
            </small>
          </div>
        </section>
        <section
          className="intelligence-panel"
          aria-label="Extracted intelligence"
        >
          <div className="intelligence-heading">
            <span className="eyebrow">STRUCTURED INTELLIGENCE</span>
            <h2>The terms, connected.</h2>
            <p>Choose a finding to inspect its source.</p>
          </div>
          <div className="demo-tabs" role="group" aria-label="Result view">
            {(["Overview", "Details", "JSON", "Review"] as const).map((tab) => (
              <button
                key={tab}
                aria-pressed={mode === tab}
                onClick={() => setMode(tab)}
              >
                {tab}
              </button>
            ))}
          </div>
          <div className="results-scroll" ref={resultsRef}>
            {mode === "Overview" ? (
              <div className="finding-list">
                {findings.map((f, index) => {
                  const revealed =
                    !state.started ||
                    state.step === 6 ||
                    index < Math.ceil((state.step / 6) * findings.length);
                  return (
                    <button
                      key={f.id}
                      className={`finding ${selected === f.id ? "active" : ""} ${revealed ? "revealed" : "pending"}`}
                      aria-pressed={selected === f.id}
                      onClick={() => select(f, true)}
                      disabled={!revealed}
                    >
                      <span className="finding-label">
                        {f.label}
                        <small
                          className={
                            f.status === "Requires review"
                              ? "review-status"
                              : ""
                          }
                        >
                          {f.status}
                        </small>
                      </span>
                      <strong>{f.value}</strong>
                      <span className="finding-evidence">
                        {f.clauseId
                          ? `Evidence available · p.${clauses.find((c) => c.id === f.clauseId)?.page}`
                          : "No supporting clause"}
                      </span>
                    </button>
                  );
                })}
              </div>
            ) : null}
            {mode === "Details" ? (
              <div className="finding-details">
                <label htmlFor="detail-field">Select a field</label>
                <select
                  id="detail-field"
                  value={selected}
                  onChange={(e) =>
                    select(findings.find((f) => f.id === e.target.value)!)
                  }
                >
                  {findings.map((f) => (
                    <option key={f.id} value={f.id}>
                      {f.label}
                    </option>
                  ))}
                </select>
                <h3>{active.label}</h3>
                <span className="tag">{active.status}</span>
                <p>{active.value}</p>
                <h4>Source evidence</h4>
                {active.quote ? (
                  <blockquote>{active.quote}</blockquote>
                ) : (
                  <p>No supporting clause exists in this sample.</p>
                )}
                <p>{active.note}</p>
                <p className="caption">
                  {active.category
                    ? `CUAD category: ${active.category}`
                    : "Product metadata extension; not a CUAD category."}
                </p>
                <button
                  className="quiet-button"
                  disabled={!active.clauseId}
                  onClick={() => select(active, true)}
                >
                  Show evidence in document
                </button>
              </div>
            ) : null}
            {mode === "JSON" ? (
              <div className="json-view">
                <p className="caption">
                  Immutable sample results. Review decisions are separate.
                </p>
                <pre tabIndex={0} aria-label="Structured sample JSON">
                  {JSON.stringify(sampleOutput(reviews), null, 2)}
                </pre>
                <button
                  className="quiet-button"
                  onClick={() =>
                    downloadSample(
                      JSON.stringify(sampleOutput(reviews), null, 2),
                      "dockument-sample.json",
                    )
                  }
                >
                  Download JSON
                </button>
              </div>
            ) : null}
            {mode === "Review" ? (
              <form
                className="sample-review"
                onSubmit={(e) => {
                  e.preventDefault();
                  setReviews((r) => [
                    ...r,
                    {
                      sequence: r.length + 1,
                      fieldId: selected,
                      decision,
                      note: note.trim(),
                    },
                  ]);
                  setNote("");
                  setAnnouncement(
                    "Review appended. Original sample result is unchanged.",
                  );
                }}
              >
                <p className="tag">Sample review · this session only</p>
                <label htmlFor="review-field">Finding to review</label>
                <select
                  id="review-field"
                  value={selected}
                  onChange={(e) =>
                    select(findings.find((f) => f.id === e.target.value)!)
                  }
                >
                  {findings.map((f) => (
                    <option key={f.id} value={f.id}>
                      {f.label}
                    </option>
                  ))}
                </select>
                <blockquote>{active.quote ?? "No evidence found."}</blockquote>
                <label htmlFor="review-decision">Review decision</label>
                <select
                  id="review-decision"
                  value={decision}
                  onChange={(e) =>
                    setDecision(e.target.value as typeof decision)
                  }
                >
                  <option>Accepted</option>
                  <option>Flagged</option>
                </select>
                <label htmlFor="review-note">Review note</label>
                <textarea
                  id="review-note"
                  maxLength={500}
                  required
                  value={note}
                  onChange={(e) => setNote(e.target.value)}
                  placeholder="Explain your sample decision…"
                />
                <button className="button small" disabled={!note.trim()}>
                  Append sample review
                </button>
                <p className="caption">
                  Original results remain unchanged. Reviews are not saved to a
                  server and are cleared when you leave this page.
                </p>
                <h3>Review history</h3>
                {reviews.length ? (
                  <ol>
                    {reviews.map((r) => (
                      <li key={r.sequence}>
                        <strong>
                          {findings.find((f) => f.id === r.fieldId)?.label} ·{" "}
                          {r.decision}
                        </strong>
                        <p>{r.note}</p>
                      </li>
                    ))}
                  </ol>
                ) : (
                  <p>No sample reviews yet.</p>
                )}
              </form>
            ) : null}
          </div>
          <div className="results-footer">
            <button
              className="quiet-button"
              onClick={() =>
                downloadSample(
                  reportText(reviews),
                  "dockument-sample-report.txt",
                )
              }
            >
              Download sample report
            </button>
            <span className="mono">14 FIELDS</span>
          </div>
        </section>
      </div>
      <p className="sr-only" role="status">
        {announcement}
      </p>
      <p className="demo-disclaimer">
        Interactive product demonstration · Fictional agreement and precomputed
        results. The animation illustrates a workflow; it does not measure
        processing time or run an extraction engine.
      </p>
    </div>
  );
}
