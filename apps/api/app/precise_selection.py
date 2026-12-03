"""Exact anchored subspans grouped by answer; all offsets resolved from canonical text."""

from itertools import pairwise
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from .normalization import normalize_value
from .schemas import Evidence, Extraction, Value


class Segment(BaseModel):
    model_config = ConfigDict(extra="forbid")
    source_id: str = Field(max_length=100)
    quote: str = Field(min_length=1, max_length=2000)


class Answer(BaseModel):
    model_config = ConfigDict(extra="forbid")
    segments: list[Segment] = Field(min_length=1, max_length=8)


class PreciseSelection(BaseModel):
    model_config = ConfigDict(extra="forbid")
    category: str = Field(max_length=100)
    state: Literal["found", "not_found", "ambiguous", "requires_review"]
    answers: list[Answer] = Field(max_length=8)


class PreciseBatch(BaseModel):
    model_config = ConfigDict(extra="forbid")
    selections: list[PreciseSelection] = Field(max_length=41)


def schema(ids):
    result = PreciseBatch.model_json_schema()
    result["$defs"]["PreciseSelection"]["properties"]["category"]["enum"] = ids
    result["properties"]["selections"].update(minItems=len(ids), maxItems=len(ids))
    return result


def resolve(document, ids, supplied, output, method, definitions):
    batch = PreciseBatch.model_validate(output)
    if len(batch.selections) != len(ids) or {s.category for s in batch.selections} != set(ids):
        raise ValueError("Every requested category must appear exactly once")
    by_id = {b.id: (p, b) for p in document.pages for b in p.blocks}
    if len(by_id) != sum(len(p.blocks) for p in document.pages):
        raise ValueError("Canonical source IDs must be unique")
    names = {c["id"]: c["name"] for c in definitions}
    results = []
    for selection in batch.selections:
        values, invalid = [], False
        if (selection.state == "found" and not selection.answers) or (
            selection.state == "not_found" and selection.answers
        ):
            invalid = True
        for answer in selection.answers:
            evidence = []
            for segment in answer.segments:
                if segment.source_id not in supplied or segment.source_id not in by_id:
                    invalid = True
                    break
                page, block = by_id[segment.source_id]
                if page.text[block.start : block.end] != block.text:
                    raise ValueError("Canonical offsets do not match source")
                if block.text.count(segment.quote) != 1:
                    invalid = True
                    break
                start = block.start + block.text.index(segment.quote)
                end = start + len(segment.quote)
                if page.text[start:end] != segment.quote:
                    invalid = True
                    break
                evidence.append(
                    Evidence(
                        page=page.number,
                        quote=segment.quote,
                        char_start=start,
                        char_end=end,
                        block_id=block.id,
                    )
                )
            if evidence and not invalid:
                evidence.sort(key=lambda e: (e.page, e.char_start))
                text = evidence[0].quote
                for previous, current in pairwise(evidence):
                    page = next(p for p in document.pages if p.number == current.page)
                    gap = (
                        page.text[previous.char_end : current.char_start]
                        if previous.page == current.page
                        else None
                    )
                    if previous.page == current.page and current.char_start < previous.char_end:
                        invalid = True
                        break
                    # Preserve real whitespace between adjacent fragments of one answer.
                    text += (
                        gap if gap is not None and not gap.strip() and len(gap) < 128 else "\n"
                    ) + current.quote
                if not invalid:
                    values.append(
                        Value(
                            raw_value=text,
                            normalized_value=normalize_value(names[selection.category], text),
                            evidence=evidence,
                        )
                    )
        results.append(
            Extraction(
                category=selection.category,
                status="validation_failed" if invalid else selection.state,
                values=[] if invalid else values,
                source_verified=bool(values) and not invalid,
                requires_review=True,
                method=method,
                warning="Invalid, ambiguous, overlapping or undisclosed exact source anchors; no evidence accepted"
                if invalid
                else None,
            )
        )
    return results
