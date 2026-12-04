import { describe, expect, it } from "vitest";
import { readFileSync } from "node:fs";
import { clauses, findings } from "./contract";
import { demoReducer, initialState } from "./state";
import { reportText, sampleOutput } from "./export";
import { publicEndpoint } from "../showcase-policy";
describe("synthetic evidence integrity", () => {
  it("has exact source text for every found value and quote", () => {
    for (const finding of findings) {
      if (finding.clauseId) {
        const clause = clauses.find((c) => c.id === finding.clauseId)!;
        expect(clause.text).toContain(finding.value);
        expect(clause.text).toContain(finding.quote);
        expect(clause.region.top + clause.region.height).toBeLessThanOrEqual(
          96,
        );
      } else {
        expect(finding.status).toBe("Not found");
        expect(finding.quote).toBeNull();
      }
    }
  });
  it("uses official CUAD names without inventing categories", () => {
    const registry = JSON.parse(
      readFileSync("../../packages/contracts/categories.json", "utf8"),
    ) as { name: string }[];
    for (const finding of findings.filter((f) => f.category))
      expect(registry.map((c) => c.name)).toContain(finding.category);
  });
  it("keeps review history separate from immutable sample results", () => {
    const original = JSON.stringify(findings);
    const reviews = [
      {
        sequence: 1,
        fieldId: "law",
        decision: "Flagged" as const,
        note: "Synthetic test",
      },
    ];
    expect(sampleOutput(reviews).reviews).toEqual(reviews);
    expect(JSON.stringify(findings)).toBe(original);
    expect(reportText(reviews)).toContain("Precomputed synthetic sample");
    expect(reportText(reviews)).toContain("law: Flagged");
    expect(
      sampleOutput([]).results.find((f) => f.id === "insurance")?.page,
    ).toBeNull();
  });
});
describe("deterministic processing controls", () => {
  it("starts, pauses, ignores stale ticks, steps, completes and replays", () => {
    let state = demoReducer(initialState, { type: "start" });
    state = demoReducer(state, { type: "tick" });
    expect(state.step).toBe(1);
    state = demoReducer(state, { type: "pause" });
    expect(state.running).toBe(false);
    expect(demoReducer(state, { type: "tick" })).toBe(state);
    state = demoReducer(state, { type: "next" });
    expect(state.step).toBe(2);
    expect(state.running).toBe(false);
    state = demoReducer(state, { type: "start" });
    for (let i = 0; i < 8; i++) state = demoReducer(state, { type: "tick" });
    expect(state.step).toBe(6);
    expect(state.running).toBe(false);
    expect(demoReducer(state, { type: "replay" })).toEqual({
      step: 0,
      running: true,
      started: true,
    });
  });
});
describe("honest performance and public policy", () => {
  it("permits only contact submission and denies every engine request", () => {
    expect(publicEndpoint(["v1", "early-access"], "POST")).toBe(true);
    for (const path of [
      "public/extract",
      "public/parse",
      "public/providers/test",
      "documents",
      "admin/settings",
      "jobs/test",
      "early-access",
    ])
      expect(publicEndpoint(["v1", ...path.split("/")], "GET")).toBe(false);
    expect(publicEndpoint(["v1", "public", "extract"], "POST")).toBe(false);
  });
});
