> V3: current runtime uses online providers, isolated BYOK and private administrator sessions. Any local language-model experiments below are historical. Current commands: [Quickstart](QUICKSTART.md), [Benchmarks](MULTI_MODEL_BENCHMARKING.md), [Status](PROJECT_STATUS.md).

# Verification and reproduction

Use a disposable database: backend tests drop their configured tables. Never use a user's document database. The latest full real PostgreSQL/model/OCR run passed **35 tests with six upstream deprecation warnings in 111.37 seconds**. It includes checkpoint reuse/invalidation, original-PDF hashes, conservative normalization and genuine table cells.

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

Alembic upgrade/no-drift ran on PostgreSQL; disposable SQLite also passed downgrade/upgrade. Implementation commit 4257253 passed the remote GitHub Verify workflow (backend and frontend), run 46992839730. No optional OCR/model benchmark is attributed to ordinary CI.

## Remote browser verification

The existing Browser smoke workflow also completed successfully on implementation commit bea0772: https://github.com/dansonofbass/dockument.ai/actions/runs/46993204418 . It starts actual HTTP API/worker/static frontend in CI. Optional OCR/model assets are absent there; the local 35-test and 16-browser runs separately verify those genuine integrations. See reports/ci-verification.json for returned commit/status provenance.

## Public-build regression checks

The hosted-only documents view exposed a CSS-specificity contrast defect. The plain static server also needed text/plain for exported RSC payloads, and the build now materializes flattened aliases for nested Next segment-prefetch payloads. Public browser tests cover navigation without missing segment payloads, five-route axe checks, no upload control and no private API traffic on desktop/mobile. The Browser smoke workflow now runs the full local application first, then a separate public sample build and these public-only checks.

Validation metrics were also corrected: schema_failure_count now counts only JSON/schema errors; evidence and total category validation failures are separate. A regression test distinguishes those paths. Historical archived fields must be read with the correction in EVALUATION.md.

## Hosted version 6 verification

Four production browser checks passed against the actual public Site on desktop/mobile, covering five-route automated accessibility, working client navigation with no missing segment payloads, no upload inputs and zero private API traffic. The corresponding local public-build checks also passed four tests. The full genuine PostgreSQL/model/OCR suite passed 35 tests with six upstream warnings in 111.37 seconds.

The final Docker upload-to-export verification passed again after the static payload fix. Its focused desktop/mobile journeys passed six tests. The reused persistent database exposed a harness assumption: checksum deduplication preserves the original stored filename, so upload journeys now follow the actual registration response document ID instead of assuming the newly selected filename becomes a new row. No stored data was removed to make a test pass.
