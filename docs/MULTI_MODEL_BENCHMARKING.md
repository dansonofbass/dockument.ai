# Durable multi-model benchmarking

Profiles: original synthetic fixture (1), smoke (3 training-derived validation), development (10 validation), extended (25 validation), heldout (50 official test), full-test (102 official test). Official CUAD has 408 training and 102 test documents. The existing stable training-title hash defines validation; test documents never enter it. All 510 PDF alignments are preserved. Native runs read authorized ignored local annotations; hosted builds contain only synthetic input, never CUAD PDFs/annotations. Hosted owners can import bounded aggregate-only reports. Imported runs cannot execute or be merged silently into a current ranking.

Choose baseline or exact discovered online models, categories, strategy, retrieval, context/output limits, temperature, group size and budgets. Consent is required for online runs. The immutable configuration includes dataset and category-registry hashes, document IDs, prompt version and settings version. Metrics are comparable within that shared run; different splits, scope, pipeline or partial completion must remain separate. Historical Qwen reports are historical and are not V3 online measurements.

One durable task represents a model × contract × category group. A CAS lease plus global administrator-generation lease prevents duplicate unit completion; stale claims recover after expiry. Request/token budgets reserve conservative retry bounds before HTTP. Pause, resume, cancellation and failed-task retry preserve completed checkpoints. Closing the browser stops orchestration, not stored progress. Cancellation cannot un-send a request; usage is recorded even when its task result is fenced out. Budgets can be adjusted while a nonterminal run is paused; changes are audited and cannot go below already reserved usage. Extraction configuration stays frozen. The local CLI uses exactly the same engine and database:

```powershell
.venv/Scripts/python scripts/online_benchmark.py configuration.json --max-units 1 --output runtime/aggregate.json
.venv/Scripts/python scripts/online_benchmark.py --resume RUN_UUID --max-units 10
```

Configuration JSON follows `BenchmarkCreate` in `apps/api/app/benchmarks.py`; no credentials are allowed in it. Run Alembic migrations first. CLI reports actual counts, stops at its unit bound, and pauses remaining work. A provider key, explicit exact-model free review and consent are necessary for genuine online execution.

Presence precision/recall/F1, positive token overlap and exact text match are custom metrics, not the official CUAD scorer. Source-ID resolution checks disclosed canonical IDs and exact offsets; source existence does not prove category semantics. Semantic correctness remains unmeasured without human annotation. Latency p95 requires 20 units and p99 100; insufficient samples return unavailable. JSON/schema errors, evidence failures, quota failures and transport failures are distinct conditions. Legacy Qwen “schema failures” are corrected in preserved reports to validation-reason counts.

Aggregate import requires strict `AggregateImport`: source, split, 64-hex dataset SHA256, pipeline, reported state, contracts and per-model numeric aggregate metrics. Unknown fields/raw predictions are forbidden. It is owner-authenticated with CSRF and records an audit event. Do not import invented metrics.
