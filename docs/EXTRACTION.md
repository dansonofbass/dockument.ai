# Extraction and evidence

The baseline uses explicit phrase dictionaries for 11 categories. Other categories return unsupported. Ollama receives category-specific definitions and up to three bounded retrieved chunks. Its structured response contains quotes only. Source verification maps Unicode and whitespace normalized matches back to real page offsets. Found values always require evidence. A verified quotation establishes textual presence, not that it answers the legal category correctly. Human review remains required.

## Implementation

`apps/api/app/extraction.py`

## Reproduce and verify

Test invented quotations, Unicode ligatures, cross-page spans, unsupported categories and missing fields. Conservative date normalization in normalization.py converts a single unambiguous valid English/ISO date to ISO. Numeric locale ambiguity and multiple dates retain source text. Entity alias inference is not implemented.

## Trade-off and next decision

Read the related ADR and `docs/PROJECT_STATUS.md` before changing supported behavior. Adapter existence is separate from verified runtime compatibility. Changes to parsing, schema, prompts or extraction require cache-version changes and a new saved evaluation run.
