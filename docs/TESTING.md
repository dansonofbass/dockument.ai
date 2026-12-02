# Testing

Backend tests exercise real in-memory synthetic PDFs and a real SQLite database; only model availability is mocked in its failure test. The opt-in local-model test is skipped without RUN_LOCAL_MODEL=1. Frontend unit tests cover API error and deletion handling; Playwright runs against real HTTP servers and a separate worker. Screenshots record desktop/mobile views. CI should use an isolated test database; never point tests at real user data.

## Implementation

`apps/api/tests`

## Reproduce and verify

Run .venv/Scripts/python -m pytest apps/api/tests -q; npm.cmd test; npx.cmd playwright test. Backend tests drop their configured database tables, so use DATABASE_URL=sqlite:///./runtime/tests.db.

## Trade-off and next decision

Read the related ADR and `docs/PROJECT_STATUS.md` before changing supported behavior. Adapter existence is separate from verified runtime compatibility. Changes to parsing, schema, prompts or extraction require cache-version changes and a new saved evaluation run.


Latest full backend run with RUN_LOCAL_MODEL=1: 24 passed. Normal model-free mode: 23 passed and one skipped. This includes parser deadline and malformed model JSON regression tests.
