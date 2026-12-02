# dockument.ai engineering requirements

- Build Phase 1 as a local-first modular monolith: FastAPI, Next.js, PostgreSQL, filesystem storage, durable worker and Ollama provider.
- No mandatory paid APIs, remote inference fallbacks, private-document uploads to external services, or AGPL dependencies.
- Preserve page provenance; never fabricate geometry, evidence, metrics, URLs or completion claims. Keep machine outputs immutable and reviews append-only.
- Use official CUAD category names and definitions. Preserve official held-out splits; derive validation only from training documents. Keep all data and weights out of Git except permitted synthetic fixtures and manifests.
- Forms and invoices are disabled extension interfaces, not supported products. FUNSD remains isolated and undownloaded pending license verification.
- Default servers bind localhost. Enforce bounded uploads, PDF validation, generated file paths, evidence checks, CSV sanitization, and job fencing.
- Use the supplied design reference with the required dark palette and original SVG brand. Public demos must label precomputed samples.
- Update docs/PROJECT_STATUS.md and docs/IMPLEMENTATION_JOURNAL.md with actual checks and blockers. Run meaningful tests and production builds. Never mark Phase 1 complete while a core acceptance criterion is missing.
- Preserve existing Git identity and unrelated work. Do not commit secrets, databases, weights, private files, restricted data or build caches.

- Use self-hosted Ubuntu for primary typography and Ubuntu Mono for technical content, preserving the existing palette and original logo.
