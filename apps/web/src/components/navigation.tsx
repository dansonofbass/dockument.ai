"use client";
import Link from "next/link";
import { useState } from "react";
import { BrandLogo } from "./brand-logo";
export function Navigation() {
  const [open, setOpen] = useState(false);
  return (
    <header className="site-header">
      <div className="nav-inner wrap">
        <Link
          href="/"
          className="brand brand-lockup"
          onClick={() => setOpen(false)}
        >
          <BrandLogo />
        </Link>
        <button
          className="menu-toggle"
          aria-expanded={open}
          aria-controls="main-nav"
          onClick={() => setOpen(!open)}
        >
          {open ? "Close menu" : "Menu"}
        </button>
        <nav
          id="main-nav"
          aria-label="Main navigation"
          className={open ? "is-open" : ""}
        >
          {[
            ["/#product", "Product"],
            ["/demo", "Interactive demo"],
            ["/#architecture", "Architecture"],
            ["/#performance", "Performance"],
            ["/docs", "Docs"],
          ].map(([href, label]) => (
            <Link key={href} href={href} onClick={() => setOpen(false)}>
              {label}
            </Link>
          ))}
          <Link
            className="button small"
            href="/early-access"
            onClick={() => setOpen(false)}
          >
            Early access
          </Link>
        </nav>
      </div>
    </header>
  );
}
