"""Conservative English date normalization; ambiguous text is preserved, never guessed."""

import re
import unicodedata
from datetime import date, datetime

DATE_CATEGORIES = {"Agreement Date", "Effective Date", "Expiration Date"}


def normalize_value(category: str, text: str) -> str:
    value = " ".join(unicodedata.normalize("NFKC", text).split())
    if category not in DATE_CATEGORIES:
        return value
    candidates: set[str] = set()
    for match in re.finditer(r"\b\d{4}-\d{2}-\d{2}\b", value):
        try:
            candidates.add(date.fromisoformat(match.group()).isoformat())
        except ValueError:
            pass
    months = r"(?:January|February|March|April|May|June|July|August|September|October|November|December)"
    patterns = [
        (rf"\b{months} \d{{1,2}},? \d{{4}}\b", "%B %d %Y"),
        (rf"\b\d{{1,2}} {months} \d{{4}}\b", "%d %B %Y"),
    ]
    for pattern, fmt in patterns:
        for match in re.finditer(pattern, value, re.IGNORECASE):
            try:
                candidates.add(datetime.strptime(match.group().replace(",", ""), fmt).date().isoformat())
            except ValueError:
                pass
    # Multiple dates, impossible dates and numeric locale ambiguity retain the source text.
    return next(iter(candidates)) if len(candidates) == 1 else value
