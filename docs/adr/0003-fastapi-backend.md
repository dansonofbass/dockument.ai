# ADR 0003: FastAPI and Pydantic

Status: accepted for the initial implementation; unverified integrations remain conditional.

## Context and problem

Typed API schemas should serve both validation and OpenAPI.

## Options considered

FastAPI and Pydantic; Django / Flask.

## Decision and rationale

FastAPI and Pydantic. Schema validation and generated API docs.

## Advantages

Schema validation and generated API docs.

## Disadvantages

Python parsing still consumes CPU outside async I/O.

## Cost implications

No mandatory paid service is introduced. Local hardware, storage and electricity still have costs.

## Performance implications

Do not assume a speedup without measurement. See the saved smoke run and current limitations; unsupported comparisons have no reported numbers.

## Security implications

Keep processing bound to localhost, treat document text as untrusted and preserve the explicit single-user boundary. No automatic remote fallback.

## Revisit when

A real acceptance test fails, measured quality is insufficient, resource usage exceeds host capacity or multi-user deployment is required. Update this record with measured evidence rather than replacing limitations with claims.

## Implementation

`apps/api/app/main.py`. See `docs/PROJECT_STATUS.md` for verified behavior and `docs/TESTING.md` for reproduction.
