# Delivery report

Read `PROJECT_STATUS.md` for the acceptance ledger and exact limits. The project is **not Phase 1 complete**.

## Delivered

Working local native-PDF baseline upload-to-review-to-export, durable SQLite jobs, source evidence checks, CUAD annotated-text integration, generated evaluation, Next.js application and static hosted demonstration, original SVG branding, deployment configuration, tests and bilingual documentation.

## Links and startup

- Public synthetic sample: https://dockument-ai-contracts.elegantninja256.chatgpt.site (Sites reports successful publication; direct hosted probe from this environment returned 403).
- GitHub project: not created; authenticated Windows Git session is available, but automatic approval review requires explicit public-creation/push approval. No invented URL.
- Startup: README.md and QUICKSTART.md provide three terminals: API, worker and Next.js frontend. Default ports are localhost 8000 and 3000.

## Hardware and model

Windows 11, Python 3.14.7, Node 24.18.0, Intel Core Ultra 5 135U, 16 GB RAM with about 1 GB initially free, approximately 15 GB disk initially free. GPU information could not be verified. qwen2.5:0.5b Q4_K_M ran through Ollama 0.40.19 on CPU. Its retrieved license is Apache-2.0. A synthetic 41-category pass took 28.50 seconds and found eight source-backed category results, while one category failed evidence validation. This is not labeled accuracy. Allow free RAM beyond weight size.

## Data and architecture

CUAD v1 upstream commit `67faa0e6023b04fcaae6cc09497ab00e5d63a2a2`, archive SHA-256 `f8161d18bea4e9c05e78fa6dda61c19c846fb8087ea969c172753bc2f45b999a`. Official 408 training/102 test documents, 41 registry categories. Original PDF corpus acquisition remains unfinished.

The modular monolith separates FastAPI, filesystem storage, SQLAlchemy persistence, durable worker, parsing, retrieval, extraction, providers, source verification and review. SQLite native behavior is verified; PostgreSQL/Docker and optional layout stack are configured but unverified.

## Measured results and observations

24 backend tests passed with the genuine local model enabled; ordinary model-free CI reports 23 passed and one skipped. Two frontend tests and six Playwright journeys passed. Lint, types, production builds, migration roundtrip, pip check and supplemental secret scan passed. npm audit reported zero known vulnerabilities. Three validation contracts/123 questions produced presence F1 0.122449 and positive span F1 0.033567. These poor baseline results and their small scope are disclosed. Timing is persisted in the sample and report, with no throughput guarantee.

Observed failed attempts included a nondeterministic synthetic PDF, a category capitalization join mismatch, browser test navigation races, Git Schannel errors and the unavailable in-app browser pipe. Fixes are in IMPLEMENTATION_JOURNAL.md. No model experiment is claimed.

## Security, licenses and remaining bugs

Trusted single-user local use only. Missing hard parser memory isolation and multi-user authorization prevent a production live API claim. Evidence existence is not legal correctness. Richer canonical tables/geometry, genuine OCR and real PostgreSQL remain unfinished. MIT original source; CUAD CC BY 4.0 definitions/annotations with separate underlying contract rights; IBM Plex SIL OFL; psycopg LGPL; optional model/layout audits remain separate. FUNSD is not downloaded.

## Documentation, screenshots and study order

Start at INDEX.md. Inspect `design/screenshots/landing-desktop.png`, `landing-mobile.png`, playground screenshots and the two rendered sample PDF pages. Study schemas.py, parsing.py, extraction.py, workers.py, db.py, main.py and review.tsx, followed by evaluation/scripts/run.py, the ADRs and interview guides.

## Phase 2

Use the disabled DocumentProcessor/DatasetAdapter interfaces. Add form-specific key-value relationships, spatial evidence, a versioned result schema, licensed synthetic fixtures and dedicated metrics before exposing a forms UI. FUNSD remains isolated research-only pending explicit license clearance. Invoices need separate line items and financial consistency rules.


The attempted labeled CUAD model run did not complete: output-budget truncation caused invalid JSON on the first contract. No model accuracy metrics are reported. A regression test now verifies that malformed responses are flagged per category.


The genuine local-model API/worker journey completed in 40.43 seconds observed, preserving all 41 category outcomes and rejecting one unsupported-evidence category. See reports/local-model-api.json. Local project source has been committed; public GitHub creation/push remains blocked on the explicit pending approval.
