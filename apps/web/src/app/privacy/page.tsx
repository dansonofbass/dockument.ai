import type { Metadata } from "next";
import Link from "next/link";
export const metadata: Metadata = {
  title: "Privacy policy",
  alternates: { canonical: "/privacy" },
};
export default function Privacy() {
  return (
    <article className="wrap section prose">
      <p className="eyebrow">PRIVACY / UPDATED 4 DECEMBER 2026</p>
      <h1>Privacy, in plain language.</h1>
      <h2>Public demonstration</h2>
      <p>
        This website accepts no confidential contracts and performs no AI
        inference. The agreement and extracted results in the demo are
        fictional, predefined frontend data. Search, review and sample downloads
        run in your browser. Sample reviews are not sent to the server and
        disappear when you leave the page.
      </p>
      <h2>Early access and contact</h2>
      <p>
        When you consent and submit the form, we store your name, email,
        organization, role, use case, deployment preference, purpose and
        optional message, along with consent version and submission time. We use
        these details to respond to your request and share relevant early-access
        information. We do not use them for model training.
      </p>
      <p>
        Duplicate email submissions retain the first record. We return the same
        confirmation for new and existing emails to avoid revealing who
        registered. Please do not include sensitive contract content in
        messages.
      </p>
      <h2>Infrastructure and security</h2>
      <p>
        Production submissions require a privately configured PostgreSQL
        database, strong server secrets and an HTTPS origin. Records have no
        public listing or lookup endpoint. Hosting and database operators may
        process network metadata and infrastructure logs. These controls are not
        a claim of certification or absolute security.
      </p>
      <p>
        The showcase uses no advertising trackers or analytics scripts. It does
        not create an account or require a login cookie. Infrastructure
        providers may independently set operational cookies. Abuse controls
        store keyed hashes of the socket peer and email with expiring counters,
        not plaintext IP addresses.
      </p>
      <h2>Retention and requests</h2>
      <p>
        Contact details are retained while needed to handle your enquiry and
        early-access interest. You can request access, correction, deletion or
        withdrawal of consent through the developer contact channels linked on{" "}
        <a href="https://thevel0per.dev">thevel0per.dev</a>. Do not send
        sensitive details in public GitHub issues. Production operators must
        establish and apply a retention schedule before collecting contacts.
      </p>
      <h2>Offline product</h2>
      <p>
        Offline distribution is being prepared. Its final data-handling details
        will be documented with the release. The intended local architecture is
        separate from this website and is not a guarantee that every repository
        component currently runs offline.
      </p>
      <Link className="text-link" href="/docs/privacy">
        Read the data-handling documentation
      </Link>
    </article>
  );
}
