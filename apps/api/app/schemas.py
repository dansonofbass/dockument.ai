"""Versioned interchange types. Offsets are page-local Python Unicode indices; pages start at 1."""

from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints, model_validator


class Block(BaseModel):
    id: str
    text: str
    start: int
    end: int
    kind: str = "paragraph"
    bbox: list[float] | None = None
    bbox_origin: str | None = None


class Page(BaseModel):
    number: int = Field(ge=1)
    text: str
    blocks: list[Block] = Field(default_factory=list)
    ocr: bool = False
    width: float | None = None
    height: float | None = None
    tables: list[dict] = Field(default_factory=list)


class CanonicalDocument(BaseModel):
    schema_version: str = "1.0"
    id: str
    filename: str
    checksum: str
    mime_type: str = "application/pdf"
    pages: list[Page]
    parser: str
    route_reason: str
    warnings: list[str] = Field(default_factory=list)
    duration_seconds: float = 0


class Evidence(BaseModel):
    page: int = Field(ge=1)
    quote: str = Field(min_length=1)
    char_start: int = Field(ge=0)
    char_end: int = Field(ge=1)
    block_id: str | None = None
    bounding_box: list[float] | None = None
    bounding_box_origin: str | None = None
    match: Literal["exact", "whitespace_normalized"] = "exact"


class Value(BaseModel):
    raw_value: str
    normalized_value: str
    evidence: list[Evidence] = Field(min_length=1)


class Extraction(BaseModel):
    category: str
    status: Literal["found", "not_found", "ambiguous", "validation_failed", "unsupported", "requires_review"]
    values: list[Value] = Field(default_factory=list)
    source_verified: bool = False
    requires_review: bool = True
    method: str
    warning: str | None = None

    @model_validator(mode="after")
    def check_found(self):
        if self.status == "found" and not self.values:
            raise ValueError("Found requires evidence-backed values")
        return self


class ModelAnswer(BaseModel):
    """The local model supplies quotes, never trusted coordinates or confidence percentages."""

    quotes: list[Annotated[str, StringConstraints(max_length=280)]] = Field(max_length=2)


class ReviewInput(BaseModel):
    status: Literal["accepted", "rejected", "edited", "missing"]
    normalized_value: str | None = Field(default=None, max_length=10000)
    note: str = Field(default="", max_length=4000)
