export default function Roadmap() {
  return (
    <div className="wrap section">
      <p className="eyebrow">PRODUCT ROADMAP</p>
      <h1 className="page-title">
        A document platform.
        <br />
        One deliberate step at a time.
      </h1>
      <p className="lede">
        Contracts come first. Later document types share the same
        source-preserving foundation.
      </p>
      {[
        [
          "Contract intelligence",
          "Verified native/scanned processing, local extraction, PostgreSQL workers and review. Phase 1 remains in development while model quality and broader evaluation are incomplete.",
          "In progress",
        ],
        [
          "Form intelligence",
          "Shared canonical pages and blocks, with future key-value relations and spatial evidence. FUNSD research requires a separate license review.",
          "Planned",
        ],
        [
          "Invoice intelligence",
          "Line items, parties, taxes and financial consistency checks need their own versioned extraction schema.",
          "Planned",
        ],
        [
          "Document automation",
          "Batch jobs, webhooks, custom schemas and integrations after the core pipeline is reliable.",
          "Future",
        ],
        [
          "Enterprise platform",
          "Tenant isolation, roles, private inference and retention policies before shared production use.",
          "Future",
        ],
      ].map(([title, description, state]) => (
        <article className="roadmap-row" key={title}>
          <h3>{title}</h3>
          <p>{description}</p>
          <span className="tag">{state}</span>
        </article>
      ))}
    </div>
  );
}
