import {
  performanceConfiguration,
  verifiedPerformance,
} from "@/lib/performance";
import { VerifiedPerformanceComparison } from "./verified-performance";
export function PerformanceComparison() {
  const comparison = verifiedPerformance(performanceConfiguration);
  if (comparison)
    return <VerifiedPerformanceComparison comparison={comparison} />;
  return (
    <div className="performance-comparison benchmark-pending">
      <div className="benchmark-seal" aria-hidden="true">
        <svg viewBox="0 0 48 48" fill="none" stroke="currentColor">
          <path d="M12 34V23m12 11V15m12 19V7" strokeWidth="3" />
          <path d="M5 40h38" strokeOpacity=".35" />
        </svg>
      </div>
      <div>
        <p className="eyebrow">EVIDENCE BEFORE NUMBERS</p>
        <h3>Verified comparison pending.</h3>
        <p>
          Matched Presence F1 scores and measured improvements will appear here
          once validation is complete.
        </p>
        <span className="caption">
          Clause-presence detection. Not general contract analysis accuracy.
        </span>
      </div>
    </div>
  );
}
