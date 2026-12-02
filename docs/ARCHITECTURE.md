# Architecture

A modular monolith separates HTTP, parsing, retrieval, extraction, provider I/O, storage and job execution. The browser never performs private inference. The worker polls durable database rows; frontend polling is simpler than SSE for a single user. SQLite and PostgreSQL 17.7 have both been verified. PostgreSQL ran migrations, concurrent recovery, actual container API/worker persistence and review/export.

## Implementation

`apps/api/app/main.py`

## Reproduce and verify

Run the upload-to-export API integration test and the Playwright workspace journey.

## Trade-off and next decision

Read the related ADR and `docs/PROJECT_STATUS.md` before changing supported behavior. Adapter existence is separate from verified runtime compatibility. Changes to parsing, schema, prompts or extraction require cache-version changes and a new saved evaluation run.
