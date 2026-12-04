/** Authored synthetic agreement. Coordinates describe this HTML facsimile only,
 * never geometry measured from an uploaded PDF. No private data is included. */
export type Clause = Readonly<{
  id: string;
  page: number;
  heading: string;
  text: string;
  region: Readonly<{
    top: number;
    left: number;
    width: number;
    height: number;
  }>;
}>;
const region = (top: number, height = 13) => ({
  top,
  left: 9,
  width: 82,
  height,
});
export const sampleContract = {
  id: "synthetic-northstar-meridian-v1",
  title: "Software Development Services Agreement",
  pageCount: 3,
  synthetic: true,
  coordinateSystem:
    "authored desktop HTML percentages; narrow screens reflow; not parsed PDF geometry",
} as const;
export const clauses: readonly Clause[] = [
  {
    id: "agreement",
    page: 1,
    heading: "Agreement",
    text: "Software Development Services Agreement. This Agreement is made on 14 January 2026 between Northstar Labs Ltd (Client) and Meridian Digital Ltd (Supplier). Both parties are fictional entities used solely for this demonstration.",
    region: region(20, 18),
  },
  {
    id: "scope",
    page: 1,
    heading: "1. Services and fees",
    text: "Meridian will design, build and document a customer support portal for Northstar. The fixed fee is GBP 60,000, payable in three instalments of GBP 20,000 on 1 February 2026, 1 June 2026 and 1 October 2026. Invoices are payable within 30 days of receipt.",
    region: region(40, 19),
  },
  {
    id: "term",
    page: 1,
    heading: "2. Term",
    text: "The term begins on 1 February 2026 and expires on 31 January 2027, unless terminated earlier under Section 4. The Supplier will deliver the portal by 30 November 2026 and provide support until expiry.",
    region: region(62, 16),
  },
  {
    id: "renewal",
    page: 1,
    heading: "3. Renewal",
    text: "This Agreement does not renew automatically. Any renewal requires a written agreement signed by both parties before the expiration date. No notice period to terminate renewal is specified.",
    region: region(81, 14),
  },
  {
    id: "termination",
    page: 2,
    heading: "4. Termination",
    text: "Either party may terminate for material breach if the breach remains uncured for 30 days after written notice. Northstar may terminate for convenience on 60 days' written notice, paying for accepted services performed up to termination. Meridian will return Client materials within 10 days.",
    region: region(20, 21),
  },
  {
    id: "ip",
    page: 2,
    heading: "5. Intellectual property",
    text: "Upon full payment, ownership of the bespoke deliverables transfers to Northstar Labs Ltd. Meridian retains its pre-existing tools and grants Northstar a perpetual, non-exclusive licence to use those tools as incorporated in the deliverables.",
    region: region(45, 19),
  },
  {
    id: "confidentiality",
    page: 2,
    heading: "6. Confidentiality",
    text: "Each party must protect the other party's confidential information, use it only to perform this Agreement, and disclose it only to personnel who need access and are bound by equivalent duties. These duties continue for three years after termination or expiry. Publicly available information is excluded.",
    region: region(69, 23),
  },
  {
    id: "law",
    page: 3,
    heading: "7. Governing law",
    text: "This Agreement is governed by the laws of England and Wales. The courts of England and Wales have exclusive jurisdiction over disputes arising from this Agreement.",
    region: region(20, 15),
  },
  {
    id: "assignment",
    page: 3,
    heading: "8. Assignment",
    text: "Neither party may assign this Agreement without the other party's prior written consent, except to a successor acquiring substantially all of its business and assuming all obligations under this Agreement.",
    region: region(39, 17),
  },
  {
    id: "liability",
    page: 3,
    heading: "9. Limitation of liability",
    text: "Each party's aggregate liability is limited to the fees paid under this Agreement in the preceding 12 months. This cap does not apply to fraud, wilful misconduct, or liability that cannot lawfully be limited. Neither party is liable for indirect loss of profit.",
    region: region(60, 19),
  },
  {
    id: "entire",
    page: 3,
    heading: "10. Entire agreement",
    text: "This Agreement constitutes the entire agreement between the parties. Changes must be in writing and signed by both parties. Signed for Northstar Labs Ltd: Alice Hart, Director. Signed for Meridian Digital Ltd: Ben Ellis, Director. Date: 14 January 2026.",
    region: region(82, 14),
  },
];
export type FindingStatus = "Identified" | "Requires review" | "Not found";
export type Finding = Readonly<{
  id: string;
  label: string;
  category: string | null;
  value: string;
  clauseId: string | null;
  quote: string | null;
  status: FindingStatus;
  note: string;
}>;
export const findings: readonly Finding[] = [
  {
    id: "title",
    label: "Contract title",
    category: "Document Name",
    value: "Software Development Services Agreement",
    clauseId: "agreement",
    quote: "Software Development Services Agreement",
    status: "Identified",
    note: "Document heading.",
  },
  {
    id: "parties",
    label: "Contract parties",
    category: "Parties",
    value: "Northstar Labs Ltd (Client) and Meridian Digital Ltd (Supplier)",
    clauseId: "agreement",
    quote: "Northstar Labs Ltd (Client) and Meridian Digital Ltd (Supplier)",
    status: "Identified",
    note: "Both parties are synthetic.",
  },
  {
    id: "agreement-date",
    label: "Agreement date",
    category: "Agreement Date",
    value: "14 January 2026",
    clauseId: "agreement",
    quote: "14 January 2026",
    status: "Identified",
    note: "Date of execution.",
  },
  {
    id: "effective",
    label: "Effective date",
    category: "Effective Date",
    value: "1 February 2026",
    clauseId: "term",
    quote: "The term begins on 1 February 2026",
    status: "Identified",
    note: "Term commencement.",
  },
  {
    id: "expiration",
    label: "Expiration date",
    category: "Expiration Date",
    value: "31 January 2027",
    clauseId: "term",
    quote: "expires on 31 January 2027",
    status: "Identified",
    note: "Subject to earlier termination.",
  },
  {
    id: "law",
    label: "Governing law",
    category: "Governing Law",
    value: "England and Wales",
    clauseId: "law",
    quote: "This Agreement is governed by the laws of England and Wales.",
    status: "Identified",
    note: "Jurisdiction is also England and Wales.",
  },
  {
    id: "termination",
    label: "Termination conditions",
    category: "Termination for Convenience",
    value: "Northstar may terminate for convenience on 60 days' written notice",
    clauseId: "termination",
    quote: "Northstar may terminate for convenience on 60 days' written notice",
    status: "Requires review",
    note: "Also inspect the 30-day material-breach cure period and payment obligations in Section 4.",
  },
  {
    id: "renewal",
    label: "Renewal conditions",
    category: "Renewal Term",
    value:
      "Any renewal requires a written agreement signed by both parties before the expiration date.",
    clauseId: "renewal",
    quote:
      "Any renewal requires a written agreement signed by both parties before the expiration date.",
    status: "Identified",
    note: "No automatic renewal.",
  },
  {
    id: "assignment",
    label: "Assignment restrictions",
    category: "Anti-Assignment",
    value:
      "Neither party may assign this Agreement without the other party's prior written consent",
    clauseId: "assignment",
    quote:
      "Neither party may assign this Agreement without the other party's prior written consent",
    status: "Requires review",
    note: "A business-successor exception follows. Review the entire clause.",
  },
  {
    id: "ip",
    label: "Intellectual property ownership",
    category: "IP Ownership Assignment",
    value:
      "ownership of the bespoke deliverables transfers to Northstar Labs Ltd",
    clauseId: "ip",
    quote:
      "Upon full payment, ownership of the bespoke deliverables transfers to Northstar Labs Ltd.",
    status: "Identified",
    note: "Pre-existing tools remain with Meridian; the embedded-tools licence is separate.",
  },
  {
    id: "liability",
    label: "Liability limitations",
    category: "Cap on Liability",
    value: "the fees paid under this Agreement in the preceding 12 months",
    clauseId: "liability",
    quote:
      "Each party's aggregate liability is limited to the fees paid under this Agreement in the preceding 12 months.",
    status: "Requires review",
    note: "Fraud, wilful misconduct and legally unlimited liability are exceptions.",
  },
  {
    id: "confidentiality",
    label: "Confidentiality obligations",
    category: null,
    value: "These duties continue for three years after termination or expiry.",
    clauseId: "confidentiality",
    quote: "These duties continue for three years after termination or expiry.",
    status: "Identified",
    note: "Product metadata field, not an official CUAD category. Section 6 defines use and disclosure restrictions.",
  },
  {
    id: "insurance",
    label: "Insurance requirements",
    category: "Insurance",
    value: "Not specified in this sample agreement",
    clauseId: null,
    quote: null,
    status: "Not found",
    note: "No insurance clause was authored. Missing evidence is explicit.",
  },
  {
    id: "commercial",
    label: "Commercial obligations",
    category: null,
    value: "The fixed fee is GBP 60,000",
    clauseId: "scope",
    quote:
      "The fixed fee is GBP 60,000, payable in three instalments of GBP 20,000",
    status: "Identified",
    note: "Product metadata field. Three instalments; invoices due within 30 days.",
  },
];
