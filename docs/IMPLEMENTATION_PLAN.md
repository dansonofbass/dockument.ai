> V3: current runtime uses online providers, isolated BYOK and private administrator sessions. Any local language-model experiments below are historical. Current commands: [Quickstart](QUICKSTART.md), [Benchmarks](MULTI_MODEL_BENCHMARKING.md), [Status](PROJECT_STATUS.md).

# Implementation plan

1. Inspect environment, reference and upstream schemas; record license strategy.
2. Acquire official CUAD annotations and registry, verify hashes, inspect splits and generate statistics.
3. Implement canonical pages/blocks, native parsing, optional Docling OCR, bounded retrieval, deterministic extraction, Ollama JSON output and evidence validation.
4. Implement SQLAlchemy persistence, Alembic migrations, atomic filesystem storage, leased durable jobs, immutable extraction runs, review history and exports.
5. Evaluate against training-derived validation; persist predictions and category metrics without official benchmark claims.
6. Build original Next.js frontend with precomputed synthetic playground and local upload/review flow.
7. Run backend checks, frontend checks/build, available integration and browser checks. Record unavailable services explicitly.
8. Write English and Persian guides, ADRs, Docker deployment and CI. Commit and publish only through available authenticated capabilities.

Phase 1 is complete only after genuine OCR, Docling, PostgreSQL worker concurrency, local model extraction and full UI flows have been exercised. Missing services are blockers to those checks, not grounds for simulated success.
