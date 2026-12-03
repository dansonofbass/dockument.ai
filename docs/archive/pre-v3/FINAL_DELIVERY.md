# Phase 1 delivery and verification report — 2026-12-03

**Phase 1 is not complete.** This report distinguishes actual working integrations from remaining model quality and scope. Read PROJECT_STATUS.md for the current acceptance ledger. Historical failed experiments remain in IMPLEMENTATION_JOURNAL.md.

## 1. Actual source repository

https://github.com/dansonofbass/dockument.ai — public repository created with explicit user authorization. Existing Git history/identity preserved. Implementation commit bea0772 passed both GitHub Actions Verify jobs: https://github.com/dansonofbass/dockument.ai/actions/runs/46992839730 . Documentation-only follow-ups do not change that tested source result.

## 2. Public demo

https://dockument-ai-contracts.elegantninja256.chatgpt.site — Sites version 6 returned succeeded. The external Edge browser received landing HTTP 200, found the real repository header link and zero upload inputs on the documents route. Five packaged routes returned 200 locally with no private API requests. It contains synthetic precomputed samples and aggregate metrics; uploads and live inference are disabled. Exact publication IDs/source commit are in reports/site-publication.json.

## 3. Implemented features

Local FastAPI/Next.js modular monolith; PostgreSQL/SQLite; generated filesystem paths, PDF limits, deduplication, durable leases/retries/cancel/fencing; native and real scanned/mixed processing; local Docling ONNX layout/Tesseract; canonical page/block/table/geometry representation; 41 official CUAD categories; 11-category deterministic baseline; experimental 41-category Ollama; source evidence checks, Unicode/cross-page offsets; conservative date normalization; immutable machine outputs; append-only review and notes; JSON/CSV export; responsive Ubuntu/Ubuntu Mono interface, local PDF.js canvas and real source block highlight. All 510 original CUAD PDFs are hash-verified and aligned to annotations, with one explicit filename alias and no missing/ambiguous/low-coverage records.

## 4. Remaining incomplete features

Experimental category extraction has weak legal/span correctness. Larger Qwen 25/50/full-test experiments are unfinished unless their report below declares completion. Entity alias normalization, broad rotated/complex scans and tables, calibrated routing/quality, OS memory isolation and shared/tenant authorization remain unimplemented or unverified. No claim of reliable legal interpretation or production multi-user service is made.

## 5. Actual model configuration

Qwen2.5:0.5b, 494.03M parameters, Q4_K_M, 397,821,319 bytes, Apache-2.0; Ollama 0.40.19 CPU. Digest a8b0c51577010a279d933d14c2a8ab4b268079d44c5c8830c0a93900f1827c67. Temperature 0, context 2048, output 256 tokens, four threads; two evidence excerpts up to 280 characters each. No paid/cloud fallback. The earlier 600-token attempt truncated JSON. Invalid category output becomes validation_failed; it does not erase other categories. Human review is required.

## 6. Hardware and resource limits

Measured host: Windows 11, Intel Core Ultra 5 135U, 15.43 GiB total RAM, CPU inference. During concurrent work, free RAM fell to 0.51 GiB (96% use) and disk to 1.71 GiB. A redundant failed distribution archive was removed; documents/weights/checkpoints retained. Fresh setup needs core Python/Node dependencies; optional layout/model/Docker layers require multiple additional GB and free RAM. No universal minimum or GPU benchmark was established. Model ten-contract recorded category durations sum to 52.7 minutes; larger runs can take many CPU hours. This is measured scope, not a throughput guarantee.

## 7. Actual CUAD evaluation

| Run | Contracts | Complete | Presence precision | Recall | F1 | Positive token F1 |
| --- | --- | --- | --- | --- | --- | --- |
| baseline-development-structure | 10 | True | 0.789474 | 0.103448 | 0.182927 | 0.053132 |
| baseline-extended-structure | 25 | True | 0.879310 | 0.154545 | 0.262887 | 0.074195 |
| baseline-full-test-structure | 102 | True | 0.889796 | 0.175241 | 0.292814 | 0.076319 |
| baseline-heldout-structure | 50 | True | 0.918699 | 0.189597 | 0.314325 | 0.086079 |
| baseline-smoke-structure | 3 | True | 0.500000 | 0.069767 | 0.122449 | 0.033567 |
| ollama-development-structure | 10 | True | 0.410405 | 0.489655 | 0.446541 | 0.135656 |
| ollama-smoke-structure | 3 | True | 0.433962 | 0.534884 | 0.479167 | 0.113673 |

Scores are custom symmetric span/presence metrics, not the official CUAD scorer. Baseline includes unsupported categories in the denominator. Its full official held-out run has 27 false positives, 1,026 false negatives and 218 true positives; positive exact match 0.015273. Qwen smoke has positive exact match 0, 43 evidence-validation failures and valid-raw-quote source verification rate 0.395349. Source existence does not prove category correctness. The Qwen development row is a completed 10-contract benchmark. The extended 25-contract run remains partial; inspect its live summary for progress and do not call it complete. All configurations and per-category CSVs are saved; raw contract text/checkpoints are ignored.

Fixed/structure × keyword/semantic/hybrid retrieval was genuinely compared on three training-derived validation contracts. Best observed Recall@3 was structure+semantic 0.424359; keyword structure 0.354293. Default retrieval remains keyword pending broader evidence. Evidence replay ablation reduced model false positives from 55 to 30 but lowered presence F1. No held-out labels enter inference, examples or retrieval hints. CUAD scoring uses official text, not OCR text.

## 8. Parser comparison

Nine genuine native/scanned/mixed × pypdf/Docling/auto runs completed in reports/parser-comparison.json. Native pypdf 0.033 s; explicit native Docling 41.21 s; auto native 0.0179 s. Native-only scanned text was empty and warned. Explicit scanned Docling 50.89 s; auto scanned 35.96 s; explicit mixed 33.01 s; auto mixed 37.20 s. These synthetic fixture timings include startup under variable load.

## 9. OCR and layout results

Tesseract English + local ONNX Docling succeeded on scanned and mixed two-page fixtures. Scan had OCR on both pages; mixed had OCR on page 2. Text offsets, real boxes/origins, source quote and actual browser highlight passed. RapidOCR repeatedly exceeded the conversion budget; Tesseract emitted small-region orientation warnings before successful conversion. A real synthetic ruled table conversion recovered 4×3 cells with all 12 expected strings in 53.49 s (reports/table-verification.json). This is not a corpus-wide OCR or table accuracy claim.

## 10. PostgreSQL verification

PostgreSQL 17.7 migrations upgrade/no-drift passed. Real API persistence, atomic worker results, human review/export and concurrency passed. A child process claimed then exited with code 7; after deliberate lease aging, exactly one of four concurrent claimers acquired a new token (attempts=2). Tests use separate destructive databases. See reports/postgres-recovery.json and DATABASE.md.

## 11. Docker verification

Core Compose image build and HTTP upload→separate worker→41 results→edit→export succeeded. Initial files-volume ownership caused upload failure; the image now creates/chowns the directory before switching to its non-root user. Persistent volumes were preserved. The core image excludes optional large OCR dependencies/weights; full native OCR/model verification does not prove a layout-enabled container. The final rebuilt API/worker/web images also passed this same flow again; reports/docker-verification.json records readiness database=true, model=true, frontend 200 and completed 41-result processing.

## 12. Actual checks

35 backend tests passed against real PostgreSQL with RUN_LAYOUT=1 and RUN_LOCAL_MODEL=1 in 111.37 s; six upstream deprecation warnings. 16 Edge browser checks passed across desktop/mobile, including real OCR, persisted review, exports, five responsive widths, five-route axe checks and controlled failure states. Vitest: 2 passed. Ruff, Mypy (16 app files), frontend ESLint/TypeScript, pip check and npm production audit passed (0 reported vulnerabilities). Production sample Next build generated 15 static pages. Gitleaks v8.30.1 source candidate and Git history scans found no leaks; supplemental scanner passed. Scanner coverage is not a security guarantee. Mocked error/orchestration tests are described separately in TESTING.md.

## 13. Actual screenshots

- [Desktop landing](../design/screenshots/landing-desktop.png) and [mobile landing](../design/screenshots/landing-mobile.png), captured after sample/fonts loaded from the production build.
- [Desktop sample](../design/screenshots/playground-desktop.png) and [mobile sample](../design/screenshots/playground-mobile.png).
- [Desktop OCR review](../design/screenshots/ocr-review-desktop.png) and [mobile OCR review](../design/screenshots/ocr-review-mobile.png), real canvas and source block overlay.

## 14. Security and licensing limits

Supported boundary: trusted single user on localhost. Optional bearer token is not tenant authorization. Parser 110/120-second and job 15-minute limits bound time, not native-library memory or hostile-file execution. Public API exposure is unsupported. Project/synthetic code MIT; CUAD annotations CC BY 4.0, original contracts separate rights; Qwen Apache-2.0; Ubuntu UFL; dependency/model notices in LICENSES.md and manifests. No AGPL detected in the installed optional inventory. No datasets, weights, secrets, raw predictions or sensitive environment files are published. FUNSD remains isolated/undownloaded pending rights review.

## 15. Local startup

Follow README.md/QUICKSTART.md: create venv, install core dev lock and editable API, migrate, start localhost API, start worker, then npm ci/npm run dev. Set DATABASE_URL consistently for API and worker. For Docker, start Docker Desktop then docker compose up --build; stop native port 8000/3000 services first. For OCR install optional Docling/Tesseract and acquire local models; for inference install official Ollama and pull qwen2.5:0.5b. Model and OCR assets are intentionally absent from Git. Do not point destructive tests at real document databases.

## 16. Bilingual documentation

[English/Persian index](INDEX.md), [Persian OCR](fa/04-ocr-and-layout.md), [local models](fa/06-local-models.md), [database/workers](fa/10-database-and-workers.md), [evaluation](fa/11-evaluation-explained.md), [Docker](fa/13-deployment.md), [English interview guide](INTERVIEW_GUIDE.md), [Persian interview guide](fa/15-interview-preparation.md), and 16 ADRs. Updated decisions describe actual RapidOCR timeout, Tesseract success, bounded Qwen output, PG recovery, retrieval ablations and their trade-offs.

## 17. Remaining blockers

Model quality and expanded CPU evaluation remain the main acceptance gaps; low available RAM/disk constrain additional heavy comparisons. No authentication/publication blocker remains. Baseline full test is complete; model full test is not. Do not substitute three-document metrics for 50/102, or describe checkpoint progress as completion. Broad hostile-file/multi-user hardening needs explicit future design. The current reports disclose exactly what ran.

## 18. Exact Phase 2 gate

Complete the Phase 1 ledger and review results with the user first. Keep forms/invoices disabled. Then verify FUNSD rights for isolated research (or use commercially permitted synthetic forms), define typed key/value/relationship results, geometry/IoU and relationship evaluation, form-specific splits and review UX. Reuse ingestion, OCR/layout, canonical blocks/boxes, storage, durable workers, checkpointing and PDF/review components as detailed in PHASE2_REUSE.md. Do not repurpose CUAD scores as form accuracy or begin invoice extraction during this gate.

## Remote browser verification

The existing Browser smoke workflow also completed successfully on implementation commit bea0772: https://github.com/dansonofbass/dockument.ai/actions/runs/46993204418 . It starts actual HTTP API/worker/static frontend in CI. Optional OCR/model assets are absent there; the local 35-test and 16-browser runs separately verify those genuine integrations. See reports/ci-verification.json for returned commit/status provenance.

## Checkpoint reuse and active evaluation

The final three- and ten-contract Qwen reports reuse genuine model responses after exact guards confirmed identical model digest, prompt/provider, schema, retrieval, registry and input data. Extraction AST equivalence permits only the deterministic date normalization change. All 410 reused category responses retain their recorded duration; no new inference is claimed. reports/evaluation-reuse.json records the proof. Historical pre-normalization reports are archived. The sequential 25-validation→50-heldout run is active locally; it writes category checkpoints and partial reports without automatic public publishing. Full 102-contract model evaluation is not automatically queued on this host.

Date canonicalization of the final baseline against mechanically transformed CUAD date spans found 14/47 Agreement Date, 2/28 Effective Date and 0/12 Expiration Date exact matches on the unambiguous-reference subset. These are not independently annotated normalized legal values; see reports/normalization-evaluation.json.

Seven of the 510 aligned original PDFs exceed the API's retained 100-page limit (corpus range 1–154 pages). Dataset alignment and official-text evaluation are separate from API upload acceptance.

The final model JSON/schema failure count is zero; its 162 failed categories are evidence failures, with 373 discarded generated quotes, including duplicate discards in total. Earlier archived reports used a conflated schema_failure_count field. Current reports separate the causes; raw scores were unchanged by re-scoring.

## Hosted version 6 verification

Four production browser checks passed against the actual public Site on desktop/mobile, covering five-route automated accessibility, working client navigation with no missing segment payloads, no upload inputs and zero private API traffic. The corresponding local public-build checks also passed four tests. The full genuine PostgreSQL/model/OCR suite passed 35 tests with six upstream warnings in 111.37 seconds.

Evidence accounting audit: ten contracts generated 619 quotes (570 distinct), accepted 246 distinct values, discarded 49 duplicates and 324 unsupported distinct quotes. Pure distinct-quote verification was 0.431579; the legacy displayed acceptance rate 0.397415 includes duplicate discards in its denominator. See reports/evidence-accounting.json and evaluation/scripts/evidence_accounting.py.
