import type { Metadata } from "next";
import { ContractDemo } from "@/components/contract-demo";
export const metadata: Metadata = {
  title: "Interactive product demonstration",
  alternates: { canonical: "/demo" },
};
export default function Demo() {
  return (
    <div className="demo-page">
      <div className="wrap demo-intro">
        <div>
          <p className="eyebrow">INTERACTIVE PRODUCT DEMONSTRATION</p>
          <h1>
            Every finding.
            <br />
            <em>Connected to its source.</em>
          </h1>
        </div>
        <p>
          Explore a synthetic services agreement. Follow the sample workflow,
          inspect the evidence, and make a review decision. All results are
          predefined. No uploads. No live AI.
        </p>
      </div>
      <div className="demo-container">
        <ContractDemo />
      </div>
    </div>
  );
}
