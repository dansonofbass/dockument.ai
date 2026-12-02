# ADR 0012: Verified PostgreSQL durable leases

Status: accepted and verified within the disclosed local scope, 2026-12-03.

## Decision and evidence

PostgreSQL 17.7 is the shared durable queue and persistence store; SQLite remains a development fallback. Claims use compare-and-set and UUID fencing. Results and completed state commit together; reviews append instead of replacing machine outputs.

## Alternatives and trade-offs

A real process exited after claiming. Four concurrent recovery claimers produced exactly one replacement lease after deliberately aging the old lease. Actual Docker HTTP upload/worker/review/export passed. Redis/Celery would add a service before measured contention warrants it. Local filesystem storage still prevents multi-host scaling.

## Implementation and verification

`apps/api/app/db.py; apps/api/app/workers.py; scripts/verify_postgres_recovery.py; reports/docker-verification.json`. Follow docs/TESTING.md and the linked reports. Real OCR/model tests are opt-in and use local dependencies; ordinary CI cannot prove their runtime behavior.

## Operational consequences

No mandatory paid service. Models and documents remain local, ignored by Git. CPU/RAM limits and parser deadlines constrain concurrency. Revisit after a broader measured failure or a requirement for multi-user/distributed operation; preserve evidence and change configuration hashes when behavior changes.
