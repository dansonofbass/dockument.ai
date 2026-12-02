import Link from "next/link";
export default function Docs() {
  return (
    <div className="wrap section prose">
      <p className="eyebrow">DOCUMENTATION</p>
      <h1 className="page-title">
        Understand the pipeline.
        <br />
        Then make it your own.
      </h1>
      <p>
        Start with the local setup. Follow a document through parsing,
        extraction, verification and human review.
      </p>
      <div className="docs-grid">
        {[
          [
            "quickstart",
            "Run the local stack",
            "Install dependencies, migrate the database and start the worker.",
          ],
          [
            "architecture",
            "Architecture",
            "A modular monolith with replaceable parsers and inference.",
          ],
          [
            "api",
            "API reference",
            "Upload, enqueue, inspect, review and export.",
          ],
          [
            "evaluation",
            "Evaluation methodology",
            "Document-level splits, saved predictions and honest scope.",
          ],
        ].map(([slug, title, desc]) => (
          <Link href={"/docs/" + slug} key={slug}>
            <h3>{title}</h3>
            <p>{desc}</p>
          </Link>
        ))}
      </div>
      <p>
        The repository also contains detailed English guides, Persian learning
        notes, ADRs and an implementation journal.
      </p>
    </div>
  );
}
