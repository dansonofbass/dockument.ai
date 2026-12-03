# dockument.ai engineering requirements

- V3 supersedes the local-inference design: use approved Gemini, Groq and OpenRouter online APIs exclusively for language-model inference. No Ollama, local LLM/embedding weights, or mandatory paid infrastructure.
- Preserve FastAPI/Next.js/PostgreSQL, local native/OCR parsing, evidence, immutable outputs and append-only review. Provider transmission requires explicit consent. Public BYOK must never resolve administrator keys.
- Preserve page provenance; never fabricate geometry, evidence, metrics, URLs or completion claims. Keep machine outputs immutable and reviews append-only.
- Use official CUAD category names and definitions. Preserve official held-out splits; derive validation only from training documents. Keep all data and weights out of Git except permitted synthetic fixtures and manifests.
- Forms and invoices are disabled extension interfaces, not supported products. FUNSD remains isolated and undownloaded pending license verification.
- Default local servers bind localhost. Enforce bounded uploads, PDF validation, generated file paths, evidence checks, CSV sanitization, and job fencing. All administrator operations require independent server authorization, durable sessions/rate limits and CSRF checks. Fail closed in production without durable storage and strong secrets.
- Use the supplied design reference with the required dark palette and original SVG brand. Public demos must label precomputed samples.
- Update docs/PROJECT_STATUS.md and docs/IMPLEMENTATION_JOURNAL.md with actual checks and blockers. Run meaningful tests and production builds. Never mark Phase 1 complete while a core acceptance criterion is missing.
- Preserve existing Git identity and unrelated work. Do not commit secrets, databases, weights, private files, restricted data or build caches.

- Use self-hosted Ubuntu for primary typography and Ubuntu Mono for technical content, preserving the existing palette and original logo.
- Freeze the existing ChatGPT Sites deployment exactly as it is. Never publish or modify it. All new deployment targets Vercel; Services is beta. Never transfer the local .env automatically. Keep canonical local secrets in the ignored root .env; no secrets in NEXT_PUBLIC variables or plaintext key persistence.
- Preserve historical Qwen predictions/reports/checkpoints. Stop all project-owned local LLM execution and remove active download/startup paths; retain optional dependencies needed for OCR/layout.
- Benchmarks use bounded durable contract/category-group tasks, exact model/configuration provenance, budgets and checkpoints. No fabricated results or simulated progress. Missing keys are external blockers, not evidence of successful provider execution.
