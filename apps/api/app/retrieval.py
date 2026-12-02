"""Bounded per-document BM25-like retrieval; offsets survive splitting."""

import math
import re
from dataclasses import dataclass

from .schemas import CanonicalDocument


@dataclass
class Chunk:
    page: int
    start: int
    text: str


def chunks(
    doc: CanonicalDocument, size: int = 1400, overlap: int = 180, structure: bool = True
) -> list[Chunk]:
    if size <= overlap or overlap < 0:
        raise ValueError("Chunk size must exceed nonnegative overlap")
    result = []
    for p in doc.pages:
        start = 0
        while start < len(p.text):
            end = min(start + size, len(p.text))
            if structure and end < len(p.text):
                boundary = p.text.rfind("\n\n", start + size // 2, end)
                if boundary > start:
                    end = boundary
            result.append(Chunk(p.number, start, p.text[start:end]))
            if end == len(p.text):
                break
            start = max(start + 1, end - overlap)
    return result


def tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def retrieve(candidates: list[Chunk], query: str, k: int = 3) -> list[Chunk]:
    if not candidates:
        return []
    corpus = [tokens(c.text) for c in candidates]
    avg = sum(map(len, corpus)) / len(corpus) or 1
    terms = set(tokens(query))
    scores = []
    for i, words in enumerate(corpus):
        score = 0.0
        for term in terms:
            df = sum(term in row for row in corpus)
            tf = words.count(term)
            score += (
                math.log(1 + (len(corpus) - df + 0.5) / (df + 0.5))
                * tf
                * 2.2
                / (tf + 1.2 * (0.25 + 0.75 * len(words) / avg))
            )
        scores.append((score, -i, candidates[i]))
    return [c for score, _, c in sorted(scores, key=lambda x: (x[0], x[1]), reverse=True)[:k] if score > 0]
