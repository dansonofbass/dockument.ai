"use client";
import { useEffect, useState } from "react";
type Report = {
  id: string;
  dataset: string;
  split: string;
  documents: number;
  questions: number;
  metrics: Record<string, number>;
  categories: Record<
    string,
    { count: number; token_f1: number; exact_match: number }
  >;
  configuration: Record<string, string>;
  duration_seconds: number;
};
export default function Evaluations() {
  const [data, setData] = useState<Report | null>(null);
  const [error, setError] = useState("");
  useEffect(() => {
    fetch("/reports/latest.json")
      .then((r) => {
        if (!r.ok) throw Error("No evaluation report has been generated.");
        return r.json();
      })
      .then(setData)
      .catch((e) => setError(e.message));
  }, []);
  return (
    <div className="wrap section">
      <p className="eyebrow">MEASURED RESULTS</p>
      <h1 className="page-title">Evaluation, with the scope attached.</h1>
      <p>
        Scores describe the saved run below. They do not establish legal
        accuracy or production performance.
      </p>
      {error && <p className="empty">{error}</p>}
      {data ? (
        <>
          <p className="notice">
            {data.dataset} · {data.split} · {data.documents} documents ·{" "}
            {data.questions} category questions. Custom evidence-span scoring,
            not an official full CUAD benchmark.
          </p>
          <div className="manifest">
            <dl>
              {Object.entries(data.metrics).map(([key, val]) => (
                <div key={key}>
                  <dt>{key.replaceAll("_", " ")}</dt>
                  <dd>{val.toFixed(4)}</dd>
                </div>
              ))}
            </dl>
          </div>
          <h2 style={{ marginTop: 40 }}>Run configuration</h2>
          <pre className="json">
            {JSON.stringify(data.configuration, null, 2)}
          </pre>
          <p>
            {data.duration_seconds.toFixed(2)} seconds for this run.
            Small-sample timing is not a throughput guarantee.
          </p>
          <a href="/reports/latest.json" download className="text-link">
            Download raw report
          </a>
          <div className="table-scroll">
            <table>
              <thead>
                <tr>
                  <th>Category</th>
                  <th>Questions</th>
                  <th>Token F1</th>
                  <th>Exact match</th>
                </tr>
              </thead>
              <tbody>
                {Object.entries(data.categories).map(([name, row]) => (
                  <tr key={name}>
                    <td>{name}</td>
                    <td>{row.count}</td>
                    <td>{row.token_f1.toFixed(3)}</td>
                    <td>{row.exact_match.toFixed(3)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      ) : (
        !error && <p role="status">Loading saved report…</p>
      )}
    </div>
  );
}
