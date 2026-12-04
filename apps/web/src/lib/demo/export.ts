import { clauses, findings, sampleContract } from "./contract";
export type SampleReview = Readonly<{
  sequence: number;
  fieldId: string;
  decision: "Accepted" | "Flagged";
  note: string;
}>;
export function sampleOutput(reviews: readonly SampleReview[]) {
  return {
    demonstration: "Precomputed synthetic sample — not live analysis",
    document: sampleContract,
    results: findings.map((f) => ({
      ...f,
      page: clauses.find((c) => c.id === f.clauseId)?.page ?? null,
    })),
    reviews,
  };
}
export function reportText(reviews: readonly SampleReview[]) {
  return [
    "DOCKUMENT.AI — SAMPLE EXTRACTION REPORT",
    "Precomputed synthetic sample. Not live analysis or legal advice.",
    sampleContract.title,
    "",
    ...findings.map(
      (f) =>
        `${f.label}: ${f.value}\nStatus: ${f.status}\nEvidence: ${f.quote ?? "None"}\nNote: ${f.note}\n`,
    ),
    "APPEND-ONLY SAMPLE REVIEW HISTORY (this browser session)",
    ...reviews.map(
      (r) => `${r.sequence}. ${r.fieldId}: ${r.decision} — ${r.note}`,
    ),
  ].join("\n");
}
export function downloadSample(
  content: string,
  filename: "dockument-sample.json" | "dockument-sample-report.txt",
) {
  const url = URL.createObjectURL(
    new Blob([content], {
      type: filename.endsWith("json")
        ? "application/json"
        : "text/plain;charset=utf-8",
    }),
  );
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
