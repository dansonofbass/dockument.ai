import Link from "next/link";
import { SamplePreview } from "@/components/sample";
export default function Home() {
  return (
    <>
      <section className="hero wrap">
        <div className="hero-copy">
          <p className="eyebrow">LOCAL-FIRST DOCUMENT INTELLIGENCE</p>
          <h1>
            From contracts to
            <br />
            <em>structured data.</em>
          </h1>
          <p className="lede">
            Find the clause. Check the source. Keep control of your documents.
          </p>
          <p className="intro">
            Extract contract terms into reviewable, machine-readable
            information. Every result stays connected to the words on the page.
          </p>
          <div className="actions">
            <Link className="button" href="/playground">
              Try a sample contract
            </Link>
            <Link className="button secondary" href="/docs/quickstart">
              Run locally
            </Link>
          </div>
          <p className="caption">
            No account for samples. Local processing for your own files.
          </p>
          <div className="hero-note">
            <span className="eyebrow">BUILT FOR REVIEW</span>
            <p>
              Evidence you can inspect.
              <br />
              Decisions you can trace.
            </p>
          </div>
        </div>
        <SamplePreview compact />
      </section>
      <section className="band" id="product">
        <div className="wrap section-title">
          <div>
            <p className="eyebrow">THE DOCUMENT IS STILL THE SOURCE</p>
            <h2>
              Useful data.
              <br />
              Without losing the context.
            </h2>
          </div>
          <p>
            A value on its own is hard to trust. Keep the original contract,
            page references, and supporting text beside each extraction.
          </p>
        </div>
        <div className="wrap feature-rows">
          <article>
            <span>01 / EXTRACT</span>
            <h3>Read for the terms that matter.</h3>
            <p>
              A category registry built from CUAD defines what to look for.
              Candidate retrieval narrows the text before extraction.
            </p>
          </article>
          <article>
            <span>02 / VERIFY</span>
            <h3>Follow every finding to its source.</h3>
            <p>
              Quotes are checked against the parsed document. Unsupported
              evidence is rejected, and missing fields stay explicit.
            </p>
          </article>
          <article>
            <span>03 / REVIEW</span>
            <h3>Make the final call.</h3>
            <p>
              Accept, reject, or correct a result. Review history is stored
              separately from the original machine output.
            </p>
          </article>
        </div>
      </section>
      <section className="wrap section split">
        <div>
          <p className="eyebrow">START ON YOUR MACHINE</p>
          <h2>
            Your contracts.
            <br />
            Your infrastructure.
          </h2>
          <p>
            FastAPI, a durable local worker, and a replaceable inference
            provider. No mandatory external API charges. No automatic cloud
            fallback.
          </p>
          <Link className="text-link" href="/docs/quickstart">
            Read the setup guide
          </Link>
        </div>
        <div className="code-panel">
          <div className="panel-top">POWERSHELL / LOCAL DEVELOPMENT</div>
          <pre>{`.venv/Scripts/python -m alembic -c apps/api/alembic.ini upgrade head\n.venv/Scripts/python -m uvicorn app.main:app --host 127.0.0.1\n\n# In another terminal\n.venv/Scripts/python -m app.workers`}</pre>
          <div className="panel-bottom">
            Install dependencies first. See the complete quickstart.
          </div>
        </div>
      </section>
      <section className="wrap section pipeline">
        <p className="eyebrow">A PIPELINE YOU CAN INSPECT</p>
        <h2>From a PDF to a defensible result.</h2>
        <div className="pipeline-track">
          {[
            "Validate PDF",
            "Parse & OCR",
            "Retrieve clauses",
            "Extract & verify",
            "Review & export",
          ].map((s, i) => (
            <div key={s}>
              <span>0{i + 1}</span>
              <strong>{s}</strong>
            </div>
          ))}
        </div>
        <p>
          Native text takes the lightweight path. Sparse pages route to local
          layout parsing and OCR when those dependencies are installed.
        </p>
      </section>
      <section className="band">
        <div className="wrap section split">
          <div>
            <p className="eyebrow">MEASURE BEFORE YOU CLAIM</p>
            <h2>
              Evaluation is part
              <br />
              of the product.
            </h2>
            <p>
              Training-derived validation, document-level splits, saved
              predictions, and category-level scores. The dashboard shows
              generated reports and discloses what was actually run.
            </p>
            <Link href="/evaluations" className="text-link">
              Inspect evaluation results
            </Link>
          </div>
          <div className="manifest">
            <p className="eyebrow">SCOPE / PHASE 1</p>
            <dl>
              <dt>Documents</dt>
              <dd>English commercial contracts</dd>
              <dt>Taxonomy</dt>
              <dd>41 official CUAD categories</dd>
              <dt>Execution</dt>
              <dd>Online providers + baseline</dd>
              <dt>Output</dt>
              <dd>Evidence, review history, JSON, CSV</dd>
              <dt>Next</dt>
              <dd>Forms & invoices · planned</dd>
            </dl>
          </div>
        </div>
      </section>
      <section className="wrap section final-cta">
        <p className="eyebrow">START WITH THE SOURCE</p>
        <h2>Take a closer look at a contract.</h2>
        <p>
          Explore a synthetic example with precomputed, evidence-backed baseline
          results.
        </p>
        <Link href="/playground" className="button">
          Open the sample playground
        </Link>
      </section>
    </>
  );
}
