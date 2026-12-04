## 2026-12-04 — quality optimization delivery

Completed frozenGemini baseline and matchingQwen baseline; added balanced deterministic retrieval, exact anchored multi-segment answers, category guidance, strict canonical validation and bounded provider output-admission recovery. Qwen three-contractF1/tokenF1=.734177/.471584; offline strict Recall@5=.752252. Reprocessed privatePDFs and preserved all historical artifacts. Verified21-question second pass brought no score gain.10-contract run paused163/410then dailyquota blocked further work; online 25notstarted.60-test deployedcodeCI passed; final61-test suite passed locally before finalcommit.30 browser journeys/2OCRskips and genuineproduction Qwen API/browser passed. Removed485680476project cache file bytes. Liveproductionadmincheckpending; no auth/key/infrastructure/Sites changes. See [quality report](PHASE1_QUALITY.md).

### Earlier progress and release history

# Quality optimization update —2026-12-03

See [Phase 1 quality](PHASE1_QUALITY.md). Gemini frozen baseline and matching Qwen baseline completed; exact-anchor/hybrid Qwen smoke improved to73.42%presenceF1/47.16%positive token F1. Larger online validation, private reprocessing and release verification are in progress; free-quota/provider failures are preserved. Historical115private files remain byte-identical. Phase 1 is not marked complete.

## Update — 2026-12-03

Shared documented free-tier eligibility, real three-provider inference and durable private PDF comparison are implemented. Prior missing-key notes below are historical. Live signed-in production admin check remains pending by owner choice. See [current delivery](FINAL_DELIVERY.md).

# Engineering journal — 2026-12-02, Asia/Yerevan

## Environment and boundaries

Inspected the initially empty workspace and supplied Docling screenshot before editing. Windows 11, Python 3.14.7, Node 24.18.0, Intel Core Ultra 5 135U, 16 GB RAM. Approximately 1 GB RAM and 15 GB disk were free. WMI hardware queries were denied; Node and Python provided safe fallback measurements. GPU availability remains unknown. Docker CLI exists, daemon pipe does not. Ollama/Tesseract were absent on PATH.

## Dataset inspection changed the adapter

Fetched the official repository through Python HTTPS after Git Schannel authentication failed. The archive has full 510 records and official 408/102 splits. Training repeats each contract context under separate question paragraphs. The CSV has metadata prefixes and a capitalization difference between Notice Period to Terminate Renewal and question labels. We strip prefixes and use case-insensitive matching while preserving the CSV display name. Labels from the held-out test file were not used for prompts or validation.

## Baseline and evidence

Implemented explicit phrase extraction for a limited category set rather than claiming all-category deterministic competence. Other baseline results say unsupported. Unicode normalization carries source-index maps so ligatures and whitespace changes still produce real offsets. Cross-page evidence returns individual page spans. Verified text is not semantic correctness or calibrated probability.

## First failures and corrections

The duplicate-upload test initially generated a different PDF timestamp/identifier each invocation; fixed its synthetic Canvas to invariant output, then checksum deduplication passed. The first evaluation failed on the official category capitalization mismatch; fixed the join rather than changing labels. Initial type checking caught ambiguous result-status types and optional DB records; corrected those and typed SQLAlchemy cursor result handling. Initial browser tests had a route-transition race and an overbroad pre selector; explicit URL waits and scoped selectors now pass desktop.

## Measured result

Three validation contracts, 123 questions: presence F1 0.12245 and positive span token F1 0.03357. Poor recall is expected from the narrow baseline. No tuning against held-out labels or fake model comparison was attempted. Dataset and schema hashes are persisted.

## UI and execution

Built a static-export-capable Next.js frontend with original dock/document SVG brand, required palette, self-hosted IBM Plex fonts and synthetic sample. In-app browser pipe failed; installed Edge worked with Playwright. Inspected actual screenshots. Live native API/worker processing and human review were exercised. Container and OCR execution remain unverified. A Docling resolution dry-run found compatible distributions but would add a large scientific stack; it was not installed under the tight free-memory budget.

## Publication boundary

Connected GitHub reports dansonofbass. Available connector lacks repository creation; Git HTTPS has a Schannel credential error and gh is unavailable. Never substitute an invented repository URL. Public hosting is a separate pending step, not proof that the private API is safe to expose.


## Final visual verification found a product defect

The sandboxed native PDF iframe displayed a blocked-plugin placeholder. Replaced it with a local PDF.js 6.5.438 canvas renderer, matching bundled worker and standard fonts, and no PDF action/annotation execution layer. Added a browser assertion for a completed canvas render. Re-ran six browser journeys successfully and inspected the corrected original-PDF review screenshot. A re-opened review now initializes its value from the latest saved correction.

## Dataset duplicates and model installation attempt

Integrity checks found one duplicate text pair in official training, with both names assigned to train. Added an explicit guard against train/validation content leakage; no current split crossing was found. Dataset downloads now pin the inspected commit and validate the known archive SHA-256 before extraction.

The host still has less than 2 GB free RAM. Checked official Ollama release v0.40.19: normal Windows portable package is about 1.6 GB. Attempting the smaller official 254 MiB ROCm package to inspect whether a CPU executable is included; no model success is claimed unless the real integration test completes.


## Genuine local-model execution — 2026-12-03

The smaller ROCm archive contained GPU libraries but no executable. Used HTTP Range reads against the official Windows ZIP to acquire just the CPU executable, shared libraries and license files. Authorized startup created Ollama's standard identity directory, kept weights in .cache/ollama/models and disabled cloud operation. Ollama reported CPU compute and no VRAM.

Pulled qwen2.5:0.5b Q4_K_M (397,821,319 bytes) in 106.15 seconds. The first actual extraction returned no quotes because the response schema allowed omitting the field. Made quotes required and included the schema in the prompt, then the genuine test passed. A full 41-category synthetic pass took 28.50196 seconds, found eight source-backed categories and rejected unsupported evidence for one category. This is an observed failed experiment followed by a limited success, not general accuracy. Model digest and Apache-2.0 license were recorded.

Added model digest to new job cache configuration and verified it before worker extraction. Added a parser subprocess deadline (120 seconds), job deadline (15 minutes), UTF-8 subprocess output and timeout-path test. OS memory isolation and robust malicious-file sandboxing remain incomplete.


## Labeled local-model experiment did not complete

Attempted the same three CUAD validation contracts with the CPU model. On the first contract, a response exhausted the 600-token output budget and produced incomplete JSON. No completed-document metrics were generated. Added a regression test and category-level validation_failed handling so malformed output does not erase the rest of a document run. Network/model availability failures still fail the job and use durable retries. See reports/errors/local-model-cuad-attempt.json.


## Phase 1 completion pass — actual new evidence

User explicitly authorized public GitHub creation/push. Created dansonofbass/dockument.ai, preserved history and identity and pushed main. Initial remote Verify run succeeded. Replaced active typography with self-hosted Ubuntu/Ubuntu Mono and real repository links.

Acquired/hash-verified all 510 original CUAD PDFs; alignment mapped 510/510 with one explicit Harpoon alias, zero missing/ambiguous/low-vocabulary-coverage records. Re-hashed the complete local corpus. Downloaded local optional Docling models and installed the actual layout stack. RapidOCR timed out; Tesseract plus ONNX Heron completed all nine native/scanned/mixed comparisons. Geometry and table data now retain real provenance; the 4×3 synthetic table recovered all 12 expected cells.

Started Docker Desktop and verified actual PostgreSQL migrations, queue concurrency, native integration and container upload/review/export. Initial Docker volume ownership broke upload; fixed image directory ownership without deleting data. A real child crash and four-claimer race verified one stale-lease replacement in an isolated database.

Baseline now covers the full 102-contract official held-out test. A complete three-contract Qwen labeled run measured presence F1 0.510204 with zero positive-span exact matches and 41 schema failures. Bounded short evidence excerpts traded completeness for output limits after the earlier malformed-JSON failure. Expanded Qwen evaluation runs category checkpoints and publishes only completed aggregates. Code formatting invalidated an earlier hash correctly; frozen source copies and additional output-schema/normalization hashes now make that boundary explicit.

Actual retrieval ablations compared fixed/structure × keyword/semantic/hybrid on three training-derived validation contracts. Semantic structure Recall@3 was highest at 0.424359, insufficient evidence to change the application's default. Evidence verification replay reduced model false positives but also recall; no one-number quality claim hides that trade-off.

Browser checks fixed tablet overflow, low-contrast small text, keyboard focus for the evaluation table, and stale completed status while starting a new job. Sixteen browser checks passed with real OCR/geometry and persisted review, plus deliberately intercepted failure tests. Date normalization is conservative and preserves raw evidence; ambiguous/multiple dates are unchanged. No entity alias or legal-semantic correctness is claimed.

Memory reached 96% (0.51 GiB free of 15.43 GiB) and disk 1.71 GiB free during concurrent verification. Removed a redundant failed Ollama distribution archive, preserving CPU executable, weights, corpus and checkpoints. Larger Qwen experiments must disclose actual progress and host limitations. Original journal entries above describe historical states, superseded by the acceptance ledger and latest artifacts.


Implementation commit 4257253 was pushed and both remote Verify jobs passed (run 46986147629). The rebuilt core Docker stack passed upload/worker/review/export again. A verification script initially counted historical immutable results as if they were all one run; filtering by job ID corrected that harness error without deleting results. Verification containers were stopped afterward to free RAM, preserving volumes.


Final genuine integration suite: 34 passed, six dependency deprecation warnings, 106.97 seconds. Qwen development completed 10 contracts/410 questions: presence F1 0.446541, zero positive exact match, 162 validation failures. AST-guarded checkpoint reuse applies only deterministic date normalization; 410 original model responses were reused with exact prompt/schema/retrieval/model/input guards. The final three-contract subset has F1 0.479167. Historical pre-normalization reports are archived. The ongoing local progressive process now runs 25 validation and then 50 held-out contracts; partial runs are never published as complete.


Reporting correction: earlier journal entries called all category validation failures schema failures. Re-reading saved outputs showed the final bounded model responses were valid JSON: zero JSON/schema failures, 43 evidence failures in the final three-contract subset and 162 in ten contracts. The scorer now separates these reasons, with a regression test. Presence/span scores did not change. A public-only contrast failure and segmented static RSC navigation fallback were also found by production-build tests; CSS specificity, plain-text MIME and materialized segment aliases address them.


Sites version 6 returned succeeded and four real hosted desktop/mobile browser checks passed, including public-only contrast and static segment navigation. Final full integration suite passed 35 tests in 111.37 seconds with six upstream warnings. A staged Git scanner invocation under the elevated identity failed to read the diff; no success was inferred from its empty report. Exported the exact staged tree and scanned 7.71 MB successfully with Gitleaks instead.


## V3 — 2026-12-03

Read the superseding prompt and preserved the repository/history, original dataset alignment, OCR/native pipeline and historical model artifacts. Stopped only the known project evaluation/server sessions. Qwen25 completed before the stop; held-out work stopped after nine category checkpoints. Identified ignored local language-model/embedding caches without deleting them or fabricating RAM savings.

Implemented online-only provider adapters, strict private/public credential separation, canonical root environment loading and hidden-input scrypt setup. Added durable owner sessions/throttles/CSRF, settings versions, model catalogs, benchmark/task/usage/audit/lease tables and migrations0002–0003. Implemented bounded budgeted benchmark units, controls, aggregate import/export and shared native CLI. Replaced static-only Next export with dynamic BFF/admin routes, public transient BYOK and separate review history. Preserved native document workers, adding online groups and sanitized usage. No active local language-model download/start route remains.

Verified API tests on SQLite and isolated PostgreSQL; both42 passed,3 optional skipped. Migrations/check on PostgreSQL pass. Native three-contract baseline completed18 tasks/123 questions with F1 .122449; metrics are custom and not compared to different frozen scopes. Browser22 passed,2 optional OCR skipped; screenshot inspection caught sidebar and checkbox layout issues, fixed and given regression assertions. Native parsing does not invent geometry. Frontend units2 passed, lint/TypeScript/build, Ruff and mypy pass.

Created Vercel dockument-ai in the existing Hobby account. Attached Neon Free to Production only, no paid upgrade. Applied production schema in memory through the integration credential and verified PostgreSQL/revision0003/15 tables. No local `.env` was uploaded; production provider/auth secrets remain manual owner configuration. Deployment Services and the public production alias work; real synthetic hosted PDF parsing returned200. Production private APIs return503 until secrets are configured. An automatic review rejected disabling project-wide deployment protection; that setting was left unchanged because the production alias already works. No bypass workaround was attempted.

Wrote current English/Persian administrator, BYOK, provider, benchmarking, environment, deployment/privacy/migration guides; preserved prior documentation under archive/pre-v3. No ChatGPT Sites tools or publishing calls occurred. Pending: owner keys for genuine online generation/model comparisons, and separate production hash/AUTH_SECRET for live admin verification. Phase 1 remains incomplete.

Implementation0e2986a pushed; GitHub Verify47012102179 passed both jobs. Git-linked Vercel deploymentC6hXtDSSc35bR3q6n2qxMSz6nN72 READY. Four real hosted desktop/mobile browser tests passed. Added one shared45-second discovery deadline across Gemini pagination; targeted provider/control regression tests pass. CLI-generated OIDC `.env.local` removed; root `.env` preserved.

## 2026-12-04 � public showcase separation
Inspected Next.js routes/proxy, FastAPI authorization/control plane, SQLAlchemy models, Alembic, tests, assets and Vercel Services configuration. Preserved parsers, OCR, providers, evaluations, private artifacts and root environment. Closed public engine routes at both proxy and backend. Legacy route pages redirect or return not found. Browser/build verification pending. GitHub profile confirms existing configured email and repository owner; commit author display name uses Danial Farahbakhshi without changing local Git configuration.

### Landing experience
Implemented responsive charcoal/red-orange product presentation, original SVG brand, self-hosted Ubuntu and Ubuntu Mono, accessible mobile navigation, evidence illustration and explicit intended offline architecture/release boundary. No deployment or inference executed.

### Deterministic demonstration
Added typed synthetic three-page software agreement, authored HTML coordinates (not inferred PDF geometry), predefined findings, stage reducer, source/result navigation, zoom/search, pause/replay/step, JSON/report downloads and append-only browser-session reviews. No provider calls. React quality guidance applied. Browser verification pending.

### Onboarding, documentation and evaluation
Added private onboarding records and additive migration 0005, origin validation, 16 KiB streaming bounds, durable atomic per-peer/email throttles, consent, honeypot, generic duplicate acknowledgement and production fail-closed requirements. Added 15 technical documentation topics plus privacy/terms and centralized typed preliminary performance configuration. Supplied 89.54/92.67 scores yield 3.13 percentage points and 3.50% relative improvement; matched artifact verification remains pending. TypeScript, frontend lint, existing 2 unit tests and targeted Ruff passed; migration upgrade executed on disposable SQLite. Production build/browser checks in progress.

## 2026-12-05 — showcase regression and production preparation

Added meaningful state/evidence/export/policy unit tests, boundary/onboarding/concurrency/storage/migration regression tests and a Playwright showcase suite at 1440, 1280, 768 and 390 px. Existing engine unit/integration tests explicitly use nonproduction local engine mode; old public-workspace browser test sources remain preserved as historical implementation references, while the default browser suite targets the replacement product.

SQLite and a disposable localhost PostgreSQL 17.7 container each passed 99 backend tests with 3 optional OCR/layout skips. The PostgreSQL harness uses a random test database/container and workspace temp directory; it never accesses the application database and removes its container. An initial elevated-run Windows temp-directory failure was corrected through isolation, then the suite passed. Additive migration round-trip preserves a synthetic pre-existing engine record. Ruff, mypy (31 files), frontend lint/typecheck, 8 units, secret scan and pip check passed. Credential-free production build passed with 34 generated routes/pages, including PNG Open Graph preview, sitemap and robots. No application dependency was added. Prettier was used ephemerally for formatting.

Browser verification initially exposed selector whitespace/Next route-alert ambiguity (fixed in tests), then an actual responsive progress element hidden from accessibility (fixed in UI). Screenshot review led to readable reflowed source pages on narrow screens, evidence autoscroll, stable screenshot framing and a hero animation pause control. The final full browser rerun is in progress. No inference or deployment was executed.

Final verification completed: **36/36 Playwright journeys passed in 1.3 minutes** on the final production build at all four requested widths. Desktop/mobile demo, landing and onboarding screenshots inspected; source text reflows and stage labels fit narrow screens. Both source and result panels scroll to selected evidence, and no public inference requests occur. All 28 screenshots regenerated. Final frontend lint/types/8 units and credential-free production build passed after final UI changes. Backend remains 99 passed/3 optional skips on SQLite and disposable PostgreSQL. Supplemental secret scan passed over 474 paths; diff whitespace check passed. The five-commit delivery is recorded in the final reply; no deployment or push was performed.

## 2026-12-05 — verified-only performance follow-up

Separated the 14% relative Presence F1 research target from validated measurements. Removed owner-reported unvalidated numbers from all public performance/evaluation copy; the current public state is verification pending. Added fail-closed score/provenance validation and calculated relative/percentage-point changes, independent of targets. Verified measurements render animated viewport-triggered counters, comparison bars and a large relative-change percentage; reduced-motion and screen-reader output preserve stable actual values. No score or report was invented to activate the presentation. Branding, palette and other product workflows are unchanged. Relevant checks are in progress. The existing final delivery commit will be amended without resetting its author, preserving five new commits. No push/deployment requested or performed.

Performance follow-up verification completed: **28 unit/component tests passed**, covering target isolation, score-derived deltas, invalid scores/provenance, regressions, publication gating, actual animation completion/cleanup and reduced-motion behavior. ESLint, strict TypeScript and credential-free production build passed. **44/44 Playwright journeys passed in 2.1 minutes** across all four widths, including public withholding of unvalidated scores and a clearly labelled in-memory synthetic verified-component fixture (never an application route). Public screenshots were refreshed; verified fixture screenshots remain ignored under runtime. Desktop/mobile pending and verified fixture layouts were visually inspected. Secret scan (477 paths) and diff whitespace checks passed. Backend code was unchanged; prior backend results remain historical rather than a new claim of rerunning that suite. The latest existing commit is amended with its original author identity and message, keeping exactly five commits; no push/deploy occurred.
