import re
import unicodedata
from typing import Literal

from pydantic import ValidationError

from .normalization import normalize_value
from .providers import InferenceProvider
from .registry import categories
from .retrieval import chunks, retrieve
from .schemas import CanonicalDocument, Evidence, Extraction, Value

BASELINE_TERMS = {
    "Governing Law": ["governed by", "governing law"],
    "Effective Date": ["effective as of", "effective date"],
    "Agreement Date": ["entered into as of", "dated as of"],
    "Expiration Date": ["expires on", "expiration date"],
    "Renewal Term": ["automatically renew", "renewal term"],
    "Notice Period to Terminate Renewal": ["notice of non-renewal", "notice of nonrenewal"],
    "Audit Rights": ["right to audit", "may audit"],
    "Non-Compete": ["shall not compete", "non-compete"],
    "Exclusivity": ["exclusive right", "exclusive provider"],
    "Termination For Convenience": ["terminate for convenience", "without cause"],
    "Uncapped Liability": ["unlimited liability", "liability shall not be limited"],
}


def normalize(text: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", text).split())


def verify(doc: CanonicalDocument, quote: str) -> list[Evidence]:
    """Locate evidence in this document only; support cross-page quotes with real per-page spans."""
    if not quote.strip():
        return []
    # Unicode normalization retains an index map, so normalized matches never fabricate offsets.
    joined, mapping = "", []
    for p in doc.pages:
        for i, char in enumerate(p.text):
            for expanded in unicodedata.normalize("NFKC", char):
                joined += expanded
                mapping.append((p.number, i))
        joined += "\n"
        mapping.append((p.number, len(p.text)))
    compact: list[str] = []
    positions: list[int] = []
    for i, char in enumerate(joined):
        if char.isspace():
            if compact and compact[-1] != " ":
                compact.append(" ")
                positions.append(i)
        else:
            compact.append(char)
            positions.append(i)
    needle = normalize(quote)
    at = "".join(compact).find(needle)
    if at < 0:
        return []
    source = mapping[positions[at] : positions[at + len(needle) - 1] + 1]
    evidence = []
    for p in doc.pages:
        indices = [idx for number, idx in source if number == p.number and idx < len(p.text)]
        if not indices:
            continue
        start, end = min(indices), max(indices) + 1
        original = p.text[start:end]
        block = next((b for b in p.blocks if b.start <= start and b.end >= end), None)
        evidence.append(
            Evidence(
                page=p.number,
                quote=original,
                char_start=start,
                char_end=end,
                block_id=block.id if block else None,
                bounding_box=block.bbox if block else None,
                bounding_box_origin=block.bbox_origin if block else None,
                match="exact" if original == quote else "whitespace_normalized",
            )
        )
    return evidence


def extract(
    doc: CanonicalDocument,
    provider: InferenceProvider | None = None,
    progress=None,
    cancelled=None,
    category_ids: set[str] | None = None,
    structure: bool = True,
) -> list[Extraction]:
    candidates = chunks(doc, structure=structure)
    results = []
    registry = categories()
    for i, category in enumerate(registry):
        if category_ids is not None and category["id"] not in category_ids:
            continue
        if cancelled and cancelled():
            raise InterruptedError("Job cancelled")
        if progress:
            progress(f"extracting:{category['name']}", i, len(registry))
        method = "online-quote-compatibility" if provider else "deterministic-v1"
        selected = retrieve(candidates, category["name"] + " " + " ".join(category["terms"]))
        quotes = []
        if provider and selected:
            try:
                quotes = provider.extract(category, "\n\n".join(c.text for c in selected)).quotes
            except ValidationError:
                results.append(
                    Extraction(
                        category=category["id"],
                        status="validation_failed",
                        method=method,
                        warning="Model output failed JSON schema validation; no value accepted",
                    )
                )
                continue
        elif provider is None and category["name"] in BASELINE_TERMS:
            for p in doc.pages:
                for m in re.finditer(r"[^\n.!?]+(?:[.!?]|$)", p.text):
                    sentence = m.group().strip()
                    if any(term in sentence.lower() for term in BASELINE_TERMS[category["name"]]):
                        quotes.append(sentence)
        supported = provider is not None or category["name"] in BASELINE_TERMS
        values = []
        rejected = 0
        for quote in dict.fromkeys(quotes):
            evidence = verify(doc, quote)
            if evidence:
                values.append(
                    Value(
                        raw_value=quote,
                        normalized_value=normalize_value(category["name"], quote),
                        evidence=evidence,
                    )
                )
            else:
                rejected += 1
        status: Literal["found", "not_found", "validation_failed", "unsupported"] = (
            "found"
            if values
            else ("validation_failed" if rejected else ("not_found" if supported else "unsupported"))
        )
        results.append(
            Extraction(
                category=category["id"],
                status=status,
                values=values,
                source_verified=bool(values),
                method=method,
                warning=f"Rejected {rejected} unsupported quotes" if rejected else None,
            )
        )
    return results
