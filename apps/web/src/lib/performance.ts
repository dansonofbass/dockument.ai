/** Owner-supplied preliminary comparison. Matched run artifacts were not located
 * in this checkout; never present these numbers as independently verified. */
export type PerformanceConfiguration = Readonly<{
  baselineModel: string; currentModel: string; metric: "Presence F1";
  baselineScore: number; currentScore: number;
  evaluationStatus: string; provenance: string;
}>;
export const performanceConfiguration: PerformanceConfiguration = {
  baselineModel: "RoBERTa CUAD baseline", currentModel: "dockument.ai extraction model",
  metric: "Presence F1", baselineScore: 89.54, currentScore: 92.67,
  evaluationStatus: "Preliminary contract-validation comparison · owner-reported",
  provenance: "Scores supplied by the project owner. Matched evaluation artifacts and model configuration require verification before a validated comparison can be published.",
};
export function improvements(config: Pick<PerformanceConfiguration, "baselineScore" | "currentScore">) {
  const absoluteImprovement = config.currentScore - config.baselineScore;
  return { absoluteImprovement, relativeImprovement: config.baselineScore > 0 ? absoluteImprovement / config.baselineScore * 100 : null };
}
export const performance = { ...performanceConfiguration, ...improvements(performanceConfiguration) };
