import type { Metadata } from "next";
import Link from "next/link";
import { Navigation } from "@/components/navigation";
import "./globals.css";
export const metadata: Metadata = {
  metadataBase: new URL("https://dockument.ai"),
  title: {
    default: "dockument.ai — Private Offline Contract Intelligence",
    template: "%s | dockument.ai",
  },
  description:
    "Explore privacy-first contract intelligence, evidence-grounded extraction, structured legal insights, and local deployment with dockument.ai.",
  icons: { icon: "/brand/favicon.svg" },
  alternates: { canonical: "/" },
  openGraph: {
    type: "website",
    siteName: "dockument.ai",
    title: "dockument.ai — Private Offline Contract Intelligence",
    description:
      "Your contracts. Your infrastructure. Your control. Explore a synthetic, evidence-grounded product demonstration.",
    url: "https://dockument.ai",
  },
  twitter: {
    card: "summary_large_image",
    title: "dockument.ai — Private Offline Contract Intelligence",
    description:
      "Evidence-grounded contract intelligence, designed for local deployment.",
  },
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
        <Navigation />
        <main id="main">{children}</main>
        <footer className="wrap site-footer">
          <div className="footer-lead">
            <Link className="brand" href="/">
              <img src="/brand/logo-mark.svg" width="30" height="30" alt="" />
              dockument<span>.ai</span>
            </Link>
            <p>
              Your contracts. Your infrastructure.
              <br />
              Your control.
            </p>
            <small>
              Built by <a href="https://thevel0per.dev">Danial Farahbakhshi</a>.
            </small>
          </div>
          <div>
            <span className="eyebrow">EXPLORE</span>
            <Link href="/#product">Product</Link>
            <Link href="/demo">Interactive demo</Link>
            <Link href="/#architecture">Architecture</Link>
            <Link href="/#performance">Performance</Link>
          </div>
          <div>
            <span className="eyebrow">RESOURCES</span>
            <Link href="/docs">Documentation</Link>
            <Link href="/early-access">Early access & contact</Link>
            <a href="https://github.com/dansonofbass/dockument.ai">
              GitHub repository
            </a>
            <a href="https://thevel0per.dev">Developer portfolio</a>
          </div>
          <div>
            <span className="eyebrow">DETAILS</span>
            <Link href="/privacy">Privacy policy</Link>
            <Link href="/terms">Terms of use</Link>
            <Link href="/docs/releases">Release information</Link>
          </div>
          <p className="footer-bottom">
            © 2026 dockument.ai · Synthetic, precomputed demonstration. Not
            legal advice.
            <span>CUAD definitions © The Atticus Project · CC BY 4.0</span>
          </p>
        </footer>
      </body>
    </html>
  );
}
