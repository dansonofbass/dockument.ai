# ADR 0006: Sparse-page routing and Tesseract fallback

Status: accepted and verified within the disclosed local scope, 2026-12-03.

## Decision and evidence

A page below 40 non-whitespace characters routes the whole PDF to Docling. Local Tesseract CLI English OCR is selected when installed; RapidOCR ONNX is the fallback. Full-page OCR forcing stays off for mixed PDFs. Remote services and external plugins are disabled.

## Alternatives and trade-offs

RapidOCR repeatedly exceeded the 110-second budget on this CPU. Tesseract successfully processed the two-page scan (50.89 seconds explicit, 35.96 seconds auto) and mixed PDF (37.20 seconds auto, OCR page 2). Small-region orientation warnings occurred. This is host-specific evidence, not a universal engine ranking. The heuristic remains uncalibrated.

## Implementation and verification

`apps/api/app/parsing.py; scripts/acquire_layout_models.py; reports/parser-comparison.json`. Follow docs/TESTING.md and the linked reports. Real OCR/model tests are opt-in and use local dependencies; ordinary CI cannot prove their runtime behavior.

## Operational consequences

No mandatory paid service. Models and documents remain local, ignored by Git. CPU/RAM limits and parser deadlines constrain concurrency. Revisit after a broader measured failure or a requirement for multi-user/distributed operation; preserve evidence and change configuration hashes when behavior changes.
