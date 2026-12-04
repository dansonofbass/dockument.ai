import type { Metadata } from "next";
import { EarlyAccessForm } from "@/components/early-access-form";
export const metadata: Metadata = {
  title: "Early access & contact",
  alternates: { canonical: "/early-access" },
};
export default function EarlyAccess() {
  return (
    <div className="wrap onboarding-layout">
      <div className="onboarding-copy">
        <p className="eyebrow">EARLY ACCESS & CONTACT</p>
        <h1>
          Private intelligence.
          <br />
          <em>Let’s build what’s next.</em>
        </h1>
        <p className="lede">
          Tell us where contract intelligence could make a difference.
        </p>
        <p>
          Join early access, ask a product question, or express interest in
          evaluating an offline deployment.
        </p>
        <div className="release-notice">
          Offline distribution is currently being prepared. Join early access to
          receive installation and release information when available.
        </div>
        <p className="caption">
          This form is for contact details and product enquiries. Please keep
          confidential contract content out of your message.
        </p>
      </div>
      <div className="onboarding-form-panel">
        <EarlyAccessForm />
      </div>
    </div>
  );
}
