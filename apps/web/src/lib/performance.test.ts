import { describe, expect, it } from "vitest";
import {
  improvements,
  performanceConfiguration,
  verifiedPerformance,
  type PerformanceConfiguration,
  type VerifiedBenchmark,
} from "./performance";

// Synthetic test measurements only; never imported by a public route.
export const syntheticBenchmark: VerifiedBenchmark = {
  status: "verified",
  baselineScore: 60,
  currentScore: 66,
  evidence: {
    reportHref: "/docs/evaluation",
    verifiedOn: "2026-12-05",
    baselineRunId: "synthetic-baseline",
    modelRunId: "synthetic-model",
    scopeLabel: "Synthetic component test",
  },
};
describe("verified benchmark publication", () => {
  it("keeps the 14% research target separate and withholds missing measurements", () => {
    expect(performanceConfiguration.target).toEqual({
      relativeImprovementPercent: 14,
      status: "research-target",
    });
    expect(performanceConfiguration.benchmark).toEqual({
      status: "pending-validation",
    });
    expect(verifiedPerformance(performanceConfiguration)).toBeNull();
  });
  it("calculates both improvements from measured scores, never the target", () => {
    const config: PerformanceConfiguration = {
      ...performanceConfiguration,
      benchmark: syntheticBenchmark,
    };
    expect(verifiedPerformance(config)?.relativeImprovement).toBe(10);
    expect(verifiedPerformance(config)?.absoluteImprovement).toBe(6);
    expect(
      verifiedPerformance({
        ...config,
        target: { relativeImprovementPercent: 99, status: "research-target" },
      }),
    ).toEqual(verifiedPerformance(config));
  });
  it("retains zero or negative changes without inventing an improvement", () => {
    expect(improvements({ baselineScore: 80, currentScore: 80 })).toEqual({
      absoluteImprovement: 0,
      relativeImprovement: 0,
    });
    expect(improvements({ baselineScore: 80, currentScore: 60 })).toEqual({
      absoluteImprovement: -20,
      relativeImprovement: -25,
    });
  });
  it.each([
    [0, 60],
    [-1, 60],
    [101, 66],
    [60, -1],
    [60, 101],
    [NaN, 66],
    [60, Infinity],
  ])("rejects invalid score pairs %s / %s", (baselineScore, currentScore) => {
    expect(improvements({ baselineScore, currentScore })).toBeNull();
    expect(
      verifiedPerformance({
        ...performanceConfiguration,
        benchmark: { ...syntheticBenchmark, baselineScore, currentScore },
      }),
    ).toBeNull();
  });
  it.each([
    { reportHref: "" },
    { reportHref: "javascript:alert(1)" },
    { reportHref: "//untrusted.example/report" },
    { verifiedOn: "2026-02-30" },
    { baselineRunId: " " },
    { modelRunId: "" },
    { scopeLabel: "" },
  ])("rejects incomplete or unsafe verification evidence %s", (change) => {
    expect(
      verifiedPerformance({
        ...performanceConfiguration,
        benchmark: {
          ...syntheticBenchmark,
          evidence: { ...syntheticBenchmark.evidence, ...change },
        },
      }),
    ).toBeNull();
  });
});
