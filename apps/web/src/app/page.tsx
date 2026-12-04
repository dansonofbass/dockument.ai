import Link from "next/link";
import { HeroArt } from "@/components/hero-art";
import { PerformanceComparison } from "@/components/performance";
export default function Home() {
  return (
    <>
      <section className="hero wrap">
        <div className="hero-copy">
          <p className="eyebrow">
            <span className="tiny-rule" /> PRIVATE BY DESIGN. LOCAL BY INTENT.
          </p>
          <h1>
            Contract intelligence.
            <br />
            <em>
              Without compromising
              <br className="desktop-break" /> privacy.
            </em>
          </h1>
          <p className="lede">
            Critical terms. Clear evidence.
            <br />
            Complete control of your documents.
          </p>
          <p className="hero-description">
            Extract obligations, clauses, dates and structured insights with a
            product designed to operate within your own infrastructure.
          </p>
          <div className="actions">
            <Link className="button" href="/demo">
              Explore interactive demo
            </Link>
            <Link className="button secondary" href="/early-access">
              Join early access
            </Link>
          </div>
          <p className="caption">
            Explore a fixed sample. Your confidential contracts stay with you.
          </p>
        </div>
        <HeroArt />
      </section>
      <div className="principles wrap">
        <span>Built around the document.</span>
        <p>Evidence-grounded extraction</p>
        <p>Human-verifiable results</p>
        <p>Private deployment architecture</p>
      </div>
      <section className="section wrap" id="product">
        <div className="section-heading">
          <div>
            <p className="eyebrow">FROM READING TO UNDERSTANDING</p>
            <h2>
              The answer matters.
              <br />
              <em>The evidence matters more.</em>
            </h2>
          </div>
          <p>
            Contract intelligence should make review clearer. Keep the original
            language connected to every structured finding, from the first page
            to the final export.
          </p>
        </div>
        <div className="capability-layout">
          <div className="evidence-illustration">
            <div className="panel-top mono">SOURCE / SERVICES AGREEMENT</div>
            <p>
              Upon full payment,{" "}
              <mark>
                ownership of the bespoke deliverables transfers to Northstar
                Labs Ltd.
              </mark>{" "}
              Meridian retains its pre-existing tools.
            </p>
            <div className="evidence-thread" />
            <div className="evidence-output">
              <span className="eyebrow">IP OWNERSHIP ASSIGNMENT</span>
              <strong>Bespoke deliverables → Northstar Labs Ltd</strong>
              <span className="caption">
                Page 2 · Section 5 · Evidence available
              </span>
            </div>
            <span className="illustration-note">
              Illustrative extraction from our synthetic sample
            </span>
          </div>
          <div className="capability-list">
            {[
              [
                "EXTRACT",
                "Find the terms that shape a deal.",
                "Contract clauses and structured metadata, with explicit handling for missing information.",
              ],
              [
                "VERIFY",
                "Go straight to the source.",
                "Native text and optional local OCR preserve page provenance. Evidence connects each result to its contract.",
              ],
              [
                "REVIEW",
                "Keep human judgment in the loop.",
                "Separate review decisions from immutable machine outputs. Export structured JSON and CSV for the next step.",
              ],
              [
                "CONTROL",
                "A local deployment direction.",
                "Private infrastructure and local inference are the intended distribution architecture. Offline model packaging is being prepared.",
              ],
            ].map(([label, title, body]) => (
              <article key={label}>
                <span className="mono">{label}</span>
                <div>
                  <h3>{title}</h3>
                  <p>{body}</p>
                </div>
              </article>
            ))}
          </div>
        </div>
      </section>
      <section className="demo-invitation">
        <div className="wrap invitation-inner">
          <div>
            <p className="eyebrow">SEE THE CONNECTION</p>
            <h2>
              One agreement.
              <br />A clearer picture.
            </h2>
            <p>
              Move between contract language and extracted intelligence. Inspect
              evidence. Try a review. Explore the structured output.
            </p>
            <Link className="button" href="/demo">
              Open the interactive demo
            </Link>
          </div>
          <div className="demo-teaser">
            <div className="teaser-top">
              <span className="mono">SAMPLE / 03 PAGES</span>
              <span className="tag">Precomputed</span>
            </div>
            {[
              ["Parties", "Northstar Labs · Meridian Digital"],
              ["Term", "1 February 2026 – 31 January 2027"],
              ["Liability", "Fees paid in the preceding 12 months"],
            ].map(([label, value]) => (
              <div className="teaser-row" key={label}>
                <span>{label}</span>
                <strong>{value}</strong>
              </div>
            ))}
            <div className="teaser-foot mono">
              SOURCE LANGUAGE INCLUDED WITH EVERY FINDING
            </div>
          </div>
        </div>
      </section>
      <section className="section wrap" id="architecture">
        <div className="section-heading">
          <div>
            <p className="eyebrow">
              YOUR CONTRACTS. YOUR INFRASTRUCTURE. YOUR CONTROL.
            </p>
            <h2>A clear privacy boundary.</h2>
          </div>
          <p>
            The public website is a product showcase. It does not receive or
            process confidential contracts. This workflow shows the intended
            locally deployed product.
          </p>
        </div>
        <div className="architecture-boundary">
          <div className="boundary-label">
            <span className="mono">YOUR INFRASTRUCTURE</span>
            <span className="tag">Intended offline architecture</span>
          </div>
          <div className="architecture-flow">
            {[
              ["Local document", "Your source PDF"],
              ["Document processing", "Validation & segmentation"],
              ["OCR / text extraction", "Local page provenance"],
              ["Local extraction engine", "Release dependency"],
              ["Evidence mapping", "Verifiable source spans"],
              ["Human review", "Append-only decisions"],
              ["Structured exports", "JSON & CSV"],
            ].map(([title, detail]) => (
              <div key={title}>
                <span className="flow-node" aria-hidden="true" />
                <h3>{title}</h3>
                <p>{detail}</p>
              </div>
            ))}
          </div>
          <p className="boundary-foot">
            Sensitive documents remain inside this boundary in the intended
            distribution. No external inference is performed by this website.
          </p>
        </div>
        <div className="architecture-note">
          <span className="mono">RELEASE STATUS</span>
          <p>
            Local parsing, evidence validation and review infrastructure are
            preserved. A verified offline inference release is not yet
            available. The repository’s current online adapters are excluded
            from this showcase.
          </p>
          <Link href="/docs/architecture" className="text-link">
            Explore the architecture
          </Link>
        </div>
      </section>
      <section id="performance" className="performance-section wrap section">
        <p className="eyebrow">PURPOSE-BUILT FOR CONTRACT UNDERSTANDING</p>
        <h2>
          Purpose-built for
          <br />
          <em>contract understanding.</em>
        </h2>
        <p className="lede">
          Evidence-led evaluation of clause-presence detection against the
          RoBERTa CUAD baseline.
        </p>
        <PerformanceComparison />
        <Link href="/docs/evaluation" className="text-link">
          Read the benchmark notes
        </Link>
      </section>
      <section className="final-cta wrap">
        <div>
          <p className="eyebrow">THE NEXT CHAPTER</p>
          <h2>
            Bring intelligence closer
            <br />
            to your contracts.
          </h2>
          <p>
            Offline distribution is currently being prepared. Join early access
            to receive installation and release information when available.
          </p>
        </div>
        <Link className="button" href="/early-access">
          Join early access
        </Link>
      </section>
    </>
  );
}
