# Project status — 2026-12-03

**Phase 1 is incomplete.** A working local baseline flow and deployed synthetic demonstration exist. A genuine small-model run is verified; OCR and production-oriented acceptance checks remain open.

## Verified implementation

- Native PDF ingestion: signature, size/page count and encryption checks, generated storage paths, checksum deduplication.
- Canonical pages/blocks with real Unicode offsets, route reason and parser duration.
- Official CUAD v1 annotated text archive and 41-category definitions, pinned upstream commit and SHA-256; official 408/102 split preserved.
- Training integrity: 22,450 separate-span questions, no malformed training offsets, no cross-official-split title/content duplicates. One duplicate content pair exists within training; both titles map to training, not validation.
- Paragraph-aware bounded chunks, BM25-like candidate ranking, narrow deterministic baseline and explicit unsupported states.
- Unicode/whitespace source verification, cross-page evidence mapping, unsupported-quote rejection, no fabricated geometry.
- SQLAlchemy persistence, Alembic migration, SQLite native execution, leased database jobs, CAS concurrency, retries, cancellation, stale recovery and fenced completion.
- Immutable machine output, append-only review history, JSON and sanitized CSV exports, deletion and cleanup.
- Original SVG brand, self-hosted IBM Plex fonts, dark responsive Next.js frontend, local upload/review workspace, precomputed synthetic playground and generated evaluation dashboard.
- English documentation, 17 Persian guides, 16 ADRs, 50 interview questions/answers in each language and Mermaid diagrams.
- Public sample deployed with Sites. Uploads and live inference are disabled in the packaged public build.

## Actual checks

| Check | Result |
| --- | --- |
| Backend pytest | 24 passed with RUN_LOCAL_MODEL=1; ordinary CI 23 passed / 1 skipped; 1 upstream httpx deprecation warning |
| Python Ruff | Passed with explicit project configuration |
| Mypy | Passed, 14 application source files |
| Frontend TypeScript | Passed |
| Frontend Vitest | 2 passed |
| Playwright Edge | 6 passed: desktop/mobile sample, upload/process/review/export and five-width overflow checks |
| Production Next.js build | Passed, 15 static pages |
| Public sample build | Passed with NEXT_PUBLIC_DEMO_ONLY=1 |
| Static demo route checks | Landing, playground, documents and evaluations returned 200 locally |
| Hosted-sample upload guard | Confirmed sample-mode heading and zero file inputs |
| Alembic | Upgrade, no-drift check, downgrade/base and upgrade/no-drift roundtrip passed on disposable SQLite |
| Dependency consistency | pip check passed |
| npm audit | 0 known reported vulnerabilities at execution time |
| Supplemental secret scan | Passed; not a full dedicated scanner |
| PDF/sample screenshots | Both PDF pages and desktop/mobile web views rendered and visually inspected |
| Docker/real PostgreSQL | Not run: daemon unavailable |
| Genuine Ollama | Passed with qwen2.5:0.5b CPU; full synthetic pass 28.50 seconds |
| Docling / OCR | Not run: dependencies absent and host memory constrained |
| GitHub Actions | Workflow files exist; not run remotely because no public GitHub repository |

## Actual evaluation

CUAD v1 training-derived validation subset: **3 documents, 123 category questions**. Narrow deterministic baseline, official text input, custom symmetric multi-span scoring.

| Metric | Value |
| --- | --- |
| Clause-presence precision | 0.500000 |
| Clause-presence recall | 0.069767 |
| Clause-presence F1 | 0.122449 |
| Positive span token F1 | 0.033567 |
| Positive exact match | 0 |

This is a weak baseline and not an official full CUAD benchmark. See `reports/evaluations/latest.json`, CSV and Markdown. Actual sample parsing/evaluation timing is in generated artifacts; no sustained throughput, model latency or percentile guarantee is claimed.

## Deployment and repository

Public sample: https://dockument-ai-contracts.elegantninja256.chatgpt.site

Sites deployment `appgdep_6b1074853048819191f0011e4e764a90` returned succeeded. Public access change was initially rejected by automatic review, then explicitly approved by the user and applied. Direct Python probes of the hosted URL returned HTTP 403 in this execution environment; public route behavior is therefore not independently verified here. Native Sites publication is verified; local packaged routes and interactions are verified.

The root project Git repository is local. Existing identity preserved. GitHub account confirmed as `dansonofbass`; no public project repository was created. Connected GitHub tools lack repository creation. A later check verified an existing Windows Git Credential Manager session for dansonofbass. Automatic approval review blocked exact public repository creation pending explicit user approval. Git Schannel failed; selecting OpenSSL only in the isolated Sites checkout allowed source push, preserving certificate validation. Sites source publication is not a GitHub project repository.

## Blocking Phase 1 completion

1. Run comparative labeled-data model evaluations and larger models when resources permit. The small CPU model smoke and digest recording are complete.
2. Install/license-audit Docling and local Tesseract, acquire/generate scanned and mixed fixtures, verify actual OCR and table/layout provenance. Complete canonical tables, sections and geometry.
3. Start Docker/PostgreSQL and verify container builds, migrations, concurrent workers and recovery on the real database.
4. Acquire and map official original PDFs safely; annotation text integration alone does not fulfill PDF corpus integration.
5. Improve all-category extraction, semantic/date normalization and retrieval diagnostics. Run parser/chunking/retrieval/model comparisons and disclosed held-out evaluation when feasible.
6. Parser subprocess deadlines are implemented; add hard memory isolation and sandboxing before processing hostile files. Complete per-user authorization before any shared live API deployment.
7. Create the authorized public GitHub repository through a capable authenticated client, push the locally prepared source, set real links and run CI.

## Other unfinished requirements

Automatic frontend OpenAPI type generation, semantic retrieval, calibrated confidence, richer operational metrics, complete dependency/weight audit for optional layout, comprehensive frontend component tests and full WCAG audit. Forms/invoices are disabled extension protocols, not completed features.


## Actual local-model smoke

Ollama 0.40.19, qwen2.5:0.5b Q4_K_M, CPU. Full synthetic pass: 41 categories, eight source-backed results, one category-level evidence rejection, 28.50196 seconds. This is not a labeled accuracy measurement and remains separate from CUAD reports. Digest and predictions are in reports/local-model-smoke.json.

The final sample is saved as version 3, source commit f4e14a179dad221ad2b7379766e50e2eccd513df. Deployment state is recorded in reports/site-publication.json. Python pip-audit also completed with no known vulnerabilities reported.


The attempted labeled CUAD model run did not complete: output-budget truncation caused invalid JSON on the first contract. No model accuracy metrics are reported. A regression test now verifies that malformed responses are flagged per category.


The real API/durable-worker local-model journey also completed: 41 results, eight found, one validation failure, 40.43 seconds observed wall time. See reports/local-model-api.json. The project has local commit b388fcb plus a final handoff documentation commit.


## Completion pass audit — 2026-12-03

- [x] Existing Git history and architecture inspected; no restart or history replacement.
- [x] Public repository created under explicit renewed authorization: https://github.com/dansonofbass/dockument.ai. Push and CI checks are tracked below as they finish.
- [x] Typography corrected to self-hosted Ubuntu and Ubuntu Mono; original palette and brand preserved.
- [ ] Original CUAD PDFs: official Hugging Face source discovered (511 PDFs); acquisition/alignment underway.
- [ ] Docling/local OCR: installation underway after memory/disk inspection.
- [ ] PostgreSQL and Docker: Docker Desktop launch attempted; real service verification remains pending.
- [ ] Resumable evaluation and expanded 10/25/50-document runs.
- [ ] Parser/chunking/retrieval/evidence ablations and genuine OCR comparison.
- [ ] Updated frontend QA, bilingual guides, Phase 2 reuse mapping and final verification.

Previous three-contract results remain historical measured evidence, not a Phase 1 completion claim. Current host free RAM was 0.94 GiB and free disk about 11.5 GB at audit start.
