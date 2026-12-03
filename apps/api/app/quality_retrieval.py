"""Deterministic category retrieval; no labels, embeddings or network access."""

import hashlib
import math
import re
from collections import Counter, OrderedDict

from .retrieval import Chunk, chunks, tokens

_INDEXES: OrderedDict = OrderedDict()


def ranked_bm25(document, query_text, size=1100):
    # Public callers supply canonical objects; do not trust their claimed checksum.
    digest = hashlib.sha256("\0".join(f"{p.number}\0{p.text}" for p in document.pages).encode()).hexdigest()
    key = (digest, size)
    if key not in _INDEXES:
        candidates = chunks(document, size=size, overlap=180, structure=True)
        counts = [Counter(tokens(c.text)) for c in candidates]
        lengths = [sum(c.values()) for c in counts]
        frequencies = Counter(t for row in counts for t in row)
        _INDEXES[key] = (candidates, counts, lengths, frequencies, sum(lengths) / (len(lengths) or 1) or 1)
        if len(_INDEXES) > 32:
            _INDEXES.popitem(last=False)
    candidates, counts, lengths, frequencies, avg = _INDEXES[key]
    terms = set(tokens(query_text))
    inverse = {
        t: math.log(1 + (len(candidates) - frequencies[t] + 0.5) / (frequencies[t] + 0.5)) for t in terms
    }
    scores = []
    for i, row in enumerate(counts):
        score = sum(
            inverse[t] * row[t] * 2.2 / (row[t] + 1.2 * (0.25 + 0.75 * lengths[i] / avg))
            for t in terms
            if row[t]
        )
        if score > 0:
            scores.append((score, -i, candidates[i]))
    return [c for _, _, c in sorted(scores, key=lambda row: (row[0], row[1]), reverse=True)]


QUERY_HINTS = {
    "document_name": "agreement contract title",
    "parties": "between by corporation company incorporated limited partnership licensor licensee supplier customer",
    "agreement_date": "agreement made entered dated executed as of day",
    "effective_date": "effective date commencement commence becomes effective",
    "expiration_date": "expires expiration expiry ends until term years months",
    "renewal_term": "automatically renew renewal successive additional term extension",
    "notice_period_to_terminate_renewal": "written notice days prior nonrenewal terminate renewal",
    "governing_law": "governed construed laws state commonwealth jurisdiction conflicts",
    "termination_for_convenience": "terminate termination without cause convenience any reason notice",
    "cap_on_liability": "aggregate liability shall not exceed limit capped damages fees",
    "uncapped_liability": "unlimited liability limitation shall not apply exceptions carve outs",
    "ip_ownership_assignment": "intellectual property ownership inventions work product hereby assigns rights title interest",
    "anti_assignment": "assign assignment transfer consent operation law successors",
    "change_of_control": "change control merger acquisition sale substantially assets",
    "license_grant": "grants license right use reproduce distribute sublicense",
    "revenue_profit_sharing": "revenue profits royalties percentage share payment net sales",
    "minimum_commitment": "minimum purchase commitment annual spend requirements",
    "audit_rights": "audit inspect books records accounting access",
    "confidentiality_obligations": "confidential information disclosure nondisclosure secrecy",
    "payment_terms": "pay payment invoice fee due installments price",
    "payment_deadlines": "payment due days receipt invoice deadline",
}

CATEGORY_GUIDANCE = {
    "document_name": "Select only the actual title, preserving its complete name across lines.",
    "parties": "Select each contracting entity's full legal name separately, excluding addresses and generic role labels. Affiliates mentioned later are not automatically parties.",
    "agreement_date": "Select the stated date of this agreement; do not substitute commencement, renewal, amendment or signature dates.",
    "effective_date": "Select the expressly stated effective date or operative effective-date condition, not an unrelated date.",
    "expiration_date": "Select the expressly stated expiration date or term-end provision; do not calculate an unstated date.",
    "governing_law": "Select the named jurisdiction whose substantive law governs; venue alone is not governing law.",
    "renewal_term": "Select the renewal duration and conditions, including automatic renewal and exceptions; initial duration alone is not renewal.",
    "notice_period_to_terminate_renewal": "Select the notice period for preventing renewal, not every termination notice.",
    "termination_for_convenience": "Require an actual right to terminate without cause or for convenience; breach-only termination does not qualify. Preserve who may terminate and applicable notice.",
    "cap_on_liability": "Require a liability cap, preserving its amount/formula, covered parties and material exceptions. Exclusion of damage types alone is not an aggregate cap.",
    "uncapped_liability": "Require an express unlimited liability or exception to a cap. Do not infer unlimited liability from silence.",
    "ip_ownership_assignment": "Require actual ownership or assignment of IP rights, not a mere use license. Preserve ownership direction and qualifications.",
    "anti_assignment": "Select the actual restriction on assignment, including consent and applicable exceptions, not a bare successors clause.",
    "revenue_profit_sharing": "Require revenue/profit sharing or royalty obligations; ordinary fixed fees or invoice payments alone do not qualify.",
    "signatories": "Printed signatory names do not prove execution, authority or authenticity. Do not infer handwritten signatures from text.",
}


def query(category, expanded=True):
    base = category["name"] + " " + " ".join(category.get("terms", []))
    if expanded:
        base += " " + category["description"] + " " + QUERY_HINTS.get(category["id"], "")
    return base


def rank(document, category, method="hybrid", k=10):
    candidates = chunks(document, size=1100, overlap=180, structure=True)
    if method == "current":
        return ranked_bm25(document, query(category, False), size=1400)[:k]
    if method == "full_context":
        return [Chunk(p.number, 0, p.text) for p in document.pages]
    ranked = ranked_bm25(document, query(category, method not in {"bm25", "heading"}))
    if method in {"heading", "hybrid"}:
        terms = set(tokens(query(category)))

        def heading_bonus(chunk):
            headings = [line for line in chunk.text.splitlines() if 0 < len(line.strip()) < 100]
            return max((len(terms & set(tokens(h))) for h in headings), default=0)

        order = {id(c): i for i, c in enumerate(ranked)}
        ranked.sort(key=lambda c: -(1 / (1 + order[id(c)]) + 0.12 * heading_bonus(c)))
        if category["id"] in {"parties", "document_name", "agreement_date"}:
            # Contract headers are useful candidates, never forced extraction results.
            ranked = candidates[:1] + [
                c for c in ranked if (c.page, c.start) != (candidates[0].page, candidates[0].start)
            ]
    selected = ranked[:k]
    if method in {"neighbors", "hybrid"}:
        selected = [
            Chunk(
                c.page,
                max(0, c.start - 300),
                next(p.text for p in document.pages if p.number == c.page)[
                    max(0, c.start - 300) : c.start + len(c.text) + 300
                ],
            )
            for c in selected
        ]
    return selected


def select_blocks(document, registry, budget, method="hybrid"):
    """Round-robin per-category ranks, then source order; avoids early-page budget starvation."""
    blocks = [(p.number, b) for p in document.pages for b in p.blocks]
    selected, used = set(), 0
    ranked = [rank(document, c, method, 5) for c in registry]
    for depth in range(5):
        for candidates in ranked:
            if depth >= len(candidates):
                continue
            c = candidates[depth]
            hits = [
                (p, b)
                for p, b in blocks
                if p == c.page and b.start < c.start + len(c.text) and b.end > c.start
            ]
            for p, block in hits:
                if block.id not in selected and used + len(block.text) <= budget:
                    selected.add(block.id)
                    used += len(block.text)
    return [(p, b) for p, b in blocks if b.id in selected]


def sentence_spans(text):
    """Real sentence/semicolon ranges, including qualifiers; never generated text."""
    return [(m.start(), m.end()) for m in re.finditer(r"[^.;]+(?:[.;]|$)", text) if m.group().strip()]
