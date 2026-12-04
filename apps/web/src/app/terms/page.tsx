import type { Metadata } from "next";
import Link from "next/link";
export const metadata: Metadata = {
  title: "Terms of use",
  alternates: { canonical: "/terms" },
};
export default function Terms() {
  return (
    <article className="wrap section prose">
      <p className="eyebrow">TERMS / UPDATED 4 DECEMBER 2026</p>
      <h1>Explore with context.</h1>
      <h2>Demonstration scope</h2>
      <p>
        The public showcase illustrates a proposed product workflow using a
        synthetic contract and precomputed results. It provides no legal advice,
        live contract analysis, calibrated confidence or guarantee of extraction
        completeness.
      </p>
      <h2>Early access</h2>
      <p>
        Submitting interest does not guarantee access, support, a release date
        or an offline package. Do not submit confidential documents, credentials
        or third-party personal information through the contact form. Use the
        site lawfully and do not abuse its services.
      </p>
      <h2>Source and attribution</h2>
      <p>
        Repository software is governed by its included license. CUAD category
        definitions are attributed to The Atticus Project under CC BY 4.0. This
        site is developed by Danial Farahbakhshi. No customer endorsement or
        independent model certification is implied.
      </p>
      <h2>Availability</h2>
      <p>
        The showcase and planned distribution may change. Preliminary
        performance claims require the stated validation and should not be used
        as a substitute for evaluating the product on your own authorized use
        case.
      </p>
      <Link className="text-link" href="/privacy">
        Privacy policy
      </Link>
    </article>
  );
}
