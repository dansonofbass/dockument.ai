/** Research objectives never substitute for measured benchmark results. */
export type BenchmarkScores = Readonly<{
  baselineScore: number;
  currentScore: number;
}>;
export type VerifiedBenchmark = BenchmarkScores &
  Readonly<{
    status: "verified";
    evidence: Readonly<{
      reportHref: string;
      verifiedOn: string;
      baselineRunId: string;
      modelRunId: string;
      scopeLabel: string;
    }>;
  }>;
export type PerformanceConfiguration = Readonly<{
  baselineModel: string;
  currentModel: string;
  metric: "Presence F1";
  target: Readonly<{
    relativeImprovementPercent: number;
    status: "research-target";
  }>;
  benchmark: Readonly<{ status: "pending-validation" }> | VerifiedBenchmark;
}>;
export const performanceConfiguration: PerformanceConfiguration = {
  baselineModel: "RoBERTa CUAD baseline",
  currentModel: "dockument.ai extraction model",
  metric: "Presence F1",
  target: { relativeImprovementPercent: 14, status: "research-target" },
  // No matched, validated artifacts are available for the requested comparison.
  // Publish only after attaching actual reviewed report/run provenance below.
  benchmark: { status: "pending-validation" },
};
export function improvements({ baselineScore, currentScore }: BenchmarkScores) {
  if (
    !Number.isFinite(baselineScore) ||
    !Number.isFinite(currentScore) ||
    baselineScore <= 0 ||
    baselineScore > 100 ||
    currentScore < 0 ||
    currentScore > 100
  )
    return null;
  const absoluteImprovement = currentScore - baselineScore;
  const relativeImprovement = (absoluteImprovement / baselineScore) * 100;
  if (!Number.isFinite(relativeImprovement)) return null;
  return {
    absoluteImprovement,
    relativeImprovement,
  };
}
export function verifiedPerformance(config: PerformanceConfiguration) {
  if (config.benchmark.status !== "verified") return null;
  const { evidence } = config.benchmark;
  if (!Object.values(evidence).every((value) => value.trim().length > 0))
    return null;
  const validDate =
    /^\d{4}-\d{2}-\d{2}$/.test(evidence.verifiedOn) &&
    new Date(evidence.verifiedOn).toJSON()?.slice(0, 10) ===
      evidence.verifiedOn;
  const safeReport =
    /^\/(?!\/)[a-zA-Z0-9/_.,-]+$/.test(evidence.reportHref) ||
    /^https:\/\/[^\s]+$/.test(evidence.reportHref);
  const derived = improvements(config.benchmark);
  if (!derived || !validDate || !safeReport) return null;
  return {
    baselineModel: config.baselineModel,
    currentModel: config.currentModel,
    metric: config.metric,
    baselineScore: config.benchmark.baselineScore,
    currentScore: config.benchmark.currentScore,
    evidence,
    ...derived,
  };
}
export type VerifiedPerformance = NonNullable<
  ReturnType<typeof verifiedPerformance>
>;
