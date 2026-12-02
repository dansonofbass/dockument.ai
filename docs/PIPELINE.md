# Document pipeline

Upload signature validation and page inspection precede registration. Processing is queued. pypdf extracts native text per page; fewer than 40 non-whitespace characters triggers optional Docling routing. This threshold is a heuristic, not a calibrated OCR detector. Canonical pages have text, paragraph blocks, offsets, parser route and warnings. Layout tables and geometry are not yet fully represented. A mixed PDF routes through Docling as a whole; Tesseract full-page forcing is disabled.

## Implementation

`apps/api/app/parsing.py`

## Reproduce and verify

Generate samples with scripts/build_samples.py and run parser/evidence tests. Real scanned and mixed-page OCR acceptance remains open.

## Trade-off and next decision

Read the related ADR and `docs/PROJECT_STATUS.md` before changing supported behavior. Adapter existence is separate from verified runtime compatibility. Changes to parsing, schema, prompts or extraction require cache-version changes and a new saved evaluation run.
