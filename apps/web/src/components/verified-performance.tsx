"use client";
import { useEffect, useRef, useState } from "react";
import type { VerifiedPerformance } from "@/lib/performance";
const DURATION = 1100;
function signed(value: number) {
  return (value > 0 ? "+" : "") + value.toFixed(2);
}
/** Receives only validated measurements from the server-side publication gate. */
export function VerifiedPerformanceComparison({
  comparison: p,
}: {
  comparison: VerifiedPerformance;
}) {
  const ref = useRef<HTMLDivElement>(null);
  // SSR/no-JS and reduced-motion readers see the final values immediately.
  const [progress, setProgress] = useState(1);
  useEffect(() => {
    const element = ref.current;
    const media = window.matchMedia("(prefers-reduced-motion: reduce)");
    if (
      !element ||
      media.matches ||
      typeof IntersectionObserver === "undefined"
    )
      return;
    let frame = 0;
    let start: number | undefined;
    const tick = (time: number) => {
      start ??= time;
      const fraction = Math.min(1, Math.max(0, (time - start) / DURATION));
      setProgress(1 - Math.pow(1 - fraction, 3));
      if (fraction < 1) frame = requestAnimationFrame(tick);
    };
    const observer = new IntersectionObserver(
      (entries) => {
        if (!entries.some((entry) => entry.isIntersecting)) return;
        observer.disconnect();
        frame = requestAnimationFrame(tick);
      },
      { threshold: 0.25 },
    );
    const reduceMotion = () => {
      if (media.matches) {
        cancelAnimationFrame(frame);
        observer.disconnect();
        setProgress(1);
      }
    };
    observer.observe(element);
    media.addEventListener("change", reduceMotion);
    return () => {
      cancelAnimationFrame(frame);
      observer.disconnect();
      media.removeEventListener("change", reduceMotion);
    };
  }, []);
  const improved = p.relativeImprovement > 0;
  return (
    <div ref={ref} className="performance-comparison benchmark-verified">
      <div className="benchmark-caption">
        <span className="tag">Verified comparison</span>
        <span>{p.evidence.scopeLabel}</span>
      </div>
      <div className="benchmark-showcase">
        <div className="benchmark-bars">
          {[
            { name: p.baselineModel, score: p.baselineScore },
            { name: p.currentModel, score: p.currentScore },
          ].map(({ name, score }) => (
            <div key={name}>
              <div className="benchmark-label">
                <span>{name}</span>
                <strong>
                  <span className="sr-only">
                    {score.toFixed(2)}% {p.metric}
                  </span>
                  <span aria-hidden="true" data-benchmark-counter>
                    {(score * progress).toFixed(2)}% <small>{p.metric}</small>
                  </span>
                </strong>
              </div>
              <div className="benchmark-track" aria-hidden="true">
                <span style={{ width: score * progress + "%" }} />
              </div>
            </div>
          ))}
        </div>
        <div className="benchmark-improvement">
          <span className="sr-only">
            {signed(p.relativeImprovement)}% relative{" "}
            {improved ? "improvement" : "change"};{" "}
            {signed(p.absoluteImprovement)} percentage points.
          </span>
          <div aria-hidden="true">
            <strong data-benchmark-counter>
              {signed(p.relativeImprovement * progress)}
              <span>%</span>
            </strong>
            <p>
              relative Presence F1
              <br />
              {improved ? "improvement" : "change"}
            </p>
            <small>{signed(p.absoluteImprovement)} percentage points</small>
          </div>
        </div>
      </div>
      <div className="benchmark-proof">
        <a href={p.evidence.reportHref}>View verified benchmark report</a>
        <span>Verified {p.evidence.verifiedOn}</span>
      </div>
      <p className="caption">
        Presence F1 measures clause-presence detection, not general contract
        analysis accuracy.
      </p>
    </div>
  );
}
