# Database and transactions

documents holds metadata and a canonical JSON projection. processing_jobs holds configuration, lease, retry state and a unique cache key. extraction_results records category outputs by job; human_reviews is append-only. Foreign keys cascade deletion. Structured JSON avoids unused entity fragmentation in this initial implementation; page and evidence normalization into separate tables remains future work. Worker completion and results commit together. UUID lease fencing prevents revoked workers from committing.

## Implementation

`apps/api/app/db.py`

## Reproduce and verify

Apply Alembic revision 0001. Test cancellation, stale recovery, duplicate requests and cascade deletion. PostgreSQL concurrent-worker tests remain required.

## Trade-off and next decision

Read the related ADR and `docs/PROJECT_STATUS.md` before changing supported behavior. Adapter existence is separate from verified runtime compatibility. Changes to parsing, schema, prompts or extraction require cache-version changes and a new saved evaluation run.
