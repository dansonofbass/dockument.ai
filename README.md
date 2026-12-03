# dockument.ai

Evidence-backed contract intelligence with Gemini, Groq and OpenRouter, a private administrator console, public BYOK, durable benchmarks and human review.

V3 replaces local language inference. Native PDF parsing, optional self-hosted Docling/Tesseract OCR, PostgreSQL, all 510 CUAD alignments, official 408/102 split, 41 categories, deterministic baseline, immutable outputs, append-only review and JSON/CSV export remain supported. Source evidence is checked deterministically; semantic/legal correctness still requires human review.

Start with [Quickstart](docs/QUICKSTART.md), [Admin guide](docs/ADMIN_GUIDE.md), [API keys](docs/API_KEYS.md), [BYOK](docs/BYOK.md), [benchmarks](docs/MULTI_MODEL_BENCHMARKING.md), [environment](docs/ENVIRONMENT_VARIABLES.md) and [Vercel deployment](docs/VERCEL_DEPLOYMENT.md). Root `.env` is canonical, ignored and loaded locally. No API key or plaintext administrator password belongs in source. Production admin fails closed without strong secrets and durable PostgreSQL.

The public sample is precomputed synthetic content. Online provider integration is not considered genuinely verified until real credentials complete generation/evidence checks. Hosted scanned OCR is unavailable; self-hosted OCR remains optional. Larger CUAD runs use the local online CLI and durable checkpoints; the full dataset is not deployed. See [status](docs/PROJECT_STATUS.md) and [delivery](docs/FINAL_DELIVERY.md) for measured results and current blockers.

The public GitHub repository and history are preserved. The existing ChatGPT Site is frozen and unchanged. MIT source; CUAD definitions/annotations © The Atticus Project, CC BY 4.0. Original contracts have separate rights. Ubuntu fonts use the Ubuntu Font Licence. Historical reports and prior architecture are preserved in Git and [archive](docs/archive/pre-v3/README.md). Forms and invoices remain disabled.
