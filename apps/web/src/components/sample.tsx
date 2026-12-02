"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import type { Sample } from "@/lib/types";
import { saveBlob } from "@/lib/api";
export function SamplePreview({ compact = false }: { compact?: boolean }) {
  const [sample, setSample] = useState<Sample | null>(null);
  const [index, setIndex] = useState(0);
  const [tab, setTab] = useState("Evidence");
  const [error, setError] = useState("");
  useEffect(() => {
    fetch("/samples/contract.json")
      .then((r) => {
        if (!r.ok) throw Error("Sample unavailable");
        return r.json();
      })
      .then(setSample)
      .catch((e) => setError(e.message));
  }, []);
  if (!sample)
    return (
      <div className="demo-shell" role="status">
        {error || "Loading the precomputed sample…"}
      </div>
    );
  const findings = sample.results.filter((r) => r.values.length);
  const active = findings[index];
  const evidence = active?.values[0].evidence[0];
  const p =
    sample.pages.find((p) => p.number === evidence?.page) || sample.pages[0];
  const before = evidence ? p.text.slice(0, evidence.char_start) : p.text;
  const after = evidence ? p.text.slice(evidence.char_end) : "";
  return (
    <div className={"demo-shell " + (compact ? "compact" : "")}>
      <div className="panel-top">
        <span className="file-icon">▤</span> sample-services-agreement.pdf{" "}
        <span className="tag">SYNTHETIC</span>
      </div>
      <div className="demo-tools">
        <span>PRECOMPUTED · DETERMINISTIC BASELINE</span>
        <span>{sample.pages.length} pages</span>
      </div>
      <div className="demo-content">
        <div className="paper-holder">
          <div className="paper">
            <div className="paper-brand">NORTHSTAR / FIELDWORK</div>
            <h3>SERVICES AGREEMENT</h3>
            <p className="paper-meta">
              Synthetic document · demonstration only
            </p>
            <div className="paper-text">
              {before}
              {evidence && <mark>{evidence.quote}</mark>}
              {after}
            </div>
            <div className="paper-page">PAGE {p.number}</div>
          </div>
          <span className="caption">
            Text view of the original sample ·{" "}
            <a
              href={`/samples/contract.pdf#page=${p.number}`}
              target="_blank"
              rel="noreferrer"
            >
              Open PDF
            </a>
          </span>
        </div>
        <div className="findings">
          <div className="findings-heading">
            <p className="eyebrow">CONTRACT INTELLIGENCE</p>
            <h3>What the contract says.</h3>
          </div>
          <div role="tablist" aria-label="Result view" className="tabs">
            {["Evidence", "JSON"].map((t) => (
              <button
                role="tab"
                aria-selected={tab === t}
                key={t}
                onClick={() => setTab(t)}
              >
                {t}
              </button>
            ))}
          </div>
          {tab === "JSON" ? (
            <pre className="json">{JSON.stringify(active, null, 2)}</pre>
          ) : (
            <>
              <label className="select-label">
                Extracted category
                <select
                  value={index}
                  onChange={(e) => setIndex(Number(e.target.value))}
                >
                  {findings.map((r, i) => (
                    <option key={r.category} value={i}>
                      {r.category.replaceAll("_", " ")}
                    </option>
                  ))}
                </select>
              </label>
              {active && (
                <>
                  <div className="finding-value">
                    <span className="verified">Source verified</span>
                    <h4>{active.category.replaceAll("_", " ")}</h4>
                    <p>{active.values[0].normalized_value}</p>
                  </div>
                  <div className="quote">
                    <span className="eyebrow">
                      SOURCE / PAGE {evidence?.page}
                    </span>
                    <blockquote>“{evidence?.quote}”</blockquote>
                    <small>Exact source offsets · human review pending</small>
                  </div>
                </>
              )}
            </>
          )}
          <div className="demo-bottom">
            {compact ? (
              <Link href="/playground">Inspect the complete sample</Link>
            ) : (
              <button
                onClick={() =>
                  saveBlob(
                    new Blob([JSON.stringify(sample, null, 2)], {
                      type: "application/json",
                    }),
                    "sample-results.json",
                  )
                }
              >
                Export sample JSON
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
