"use client";
import Link from "next/link";
import { useRef, useState } from "react";
export function EarlyAccessForm() {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const feedback = useRef<HTMLDivElement>(null);
  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (busy) return;
    const form = event.currentTarget;
    const data = Object.fromEntries(new FormData(form));
    setBusy(true);
    setError("");
    try {
      const response = await fetch("/api/v1/early-access", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ ...data, consent: data.consent === "on" }),
        signal: AbortSignal.timeout(20000),
      });
      const payload = await response.json();
      if (!response.ok)
        throw new Error(
          response.status === 422
            ? "Please check your email and all required fields. Your use case must contain at least 10 characters."
            : payload.detail || "Unable to submit. Please try again.",
        );
      setSuccess(payload.message);
      form.reset();
    } catch (cause) {
      setError(
        cause instanceof Error && cause.name !== "TimeoutError"
          ? cause.message
          : "Registration is temporarily unavailable. Please try again later.",
      );
    } finally {
      setBusy(false);
      requestAnimationFrame(() => feedback.current?.focus());
    }
  }
  if (success)
    return (
      <div
        className="submission-success"
        ref={feedback}
        tabIndex={-1}
        role="status"
      >
        <span className="success-icon" aria-hidden="true">
          ✓
        </span>
        <p className="eyebrow">REQUEST RECEIVED</p>
        <h2>You’re on the list.</h2>
        <p>{success}</p>
        <p>
          We’ll use your details to respond to your request and share relevant
          release information. This does not guarantee access or a release date.
        </p>
        <Link className="button secondary" href="/demo">
          Explore the sample demo
        </Link>
      </div>
    );
  return (
    <form className="early-access-form" onSubmit={submit} aria-busy={busy}>
      <div ref={feedback} tabIndex={-1}>
        {error ? (
          <p className="form-error" role="alert">
            {error}
          </p>
        ) : null}
      </div>
      <div className="form-grid">
        <label>
          Full name <span>(required)</span>
          <input
            name="full_name"
            autoComplete="name"
            required
            minLength={2}
            maxLength={100}
          />
        </label>
        <label>
          Email address <span>(required)</span>
          <input
            name="email"
            type="email"
            autoComplete="email"
            required
            maxLength={254}
          />
        </label>
        <label>
          Company or organization <span>(required)</span>
          <input
            name="organization"
            autoComplete="organization"
            required
            minLength={2}
            maxLength={150}
          />
        </label>
        <label>
          Role <span>(required)</span>
          <input
            name="role"
            autoComplete="organization-title"
            required
            minLength={2}
            maxLength={100}
          />
        </label>
        <label className="full-width">
          I’d like to
          <select name="purpose" defaultValue="Join early access">
            {[
              "Join early access",
              "Request product information",
              "Send a message",
              "Evaluate the offline product",
            ].map((v) => (
              <option key={v}>{v}</option>
            ))}
          </select>
        </label>
        <label className="full-width">
          Primary use case <span>(required, at least 10 characters)</span>
          <textarea
            name="use_case"
            required
            minLength={10}
            maxLength={1000}
            placeholder="What would you like to understand about your contracts?"
          />
        </label>
        <label className="full-width">
          Deployment preference <span>(required)</span>
          <select name="deployment" required defaultValue="">
            <option value="" disabled>
              Select a deployment preference
            </option>
            {[
              "Personal offline installation",
              "Company-managed infrastructure",
              "On-premises deployment",
              "Evaluation and research",
              "Other",
            ].map((v) => (
              <option key={v}>{v}</option>
            ))}
          </select>
        </label>
        <label className="full-width">
          Message <span>(optional)</span>
          <textarea
            name="message"
            maxLength={2000}
            placeholder="Anything else you’d like us to know? Please do not include confidential contract information."
          />
        </label>
      </div>
      <div className="honeypot" aria-hidden="true">
        <label>
          Website
          <input name="website" tabIndex={-1} autoComplete="off" />
        </label>
      </div>
      <label className="consent-label">
        <input name="consent" type="checkbox" required />
        <span>
          I consent to storing these details to respond to my request and send
          relevant early-access information, as described in the{" "}
          <Link href="/privacy">privacy policy</Link>.{" "}
          <span className="sr-only">Required.</span>
        </span>
      </label>
      <button className="button" disabled={busy}>
        {busy ? "Submitting…" : "Send request"}
      </button>
      <p className="caption">
        No contract uploads. No AI services. Duplicate emails retain the
        original request.
      </p>
    </form>
  );
}
