"use client";
import { useState } from "react";
export function HeroArt() {
  const [paused, setPaused] = useState(false);
  return (
    <div
      className={`hero-art ${paused ? "art-paused" : ""}`}
      aria-label="Illustration of sample contract evidence connected to structured fields"
    >
      <button
        className="art-motion-control"
        aria-pressed={paused}
        onClick={() => setPaused(!paused)}
      >
        {paused ? "Play illustration" : "Pause illustration"}
      </button>
      <div className="art-orbit" />
      <div className="art-label mono">DOCUMENT → EVIDENCE → INTELLIGENCE</div>
      <div className="art-sheet back-sheet" />
      <div className="art-sheet">
        <div className="paper-meta">
          NORTHSTAR / MERIDIAN <span>SYNTHETIC SAMPLE</span>
        </div>
        <div className="paper-rule" />
        <h3>
          Software Development
          <br />
          Services Agreement
        </h3>
        <p className="paper-small">AGREEMENT · 14 JANUARY 2026</p>
        <div className="paper-lines">
          <i />
          <i />
          <i />
          <i />
        </div>
        <div className="paper-clause">
          <span>02 / TERM</span>
          <p>
            The term begins on 1 February 2026 and expires on 31 January 2027.
          </p>
        </div>
        <div className="paper-lines">
          <i />
          <i />
          <i />
        </div>
        <div className="paper-clause secondary-clause">
          <span>07 / GOVERNING LAW</span>
          <p>This Agreement is governed by the laws of England and Wales.</p>
        </div>
        <div className="scan-beam" />
      </div>
      <svg
        className="art-connectors"
        viewBox="0 0 600 530"
        fill="none"
        aria-hidden="true"
      >
        <path d="M260 255 H370 Q390 255 390 235 V170 H445" />
        <path d="M270 400 H380 Q410 400 410 385 V335 H445" />
        <circle cx="260" cy="255" r="4" />
        <circle cx="270" cy="400" r="4" />
      </svg>
      <div className="art-result result-one">
        <span className="mono">EFFECTIVE DATE</span>
        <strong>1 February 2026</strong>
        <small>
          <b>✓</b> Evidence available · p. 1
        </small>
      </div>
      <div className="art-result result-two">
        <span className="mono">GOVERNING LAW</span>
        <strong>England and Wales</strong>
        <small>
          <b>✓</b> Evidence available · p. 3
        </small>
      </div>
      <div className="art-privacy mono">▣ Designed for your infrastructure</div>
    </div>
  );
}
