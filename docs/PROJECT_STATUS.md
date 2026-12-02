# Phase 1 acceptance ledger — 2026-12-03

**Phase 1 remains incomplete.** Real OCR, PostgreSQL/Docker, local Qwen inference, all original CUAD PDFs and baseline held-out evaluation are now verified. All 41 categories have schema and experimental model routing; quality across them is not established. Larger local-model evaluations, entity normalization and broader document robustness still need work. No forms or invoices are supported.

## Verified checklist

- [x] Local-first modular monolith, free local inference, default loopback binding, original branding/dark palette, self-hosted Ubuntu and Ubuntu Mono.
- [x] Public GitHub: https://github.com/dansonofbass/dockument.ai ; existing history and identity preserved. Implementation commit bea0772 passed both remote Verify jobs: https://github.com/dansonofbass/dockument.ai/actions/runs/46992839730 . Documentation-only follow-ups are recorded separately.
- [x] Public synthetic demo: https://dockument-ai-contracts.elegantninja256.chatgpt.site . Live upload and inference are disabled in the hosted build. Publication provenance is recorded in `reports/site-publication.json`; an external browser received landing 200, found the real GitHub link and zero upload inputs on the hosted documents page. Earlier execution-environment 403 probes are historical.
- [x] All 510 original CUAD PDFs acquired and hash-verified; 510/510 annotation titles mapped, no missing/ambiguous/low-coverage records. One explicit Harpoon filename alias. Official 408/102 split preserved. One duplicate text pair remains entirely within training. Manifests are public; PDFs/text/weights are ignored.
- [x] Native pypdf, real Docling ONNX layout and real Tesseract English OCR on native, scanned and mixed two-page synthetic PDFs. Nine parser comparisons, real page dimensions, offsets, block geometry and table representation. OCR of arbitrary real scanned contracts and complex tables is not established by these fixtures.
- [x] Immutable extraction outputs, source quote checks with Unicode/whitespace mapping, real cross-page offsets, append-only review, JSON and sanitized CSV, deletion/cleanup.
- [x] PostgreSQL 17.7 migrations and no-drift check, real container upload→worker→review→export. A real crashed worker lease was recovered by one of four concurrent claimers. Durable retries/cancel/fencing tested.
- [x] Genuine local Qwen2.5:0.5b Q4_K_M, Ollama 0.40.19 CPU. No remote fallback. Structured JSON and evidence validation reject invalid output per category.
- [x] Complete baseline runs at 3/10/25/50/102 contracts. Complete Qwen profiles at 3 and 10; 25 validation and 50 held-out are continuing sequentially. Retrieval fixed/structure × keyword/semantic/hybrid measured on three training-derived validation contracts. Evidence verification replay ablation recorded.
- [x] Actual browser native and scanned PDF workflows, persisted review/export, original canvas and real block highlight on desktop/mobile. Sixteen browser checks passed. Five-width navigation defect fixed. Automated accessibility contrast defects fixed; axe checks passed on five primary routes at desktop/mobile widths.
- [x] English/Persian guides, ADRs, Phase 2 reuse design, CI and deployment configuration. Current truth is this ledger and fresh artifacts; the journal intentionally retains failed historical experiments.

## Evidence and results

| Scope | Actual result | Evidence |
| --- | --- | --- |
| PostgreSQL + real model + real OCR pytest | 35 passed, 6 dependency warnings | `docs/TESTING.md`, integration tests |
| Full baseline held-out | 102 contracts, 4,182 questions, presence F1 0.292814 | `reports/evaluations/runs/baseline-full-test-structure/summary.json` |
| Qwen validation smoke | 3 contracts, 123 questions, presence F1 0.479167, 43 evidence-validation failures | `reports/evaluations/runs/ollama-smoke-structure/summary.json` |
| Native/scanned/mixed parser comparison | All nine runs complete; native-only scanned text empty as expected | `reports/parser-comparison.json` |
| Real PG crash recovery | Exit 7, lease aged, one replacement claimant | `reports/postgres-recovery.json` |
| Container end-to-end | Upload, 41 result rows, review and export passed | `reports/docker-verification.json` |
| Retrieval study | Best observed Recall@3 0.424359 on 3 validation contracts | `reports/retrieval-comparison.json` |

## Outstanding acceptance work

- [ ] Complete remaining 25/50 Qwen runs and full official model test where practical; preserve checkpoints and disclose every incomplete profile. The completed ten-contract run has presence F1 0.446541, positive exact match 0 and 162 validation failures; quality remains experimental.
- [x] Conservative date normalization with tests: one valid English/ISO date becomes ISO; ambiguous/multiple dates stay unchanged. Entity alias normalization remains unimplemented.
- [ ] Establish reliable category-specific extraction beyond evidence-backed excerpts. The deterministic baseline supports 11/41; the model path attempts 41/41 experimentally and still rejects unsupported evidence and has weak semantic/span quality.
- [ ] Broad original scanned contracts, complex tables, rotated pages and hostile-file memory isolation. Current parser deadlines do not enforce an OS memory ceiling.
- [ ] Multi-user authentication/authorization, tenant isolation, distributed storage and hardened public API deployment. These are outside the supported local single-user boundary.

A lack of broad model quality is a correctness limitation, not permission to invent benchmark success. The current CPU and limited free RAM make larger experiments slow; the resumable runner avoids losing completed work. Phase 2 remains disabled pending completion and user review of Phase 1.

## Remote browser verification

The existing Browser smoke workflow also completed successfully on implementation commit bea0772: https://github.com/dansonofbass/dockument.ai/actions/runs/46993204418 . It starts actual HTTP API/worker/static frontend in CI. Optional OCR/model assets are absent there; the local 35-test and 16-browser runs separately verify those genuine integrations. See reports/ci-verification.json for returned commit/status provenance.

## Hosted version 6 verification

Four production browser checks passed against the actual public Site on desktop/mobile, covering five-route automated accessibility, working client navigation with no missing segment payloads, no upload inputs and zero private API traffic. The corresponding local public-build checks also passed four tests. The full genuine PostgreSQL/model/OCR suite passed 35 tests with six upstream warnings in 111.37 seconds.
