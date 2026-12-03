"use client";
import { useState } from "react";

export type EligibleModel = {
  id: string;
  provider?: string;
  name?: string;
  eligible?: boolean;
  contract_compatible?: boolean;
  eligibility_label?: string;
  eligibility_reason?: string;
  eligibility?: string;
  modalities?: string[];
  structured_output?: boolean;
  context_length?: number | null;
  max_output_tokens?: number | null;
  pricing_url?: string;
  verified_on?: string | null;
  rate_limits?: Record<string, number | string> | null;
};

export default function ModelPicker({
  models,
  value,
  onChange,
  disabled = false,
}: {
  models: EligibleModel[];
  value: string;
  onChange: (id: string) => void;
  disabled?: boolean;
}) {
  const [freeOnly, setFreeOnly] = useState(true);
  const visible = models.filter(
    (m) => m.contract_compatible !== false && (!freeOnly || m.eligible),
  );
  const selected = models.find((m) => m.id === value);
  return (
    <>
      <label className="consent">
        <input
          type="checkbox"
          checked={freeOnly}
          onChange={(e) => setFreeOnly(e.target.checked)}
        />
        Free models only
      </label>
      <label>
        Exact model
        <select
          disabled={disabled || !visible.length}
          value={value}
          onChange={(e) => onChange(e.target.value)}
        >
          <option value="">
            {models.length
              ? "Select an eligible text model"
              : "Connect to discover models"}
          </option>
          {visible.map((m) => (
            <option key={m.id} value={m.id} disabled={!m.eligible}>
              {m.id} · {m.eligibility_label || "Eligibility not verified"}
            </option>
          ))}
        </select>
      </label>
      {models.length > 0 && !visible.length && (
        <p className="notice">
          No documented free text model is available for this credential.
          Refresh the model list, verify the provider account, or ask the owner
          to review an exact model using its official pricing documentation.
          Paid and unknown models cannot be used under the free-only policy.
        </p>
      )}
      {selected && (
        <div className="model-details">
          <p>{selected.eligibility_label}</p>
          <p>
            Model inputs (this app sends text only): {selected.modalities?.join(", ") || "Not reported"} ·{" "}
            {selected.structured_output
              ? "Native structured JSON"
              : "JSON mode with strict application validation"}{" "}
            · context {selected.context_length ?? "not reported"} tokens ·
            output limit {selected.max_output_tokens ?? "not reported"}
          </p>
          {selected.pricing_url && (
            <p>
              <a
                className="text-link"
                href={selected.pricing_url}
                target="_blank"
                rel="noreferrer"
              >
                Official pricing / free-tier limits
              </a>
              {selected.verified_on && ` · reviewed ${selected.verified_on}`}
            </p>
          )}
          {selected.rate_limits && (
            <p className="caption">
              Published limits:{" "}
              {Object.entries(selected.rate_limits)
                .filter(([k]) => k !== "scope")
                .map(([k, v]) => `${k.replaceAll("_", " ")}: ${v}`)
                .join(" · ")}
              . Actual account limits may differ.
            </p>
          )}
          <p className="caption">
            Model availability and documented free-tier access are checked
            separately. Your account’s billing eligibility cannot be guaranteed
            by model discovery; confirm it before processing.
          </p>
        </div>
      )}
    </>
  );
}
