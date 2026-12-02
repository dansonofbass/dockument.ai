# Technical interview guide

This guide describes the implemented initial system and its explicit gaps. Consult PROJECT_STATUS.md for final check counts.

## 1. Why two PDF parsers?

pypdf is a small native-text baseline; optional Docling targets structure and OCR. Only pypdf has runtime verification here. Compare quality and latency before selecting layout parsing by default.

## 2. Why not OCR every PDF?

OCR adds CPU cost and recognition errors to already readable text. The router checks per-page text density first; its current 40-character heuristic needs richer validation.

## 3. How does OCR affect accuracy?

Wrong characters alter dates, names and matching. Real scan evaluation is still open, so this project reports no OCR accuracy number.

## 4. How is structure represented?

CanonicalDocument holds pages, ordered blocks, offsets and parser metadata. Full table and geometry preservation remains incomplete, and absent coordinates are null.

## 5. What does a source offset mean?

A zero-based Python Unicode character position in the reconstructed text of one page. It is neither a PDF byte offset nor a screen coordinate.

## 6. What if evidence spans pages?

The verifier joins page text with a source index map and returns real per-page spans. Retrieval chunks remain page-local, so model discovery of cross-page clauses is a known gap.

## 7. Why local inference?

The user's constraints require offline operation after setup and no mandatory paid API. The cost shifts to local RAM, CPU and operations.

## 8. Which model was chosen?

Qwen2.5 0.5B Q4_K_M is the verified CPU smoke model, served through Ollama 0.40.19. The synthetic full pass took 28.50 seconds; general labeled model accuracy remains unmeasured.

## 9. Why not fine-tune immediately?

A weak baseline and unverified serving stack are not a stable foundation for training. Establish retrieval and extraction error attribution first.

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

The current baseline does not support 30 of 41 registry categories. Category-specific model difficulty cannot be claimed without a model evaluation.

## 22. What did evaluation change?

It exposed low recall and the official CSV/question capitalization mismatch. It supports keeping explicit unsupported states and prioritizing real model evaluation.

## 23. Retrieval failure or extraction failure?

First test whether gold spans overlap retrieved candidates, then score extraction conditional on candidate coverage. That decomposition is planned; current smoke measures baseline outputs only.

## 24. Which performance claims are supported?

Actual sample parse duration and small evaluation duration are recorded. There is no justified P99, GPU utilization, sustained throughput or model latency measurement.

## 25. Why FastAPI?

Pydantic schemas provide validation and generated OpenAPI with a small API surface. CPU-heavy work remains in the separate worker.

## 26. Why PostgreSQL?

It is the production-oriented durable store with transactions and concurrent update support. SQLite is the verified zero-service native fallback; PostgreSQL runtime acceptance remains open.

## 27. Why a background worker?

PDF and model processing can exceed request lifetimes. POST process returns a durable job immediately and the browser polls real state.

## 28. Why a DB-backed queue?

It avoids a mandatory Redis service while preserving retry and crash state. It adds lease and fencing logic that needs careful concurrency tests.

## 29. How do retries work?

Transient failures requeue with exponential backoff and a maximum of three attempts. Invalid input and cancellation are terminal; users can explicitly retry failed/cancelled jobs.

## 30. How is idempotency enforced?

A unique cache key combines input checksum, configuration, schema hash and versioned pipeline constants. Duplicate requests return the existing job.

## 31. What happens after a worker crash?

The job lease expires; a later claim recovers or fails it according to attempt count. Fenced completion prevents an old token from writing after revocation.

## 32. How is cache invalidated?

Pipeline, parser, chunking, retrieval, prompt and registry versions participate in the hash. New jobs also record the installed model digest; the worker rejects a mismatch before extraction.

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

CUAD annotations are CC BY 4.0, but underlying contracts have separate rights. Fonts, model weights and optional Docling transitive dependencies require their own notices and checks.

## 45. How is human review stored?

Each correction creates a new human_reviews row. Original machine values remain unchanged, and exports distinguish both layers.

## 46. Why sanitize CSV?

Spreadsheet applications may execute cells beginning with =, +, -, or @. Export prefixes dangerous text with an apostrophe while CSV writer handles quoting.

## 47. What failed in implementation?

A synthetic PDF test was nondeterministic, a category join was case-sensitive, and browser assertions raced navigation. These were observed failures and fixed; no failed model experiment is invented.

## 48. What tests are real?

PDF generation, SQLite transactions, worker execution and browser upload/review/export run real code. The genuine local-model test passed when explicitly enabled; ordinary CI skips it. Mocks are not model proof.

## 49. What does the public sample prove?

It demonstrates actual precomputed baseline evidence on a synthetic contract. It does not perform live inference or establish performance on private contracts.

## 50. What is the hardest remaining challenge?

Completing genuine local model/OCR acceptance under hardware limits, then improving recall without weakening evidence or leaking test labels. The status ledger keeps those gaps visible.

## Project explanation: 30 seconds

dockument.ai turns contract PDFs into reviewable category records while keeping the source quote and page. The working local flow uses FastAPI, a durable worker, native parsing and deterministic extraction. Humans can correct results without overwriting machine output. A small CPU model smoke passed; OCR and real PostgreSQL acceptance remain unfinished.

## Two-minute explanation

Start with the trust problem: a value without source context is difficult to review. Explain PDF validation, the canonical page model, bounded retrieval and evidence verification. Describe immutable results and separate review history. Finish with the actual poor baseline scores and the next required genuine model/OCR experiments. Do not imply the 41-category registry proves all-category extraction quality.

## Five-minute architecture walkthrough

Use docs/diagrams.md. Spend one minute each on browser/API, storage/database, leased worker, parsing/extraction, and review/evaluation. Show a real source offset and explain why geometry is null when unavailable.

## Ten-minute technical demo

Open landing and labeled sample (two minutes). Upload the synthetic PDF and choose baseline (two minutes). Inspect a governing-law result and navigate to the PDF (two minutes). Edit, export and show immutable machine output (two minutes). Show a failed model-unavailable job and measured evaluation limitations (two minutes).

## System design walkthrough

Ask about document volume, privacy, acceptable latency and tenant boundaries. Estimate only after measuring one document. Discuss isolation, queue capacity, inference memory, object storage and tenant authorization before proposing distributed infrastructure.

## Resume statements supported by this implementation

- Implemented a local PDF upload-to-review-to-export workflow using FastAPI, SQLAlchemy and a separate durable worker.
- Built source-indexed quotation verification and append-only review history with JSON and sanitized CSV exports.
- Integrated the official CUAD v1 taxonomy and training/test archive and measured a disclosed three-document validation baseline.

Do not claim production accuracy, labeled labeled model benchmarks, OCR acceptance or successful public deployment without corresponding evidence.

## Study order

schemas.py → parsing.py → retrieval.py → extraction.py → workers.py → db.py → main.py → review.tsx → evaluation/scripts/run.py. Then read security, known limitations, ADRs and the actual saved reports.
