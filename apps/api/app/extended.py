"""Business metadata is separate from the official CUAD registry/scorer."""

FIELDS = {
    "contract_title": "Exact title of the agreement.",
    "contract_type": "Explicit type of commercial agreement; do not infer a type absent from the title or text.",
    "contracting_parties": "Legal names and roles of each contracting party.",
    "party_addresses": "Addresses explicitly attached to the parties.",
    "agreement_date": "Date the agreement is stated to be entered into or executed.",
    "effective_date": "Date obligations commence, explicitly labeled or defined in the contract.",
    "expiration_date": "Explicit end date, if any. Do not calculate an unstated date.",
    "contract_duration": "Express duration, initial term or open-ended term.",
    "contract_value": "Express monetary contract value or service fee, including qualifications.",
    "currency": "Express currency attached to monetary amounts.",
    "payment_terms": "Agreed payment schedule, method and conditions.",
    "payment_deadlines": "Express due dates, intervals and conditions for payment.",
    "deliverables": "Express products or services the parties must deliver.",
    "responsibilities": "Express responsibilities and cooperation duties.",
    "renewal_terms": "Explicit automatic or elective renewal terms.",
    "notice_periods": "Required notice periods and applicable triggering circumstances.",
    "termination_conditions": "Express grounds and procedures for terminating the agreement.",
    "confidentiality": "Express confidentiality duties and exclusions.",
    "intellectual_property": "Express ownership, license, transfer and retained intellectual property rights.",
    "liability_limitations": "Express limits, caps and exclusions of liability.",
    "governing_law": "Express applicable law or jurisdiction.",
    "dispute_resolution": "Express venue, court, arbitration, mediation or dispute procedure.",
    "signatories": "Named signature-block parties only. A printed name does not prove a signature was executed; flag review where execution cannot be established from text.",
    "signature_dates": "Explicit written signature date only; never infer a signature date from effective date.",
    "important_deadlines": "Other express milestones, delivery deadlines and notice dates.",
    "missing_or_ambiguous": "Clauses that explicitly leave dates, amounts, duties or other terms open, blank or ambiguous; do not invent missing terms.",
}


def definitions():
    return [
        {"id": key, "name": key.replace("_", " ").title(), "description": value, "terms": key.split("_")}
        for key, value in FIELDS.items()
    ]
