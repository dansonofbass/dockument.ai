# Extraction and evidence

The baseline uses explicit phrase dictionaries for 11 categories. Other categories return unsupported. Ollama receives category-specific definitions and up to three bounded retrieved chunks. Its structured response contains quotes only. Source verification maps Unicode and whitespace normalized matches back to real page offsets. Found values always require evidence. A verified quotation establishes textual presence, not that it answers the legal category correctly. Human review remains required.

## Implementation

`apps/api/app/extraction.py`

## Reproduce and verify

Test invented quotations, Unicode ligatures, cross-page spans, unsupported categories and missing fields. Conservative date normalization in normalization.py converts a single unambiguous valid English/ISO date to ISO. Numeric locale ambiguity and multiple dates retain source text. Entity alias inference is not implemented.

## Trade-off and next decision

Read the related ADR and `docs/PROJECT_STATUS.md` before changing supported behavior. Adapter existence is separate from verified runtime compatibility. Changes to parsing, schema, prompts or extraction require cache-version changes and a new saved evaluation run.

## Date-value canonicalization study

`evaluation/scripts/normalization_compare.py` reuses the final baseline full-test checkpoints. It transforms official raw date answer spans with the conservative normalizer and separately counts the references that become unambiguous ISO dates. Agreement Date: 47 eligible questions of 93 positives, 14 exact normalized-set matches; Effective Date: 28 of 70, 2 matches; Expiration Date: 12 of 78, 0 matches. See reports/normalization-evaluation.json. This is an eligible-subset comparison against mechanically canonicalized spans, not independently annotated normalized legal values or a general date accuracy score. It exposes weak extraction rather than disguising it with successful unit tests.
