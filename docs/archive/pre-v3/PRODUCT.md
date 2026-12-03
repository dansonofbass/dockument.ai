# Product scope

Turn English commercial contract PDFs into reviewable evidence-backed records. This is not legal advice. The working baseline supports a limited set of clause categories; the complete CUAD registry is available to the Ollama adapter. Forms and invoices are disabled interfaces.

## Implementation

`apps/api/app/domains/extensions.py`

## Reproduce and verify

Use the synthetic playground, then upload its PDF to the local workspace and choose Deterministic baseline.

## Trade-off and next decision

Read the related ADR and `docs/PROJECT_STATUS.md` before changing supported behavior. Adapter existence is separate from verified runtime compatibility. Changes to parsing, schema, prompts or extraction require cache-version changes and a new saved evaluation run.
