# ADR 0007: Real provenance in a versioned canonical document

Status: accepted and verified within the disclosed local scope, 2026-12-03.

## Decision and evidence

Canonical pages carry Unicode text, blocks with page-local offsets, optional width/height, real bbox plus coordinate origin, OCR state and table data. pypdf leaves geometry absent. Docling coordinates are kept in their actual origin and converted only for display.

## Alternatives and trade-offs

A text-only projection was insufficient for evidence review. Fabricated boxes are forbidden. A containing-block box is coarser than a quotation box; cross-block/page quotations may have only text offsets. Parser-generated table data is represented but cell accuracy is not benchmarked.

## Implementation and verification

`apps/api/app/schemas.py; apps/api/app/parsing.py; apps/web/src/components/pdf-viewer.tsx`. Follow docs/TESTING.md and the linked reports. Real OCR/model tests are opt-in and use local dependencies; ordinary CI cannot prove their runtime behavior.

## Operational consequences

No mandatory paid service. Models and documents remain local, ignored by Git. CPU/RAM limits and parser deadlines constrain concurrency. Revisit after a broader measured failure or a requirement for multi-user/distributed operation; preserve evidence and change configuration hashes when behavior changes.
