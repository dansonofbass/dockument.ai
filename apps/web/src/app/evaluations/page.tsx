"use client";
import { useEffect, useState } from "react";
type Report = {
  id: string;
  dataset: string;
  split: string;
  documents: number;
  questions: number;
  metrics: Record<string, number | null>;
  categories: Record<string, Record<string, number | null>>;
  configuration: Record<string, string | null>;
  duration_seconds: number;
  complete?: boolean;
};
export default function Evaluations() {
  const [data, setData] = useState<Report | null>(null);
  const [runs, setRuns] = useState<{ file: string; label: string }[]>([]);
  const [file, setFile] = useState("latest.json");
  const [error, setError] = useState("");
  useEffect(() => {
    fetch("/reports/index.json")
      .then((r) => (r.ok ? r.json() : []))
      .then(setRuns)
      .catch(() => setRuns([]));
  }, []);
  useEffect(() => {
    let active = true;
    fetch("/reports/" + file)
      .then((r) => {
        if (!r.ok) throw Error("No saved evaluation report is available.");
        return r.json();
      })
      .then((d) => {
        if (active) {
          setData(d);
          setError("");
        }
      })
      .catch((e) => {
        if (active) setError(e.message);
      });
    return () => {
      active = false;
    };
  }, [file]);
  return (
    <div className="wrap section">
      <p className="eyebrow">MEASURED RESULTS</p>
      <h1 className="page-title">Evaluation, with the scope attached.</h1>
      <p>
        Custom evidence-span scoring. These results do not establish legal
        accuracy or reproduce the official CUAD scorer.
      </p>
      <label>
        Saved run
        <select
          value={file}
          onChange={(e) => {
            setData(null);
            setError("");
            setFile(e.target.value);
          }}
        >
          <option value="latest.json">
            Historical baseline · 3 validation contracts
          </option>
          {runs.map((r) => (
            <option key={r.file} value={r.file}>
              {r.label}
            </option>
          ))}
        </select>
      </label>
      {error && (
        <p className="error" role="alert">
          {error}
        </p>
      )}
      {data ? (
        <>
          <p className="notice">
            {data.dataset} · {data.split} · {data.documents} contracts ·{" "}
            {data.questions} questions.{" "}
            {data.complete === false
              ? "Incomplete run."
              : "Completed saved run."}
          </p>
          <div className="manifest">
            <dl>
              {Object.entries(data.metrics).map(([key, value]) => (
                <div key={key}>
                  <dt>{key.replaceAll("_", " ")}</dt>
                  <dd>
                    {value === null
                      ? "Not measured"
                      : Number.isInteger(value) && value > 1
                        ? value
                        : value.toFixed(4)}
                  </dd>
                </div>
              ))}
            </dl>
          </div>
          <h2 style={{ marginTop: 40 }}>Configuration and provenance</h2>
          <pre className="json">
            {JSON.stringify(data.configuration, null, 2)}
          </pre>
          <p>
            {data.duration_seconds.toFixed(2)} seconds summed processing time.
            Checkpoints preserve completed work; this is not a throughput
            guarantee.
          </p>
          <a className="text-link" href={"/reports/" + file} download>
            Download aggregate report
          </a>
          <div
            className="table-scroll"
            tabIndex={0}
            role="region"
            aria-label="Category evaluation results"
          >
            <table>
              <thead>
                <tr>
                  <th>Category</th>
                  <th>Token F1</th>
                  <th>Exact match</th>
                  <th>False positives</th>
                  <th>False negatives</th>
                </tr>
              </thead>
              <tbody>
                {Object.entries(data.categories).map(([name, row]) => (
                  <tr key={name}>
                    <td>{name}</td>
                    <td>
                      {(row.positive_token_f1 ?? row.token_f1 ?? 0).toFixed(3)}
                    </td>
                    <td>{(row.exact_match ?? 0).toFixed(3)}</td>
                    <td>{row.false_positives ?? "Not measured"}</td>
                    <td>{row.false_negatives ?? "Not measured"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      ) : (
        !error && <p role="status">Loading saved run…</p>
      )}
    </div>
  );
}
