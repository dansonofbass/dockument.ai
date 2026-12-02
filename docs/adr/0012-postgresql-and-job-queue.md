# ADR 0012: SQLAlchemy queue with CAS leases; SQLite native fallback

Status: accepted for the initial implementation; unverified integrations remain conditional.

## Context and problem

Jobs must survive worker restarts without Redis.

## Options considered

SQLAlchemy queue with CAS leases; SQLite native fallback; Redis/Celery / in-process task list.

## Decision and rationale

SQLAlchemy queue with CAS leases; SQLite native fallback. Durable state and fenced transactions.

## Advantages

Durable state and fenced transactions.

## Disadvantages

PostgreSQL concurrency and container flow still unverified.

## Cost implications

No mandatory paid service is introduced. Local hardware, storage and electricity still have costs.

## Performance implications

Do not assume a speedup without measurement. See the saved smoke run and current limitations; unsupported comparisons have no reported numbers.

## Security implications

Keep processing bound to localhost, treat document text as untrusted and preserve the explicit single-user boundary. No automatic remote fallback.

## Revisit when

A real acceptance test fails, measured quality is insufficient, resource usage exceeds host capacity or multi-user deployment is required. Update this record with measured evidence rather than replacing limitations with claims.

## Implementation

`apps/api/app/workers.py`. See `docs/PROJECT_STATUS.md` for verified behavior and `docs/TESTING.md` for reproduction.
