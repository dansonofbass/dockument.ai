# ADR 0010: Schema-constrained evidence candidates

Status: accepted and verified within the disclosed local scope, 2026-12-03.

## Decision and evidence

Official CUAD definitions drive 41 category-specific requests over bounded retrieved context. Pydantic validates JSON, then source verification accepts only real quotes. Baseline explicitly supports 11 categories; Ollama is experimental for all 41. Date normalization accepts one unambiguous English/ISO date; source text and human corrections remain separate.

## Alternatives and trade-offs

One giant prompt risks lost fields and unbounded output. Two short excerpts improve bounded execution but miss full legal clauses. Invalid category JSON becomes validation_failed rather than erasing all document results. No model confidence percentages are used.

## Implementation and verification

`apps/api/app/extraction.py; apps/api/app/normalization.py; apps/api/app/schemas.py`. Follow docs/TESTING.md and the linked reports. Real OCR/model tests are opt-in and use local dependencies; ordinary CI cannot prove their runtime behavior.

## Operational consequences

No mandatory paid service. Models and documents remain local, ignored by Git. CPU/RAM limits and parser deadlines constrain concurrency. Revisit after a broader measured failure or a requirement for multi-user/distributed operation; preserve evidence and change configuration hashes when behavior changes.
