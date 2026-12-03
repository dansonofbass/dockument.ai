> V3: current runtime uses online providers, isolated BYOK and private administrator sessions. Any local language-model experiments below are historical. Current commands: [Quickstart](QUICKSTART.md), [Benchmarks](MULTI_MODEL_BENCHMARKING.md), [Status](PROJECT_STATUS.md).

# Scaling deliberately

Scale from one worker only after measuring CPU, memory, job backlog and model serving limits. The initial CAS claim prevents double claims, but real PostgreSQL four-claimer recovery has passed, while sustained throughput and higher-concurrency stress remain unmeasured. A parser subprocess deadline and 15-minute job deadline are implemented; hard OS memory isolation is still required for untrusted documents. Move filesystem storage behind the Storage protocol to private object storage, add tenant authorization before shared use, and separate inference capacity from HTTP capacity. A million-document system needs measured partitions, quotas, retention and observability, not an immediate microservices rewrite.

## Implementation

`apps/api/app/storage.py`

## Reproduce and verify

Use an isolated PostgreSQL test database for concurrent claims and lease-fencing fault injection before increasing worker count.

## Trade-off and next decision

Read the related ADR and `docs/PROJECT_STATUS.md` before changing supported behavior. Adapter existence is separate from verified runtime compatibility. Changes to parsing, schema, prompts or extraction require cache-version changes and a new saved evaluation run.
