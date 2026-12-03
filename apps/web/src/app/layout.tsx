import type { Metadata } from "next";
import Link from "next/link";
import "./globals.css";
export const metadata: Metadata = {
  title: "dockument.ai — Read the contract. Keep the evidence.",
  description:
    "Contract intelligence with online providers and verifiable source evidence.",
  icons: { icon: "/brand/favicon.svg" },
};
export default function Layout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>
        <a className="skip" href="#main">
          Skip to content
        </a>
        <header>
          <Link href="/" className="brand">
            <img src="/brand/logo-mark.svg" alt="" width="32" height="32" />
            dockument<span>.ai</span>
          </Link>
          <nav aria-label="Main">
            <Link href="/#product">Product</Link>
            <Link href="/playground">Playground</Link>
            <Link href="/docs">Documentation</Link>
            <Link href="/evaluations">Evaluation</Link>
            <Link href="/roadmap">Roadmap</Link>
            <a href="https://github.com/dansonofbass/dockument.ai">GitHub</a>
          </nav>
          <Link className="button small" href="/documents">
            Open workspace
          </Link>
        </header>
        <main id="main">{children}</main>
        <footer>
          <div>
            <Link className="brand" href="/">
              dockument<span>.ai</span>
            </Link>
            <p>Read the contract. Keep the evidence.</p>
            <small>
              Evidence-backed review. Human judgment stays in the loop.
            </small>
          </div>
          <div>
            <Link href="/docs">Documentation</Link>
            <Link href="/docs/architecture">Architecture</Link>
            <Link href="/privacy">Privacy</Link>
            <Link href="/about">About & licenses</Link>
            <Link href="/admin/login">Admin</Link>
          </div>
          <div>
            <Link href="/playground">Sample playground</Link>
            <Link href="/evaluations">Evaluation</Link>
            <Link href="/roadmap">Roadmap</Link>
            <a href="https://github.com/dansonofbass/dockument.ai">
              GitHub repository
            </a>
          </div>
          <p className="footnote">
            CUAD category definitions © The Atticus Project, CC BY 4.0.
            Synthetic sample documents. Not legal advice.
          </p>
        </footer>
      </body>
    </html>
  );
}
