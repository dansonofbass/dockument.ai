# Roadmap

Real local model/OCR, canonical geometry and PostgreSQL/Docker checks now pass within the disclosed fixture scope. Complete larger model evaluations, improve category-specific legal correctness and strengthen isolation before calling Phase 1 complete. Phase 2 adds form relationships and geometry using DocumentProcessor and DatasetAdapter interfaces, with license-approved synthetic forms first. FUNSD stays isolated for research and is not downloaded. Phase 3 adds invoice-specific typed line items, tax and arithmetic validation. Batch automation, organizations, roles and retention follow later.

## Implementation

`apps/api/app/domains/extensions.py`

## Reproduce and verify

Keep disabled feature flags false until new schema, parser, evaluation and UI flows pass acceptance.

## Trade-off and next decision

Read the related ADR and `docs/PROJECT_STATUS.md` before changing supported behavior. Adapter existence is separate from verified runtime compatibility. Changes to parsing, schema, prompts or extraction require cache-version changes and a new saved evaluation run.
