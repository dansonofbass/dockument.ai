import type { Metadata } from "next";
import Link from "next/link";
import { notFound, redirect } from "next/navigation";
import { docs } from "@/lib/documentation";
import { PerformanceComparison } from "@/components/performance";
export function generateStaticParams() {
  return Object.keys(docs).map((slug) => ({ slug }));
}
export async function generateMetadata({
  params,
}: {
  params: Promise<{ slug: string }>;
}): Promise<Metadata> {
  const { slug } = await params;
  return {
    title: docs[slug]?.title ?? "Documentation",
    description: docs[slug]?.summary,
    alternates: { canonical: "/docs/" + slug },
  };
}
export default async function DocPage({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  if (slug === "quickstart") redirect("/docs/running");
  const entry = docs[slug];
  if (!entry) notFound();
  return (
    <div className="wrap doc-layout">
      <aside className="doc-nav" aria-label="Documentation navigation">
        {Object.entries(docs).map(([key, d]) => (
          <Link
            key={key}
            href={"/docs/" + key}
            aria-current={key === slug ? "page" : undefined}
          >
            {d.title}
          </Link>
        ))}
      </aside>
      <article className="prose">
        <p className="eyebrow">DOCUMENTATION / PRODUCT & ENGINEERING</p>
        <h1>{entry.title}</h1>
        <p className="lede">{entry.summary}</p>
        {slug === "evaluation" ? <PerformanceComparison /> : null}
        {entry.sections.map((section) => (
          <section key={section.heading}>
            <h2>{section.heading}</h2>
            {section.paragraphs?.map((p) => (
              <p key={p}>{p}</p>
            ))}
            {section.steps ? (
              <ol>
                {section.steps.map((step) => (
                  <li key={step}>{step}</li>
                ))}
              </ol>
            ) : null}
            {section.code ? <pre tabIndex={0}>{section.code}</pre> : null}
          </section>
        ))}
        <Link className="text-link" href="/early-access">
          Ask about early access
        </Link>
      </article>
    </div>
  );
}
