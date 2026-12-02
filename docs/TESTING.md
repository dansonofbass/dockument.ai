# Verification and reproduction

Use a disposable database: backend tests drop their configured tables. Never use a user's document database. The latest full real PostgreSQL/model/OCR run passed **33 tests with six upstream deprecation warnings in 125.92 seconds**. It includes checkpoint reuse/invalidation, original-PDF hashes, conservative normalization and genuine table cells.

## Genuine integration

On this prepared Windows host, PostgreSQL 17.7 is available at 127.0.0.1:5433 through a local-only test Compose override. Set DATABASE_URL to postgresql+psycopg://dockument:local-development-only@127.0.0.1:5433/dockument_test, RUN_LAYOUT=1, RUN_LOCAL_MODEL=1, HF_HUB_OFFLINE=1 and OMP_NUM_THREADS=2; run `.venv/Scripts/python -m pytest apps/api/tests -q`. Fresh clones must install optional layout dependencies, Tesseract and acquire local models first. The core dependency lock intentionally excludes them.

Real tests cover native generated PDFs, scanned/mixed Docling conversion, table cells, source/Unicode/cross-page spans, Qwen HTTP inference, actual database transactions/claim concurrency, uploads/review/export and the original local 510-PDF manifest hashes. Normal model-free CI skips optional model/layout tests and the original corpus check. Opt-in does not turn a mock into a real model test; missing dependencies must fail explicitly.

`scripts/verify_compose.py` verified core container HTTP upload→separate worker→41 results→human edit→JSON export. `scripts/verify_postgres_recovery.py` uses a separate recovery_test database and kills a real child after claim, deliberately ages its lease and races four claimers. Keep destructive test and recovery databases separate. Parser and table reports contain actual timings under load.

## Controlled tests

The malformed-model JSON/error-availability cases use fake provider responses intentionally. `test_resumable_metrics.py` checks false positives and atomic JSON plus actual checkpoint reuse: a second synthetic run makes no new extraction calls, while a changed output-schema hash recomputes all 41 categories. This validates orchestration, not model accuracy. Browser API loading/failure tests intercept HTTP deliberately and are distinct from the real upload journeys.

## Frontend

`npm.cmd run lint`, `npm.cmd run typecheck`, `npm.cmd test`, `npm.cmd run build`; `npm.cmd audit --omit=dev`. ESLint uses Next core-web-vitals, TypeScript and hooks rules. Two narrowly documented exceptions cover async HTTP subscription startup; the image warning is disabled because local static export uses explicit-size original SVG assets. Vitest has two API utility tests.

With actual native API/worker and frontend on 8000/3000, set RUN_LAYOUT_E2E=1 and run `npx.cmd playwright test --reporter=line`. **16 tests passed** across desktop/mobile: sample/export, native upload/process/persisted human review/CSV, five-width overflow, scanned OCR/real geometry navigation, GitHub/fonts/evaluation selector, five-route axe WCAG A/AA checks, loading/API failure and missing-review recovery. Axe finds automated violations; it is not a complete accessibility certification. Keyboard and actual screenshots supplement it.

## Checks and boundaries

Ruff, Mypy (16 app files), pip check and npm production audit passed. Gitleaks v8.30.1 was downloaded from its official release with a verified release checksum: source candidate scan (265 paths at that point) and four-commit history scan found no leaks. Reports contain redacted results. The supplemental source scanner also passed. Re-run scanners after final staging. No scanner guarantees absence of secrets or hostile-PDF exploits.

Alembic upgrade/no-drift ran on PostgreSQL; disposable SQLite also passed downgrade/upgrade. The initial remote GitHub Verify workflow passed; final pushed changes require a new run. No optional OCR/model benchmark is attributed to ordinary CI.
