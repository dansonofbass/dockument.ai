# Known limitations

Phase 1 is not complete. No scanned-PDF OCR, Docling runtime check, complete structured tables, calibrated confidence, semantic retrieval, date/party normalization, all-category accuracy, official held-out evaluation, public GitHub repository or verified Docker/PostgreSQL execution. Source evidence can be mapped across pages but retrieved LLM chunks are page-local. Evidence matching verifies existence anywhere in the same document, not semantic entailment. Model digests are recorded in new job configurations and checked by the worker. Versions of optional parser binaries and weights still need complete reproducibility pinning. Single-user security only.

## Implementation

`docs/PROJECT_STATUS.md`

## Reproduce and verify

Use PROJECT_STATUS as the acceptance ledger. Do not present scaffolds as completed integrations.

## Trade-off and next decision

Read the related ADR and `docs/PROJECT_STATUS.md` before changing supported behavior. Adapter existence is separate from verified runtime compatibility. Changes to parsing, schema, prompts or extraction require cache-version changes and a new saved evaluation run.
