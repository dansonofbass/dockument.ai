export default function Privacy() {
  return (
    <article className="wrap section prose">
      <p className="eyebrow">PRIVACY & EXECUTION</p>
      <h1 className="page-title">Know where the document goes.</h1>
      <h2>Sample playground</h2>
      <p>
        The playground loads a public synthetic PDF and precomputed baseline
        results. It does not upload your documents or run an LLM.
      </p>
      <h2>Local workspace</h2>
      <p>
        The workspace sends uploads to the API URL configured for your
        installation, defaulting to 127.0.0.1. PDFs are stored in a generated
        local filesystem path. Parsed text, predictions and append-only review
        records are stored in your database.
      </p>
      <h2>Local inference</h2>
      <p>
        Ollama receives retrieved document passages on the local machine. No
        automatic remote inference fallback is configured. Downloads of
        dependencies, datasets and model weights require network access during
        setup.
      </p>
      <h2>Deployment boundary</h2>
      <p>
        This is a single-user local application. Bind services to localhost.
        Shared network deployments need authenticated users, authorization,
        hardened PDF isolation, backup policy and TLS. Deleting a document
        removes its application records and original PDF; external backups
        remain your responsibility.
      </p>
    </article>
  );
}
