> V3: current runtime uses online providers, isolated BYOK and private administrator sessions. Any local language-model experiments below are historical. Current commands: [Quickstart](QUICKSTART.md), [Benchmarks](MULTI_MODEL_BENCHMARKING.md), [Status](PROJECT_STATUS.md).

# Technical interview guide

This guide describes the implemented initial system and its explicit gaps. Consult PROJECT_STATUS.md for final check counts.

## 1. Why two PDF parsers?

pypdf is the fast native-text route; actual Docling ONNX/Tesseract supplies OCR and real layout. Nine synthetic native/scanned/mixed comparisons completed. Native pypdf took 0.033 seconds versus 41.21 seconds explicit Docling on the same native fixture.

## 2. Why not OCR every PDF?

OCR adds CPU cost and recognition errors to already readable text. The router checks per-page text density first; its current 40-character heuristic needs richer validation.

## 3. How does OCR affect accuracy?

Scanned and mixed synthetic PDFs genuinely passed OCR, quote and offset checks. We have not measured character error rate across a broad scanned-contract corpus. Recognition errors can still corrupt names, dates and evidence.

## 4. How is structure represented?

Canonical pages include ordered blocks, Unicode offsets, OCR flags, real dimensions, optional table data and provenance boxes with their coordinate origin. pypdf leaves boxes absent; Docling supplies actual boxes. Table-cell accuracy remains unbenchmarked.

## 5. What does a source offset mean?

A zero-based Python Unicode character position in the reconstructed text of one page. It is neither a PDF byte offset nor a screen coordinate.

## 6. What if evidence spans pages?

The verifier joins page text with a source index map and returns real per-page spans. Retrieval chunks remain page-local, so model discovery of cross-page clauses is a known gap.

## 7. Why local inference?

The user's constraints require offline operation after setup and no mandatory paid API. The cost shifts to local RAM, CPU and operations.

## 8. Which model was chosen?

Qwen2.5:0.5b Q4_K_M on Ollama 0.40.19 CPU, about 398 MB downloaded, Apache-2.0. The three-contract CUAD validation run had presence F1 0.479167, positive span token F1 0.113673, zero positive exact match and 43 evidence-validation failures. It remains experimental.

## 9. Why not fine-tune immediately?

The serving stack is verified, but weak legal/span results are not a stable foundation for fine-tuning. Establish retrieval and extraction error attribution first.

## 10. Why structured output?

ModelAnswer accepts only a bounded quote list and Pydantic validates it. Business code does not parse arbitrary prose or execute model-provided tools.

## 11. Why candidate retrieval?

Three short ranked passages bound model input and make category-specific extraction feasible. Candidate misses can lower recall even with a good model.

## 12. How does chunk size matter?

Small chunks lose context; large chunks consume context budget and mix unrelated provisions. The current 1400-character/180-overlap policy is an initial setting, not an evaluated optimum.

## 13. How are hallucinations rejected?

Each quote is searched against this document's normalized text with a mapping back to original offsets. Missing quotes become validation failures, not invented page references.

## 14. What does not_found mean?

No supported extraction was found by that configured method. It is not a legal conclusion that the contract lacks an obligation.

## 15. Why is schema validation insufficient?

A syntactically valid string can be fabricated or irrelevant. Quote verification checks existence; human review must still assess relevance.

## 16. What is precision?

For clause presence, TP/(TP+FP): how many predicted positive categories actually have labels. Smoke precision was 0.5 on three validation documents.

## 17. What is recall?

TP/(TP+FN): how many labeled positive categories were detected. The baseline smoke recall around 0.06977 exposes substantial omissions.

## 18. What is F1?

The harmonic mean of precision and recall. Presence F1 is not token-span F1; the smoke report records both separately.

## 19. How are multiple answers scored?

Custom symmetric best matching averages predicted-to-gold and gold-to-predicted token F1. This is disclosed as custom scoring rather than official CUAD equivalence.

## 20. How is data leakage prevented?

Validation derives only from official training documents using a stable title hash. All questions for one contract keep the same split; held-out labels are not inference context.

## 21. Which categories are difficult?

Clause excerpts can exist in the source but answer the wrong legal category. The three-contract model run had zero positive-span exact matches. Per-category reports disclose FP/FN; tiny-category counts do not establish robust category rankings.

## 22. What did evaluation change?

The 600-token model response truncated JSON. We bounded output to two excerpts of 280 characters and retained category-level validation failures. Evidence replay reduced false positives from 55 to 30 while lowering presence F1: source checking has a recall trade-off.

## 23. Retrieval failure or extraction failure?

First test whether gold spans overlap retrieved candidates, then score extraction conditional on candidate coverage. That decomposition is planned; current smoke measures baseline outputs only.

## 24. Which performance claims are supported?

Baseline full test: 102 contracts/4182 questions, presence F1 0.292814, positive token F1 0.076319. Qwen smoke: three validation contracts and 532.57 seconds summed category processing. Nine parser runs and real recovery are recorded. No p95 SLA or GPU speed is claimed.

## 25. Why FastAPI?

Pydantic schemas provide validation and generated OpenAPI with a small API surface. CPU-heavy work remains in the separate worker.

## 26. Why PostgreSQL?

PostgreSQL 17.7 was genuinely exercised with migration/no-drift, API persistence, worker processing and review/export. SQLite remains a convenient development fallback; JSON canonical payloads are intentionally not fully normalized span tables.

## 27. Why a background worker?

PDF and model processing can exceed request lifetimes. POST process returns a durable job immediately and the browser polls real state.

## 28. Why a DB-backed queue?

It avoids a mandatory Redis service while preserving retry and crash state. It adds lease and fencing logic that needs careful concurrency tests.

## 29. How do retries work?

Transient failures requeue with exponential backoff and a maximum of three attempts. Invalid input and cancellation are terminal; users can explicitly retry failed/cancelled jobs.

## 30. How is idempotency enforced?

A unique cache key combines input checksum, configuration, schema hash and versioned pipeline constants. Duplicate requests return the existing job.

## 31. What happens after a worker crash?

A real child claimed a PostgreSQL job then exited with code 7. We deliberately aged the lease; four concurrent claimers produced exactly one replacement claim with attempts=2. UUID fencing prevents revoked workers from committing. This is recovery correctness, not throughput.

## 32. How is cache invalidated?

Job keys include input checksum, registry, model digest, parser/prompt versions and hashes of parsing/extraction/retrieval/provider/schema/normalization source. Evaluation checkpoints similarly freeze configuration; changed hashes invalidate cached categories. Formatting changes can conservatively invalidate too.

## 33. How would one million documents change the design?

Measure backlog and per-document resource envelopes, add quotas, private object storage and bounded worker capacity, then split bottlenecks. Tenant isolation must precede shared processing.

## 34. How would invoices be added?

Use canonical pages as input, but define separate typed invoice results, line items and arithmetic validators. Do not reuse contract categories as fake invoice support.

## 35. How would forms be added?

Add key-value relations, geometric provenance and form-specific scoring through the disabled processor interface. Use license-cleared synthetic fixtures first.

## 36. When introduce object storage?

When multi-host workers, retention, durability or storage scale justify it. LocalStorage already implements a small Storage protocol, but no S3 adapter is claimed.

## 37. When separate services?

When independent resource scaling, fault isolation or team ownership has a measured benefit. Modular boundaries make that possible without requiring it now.

## 38. How support organizations?

Add authenticated principals, tenant-scoped foreign keys/storage paths and authorization on every query. A shared API_TOKEN is not an organization permission system.

## 39. How support several model servers?

Implement the InferenceProvider protocol and bound concurrency per serving resource. Provider output still passes the same evidence verifier.

## 40. How handle prompt injection?

Document text is untrusted source, not a system message. The model has no tools and can only return quotes. This reduces consequences but is not a proof that semantic extraction cannot be manipulated.

## 41. How handle malicious uploads?

Check PDF signature, size, encryption and page count; store UUID filenames. Current parsers lack a hard subprocess timeout and robust hostile-file sandbox, so trusted local use is the supported boundary.

## 42. How are private files protected?

They remain in local filesystem storage and DB, with restricted origins and optional bearer auth. Encryption at rest, backups and OS-level access are operator responsibilities.

## 43. Why not expose Ollama publicly?

An unprotected inference server can leak data and consume host resources. Only explicit local hostnames are accepted by the adapter.

## 44. What licensing risks exist?

Original source and synthetic fixtures are MIT. CUAD annotation CC BY 4.0 is separate from contract rights. Qwen 0.5B is Apache-2.0; layout model manifests record Apache/CDLA notices. Ubuntu uses UFL. psycopg is LGPL. No weights or original contracts are committed; FUNSD stays disabled.

## 45. How is human review stored?

Each correction creates a new human_reviews row. Original machine values remain unchanged, and exports distinguish both layers.

## 46. Why sanitize CSV?

Spreadsheet applications may execute cells beginning with =, +, -, or @. Export prefixes dangerous text with an apostrophe while CSV writer handles quoting.

## 47. What failed in implementation?

Real failures included empty quotes from an optional schema field, truncated model JSON, RapidOCR timeout, Docker named-volume ownership upload failure, tablet navigation overflow, contrast failures and keyboard-inaccessible table scrolling. Each fix has a concrete check, not just a claim.

## 48. What tests are real?

The latest full real stack test passed 35 tests with six dependency warnings. PostgreSQL, local model, real scans/mixed conversion and worker tests are genuine. Checkpoint orchestration and browser error-state tests use controlled inputs and are labeled accordingly.

## 49. What does the public sample prove?

It demonstrates actual precomputed baseline evidence on a synthetic contract. It does not perform live inference or establish performance on private contracts.

## 50. What is the hardest remaining challenge?

Reliable category-specific legal extraction remains the hardest gap: all 41 categories have experimental routing, but evidence-backed excerpts have weak exact match. Larger resumable runs, conservative normalization and broad document validation are required before claiming Phase 1 complete.

## Project explanation: 30 seconds

dockument.ai turns contract PDFs into reviewable category records while keeping the source quote and page. The working local flow uses FastAPI, a durable worker, native parsing and deterministic extraction. Humans can correct results without overwriting machine output. Real native/scanned OCR, PostgreSQL/Docker and three-/ten-contract Qwen runs passed execution checks. Model legal/span quality remains experimental.

## Two-minute explanation

Start with the trust problem: a value without source context is difficult to review. Explain PDF validation, the canonical page model, bounded retrieval and evidence verification. Describe immutable results and separate review history. Finish with measured baseline/model scores, actual evidence rejection, and the remaining 25-/50-contract model experiments. Do not imply the 41-category registry proves all-category extraction quality.

## Five-minute architecture walkthrough

Use docs/diagrams.md. Spend one minute each on browser/API, storage/database, leased worker, parsing/extraction, and review/evaluation. Show a real source offset and explain why geometry is null when unavailable.

## Ten-minute technical demo

Open landing and labeled sample (two minutes). Upload the synthetic PDF and choose baseline (two minutes). Inspect a governing-law result and navigate to the PDF (two minutes). Edit, export and show immutable machine output (two minutes). Show a failed model-unavailable job and measured evaluation limitations (two minutes).

## System design walkthrough

Ask about document volume, privacy, acceptable latency and tenant boundaries. Estimate only after measuring one document. Discuss isolation, queue capacity, inference memory, object storage and tenant authorization before proposing distributed infrastructure.

## Resume statements supported by this implementation

- Implemented a local PDF upload-to-review-to-export workflow using FastAPI, SQLAlchemy and a separate durable worker.
- Built source-indexed quotation verification and append-only review history with JSON and sanitized CSV exports.
- Integrated the official CUAD v1 taxonomy and training/test archive and evaluated the full 102-contract official test baseline and disclosed three-/ten-contract local-model validation profiles.

State the actual subset and fixture scope: full baseline test, small labeled model validation, synthetic OCR and hosted sample are verified. Do not claim production legal accuracy, full model test or broad scanned-contract accuracy.

## Study order

schemas.py → parsing.py → retrieval.py → extraction.py → workers.py → db.py → main.py → review.tsx → evaluation/scripts/resumable.py. Then read security, known limitations, ADRs and the actual saved reports.
