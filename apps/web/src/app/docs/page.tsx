import type { Metadata } from "next";
import Link from "next/link";
import { docs } from "@/lib/documentation";
export const metadata: Metadata = {
  title: "Documentation",
  alternates: { canonical: "/docs" },
};
export default function Docs() {
  return (
    <section className="wrap section">
      <p className="eyebrow">THE PRODUCT, EXPLAINED</p>
      <h1>
        Clear documentation.
        <br />
        <em>Honest boundaries.</em>
      </h1>
      <p className="docs-intro">
        Explore the architecture, evidence workflow and intended offline
        distribution. Current development commands are kept separate from
        release plans.
      </p>
      <div className="docs-index">
        {Object.entries(docs).map(([slug, entry]) => (
          <Link href={"/docs/" + slug} key={slug}>
            <h2>{entry.title}</h2>
            <span>{entry.summary}</span>
          </Link>
        ))}
      </div>
    </section>
  );
}
