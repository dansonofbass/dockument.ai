# ADR 0015: Shared canonical schema and disabled domain protocols

Status: accepted for the initial implementation; unverified integrations remain conditional.

## Context and problem

Forms and invoices need distinct result structures.

## Options considered

Shared canonical schema and disabled domain protocols; Pretend generic contract fields cover all types.

## Decision and rationale

Shared canonical schema and disabled domain protocols. Avoid unsupported product claims.

## Advantages

Avoid unsupported product claims.

## Disadvantages

Interfaces need revisiting when real tasks are implemented.

## Cost implications

No mandatory paid service is introduced. Local hardware, storage and electricity still have costs.

## Performance implications

Do not assume a speedup without measurement. See the saved smoke run and current limitations; unsupported comparisons have no reported numbers.

## Security implications

Keep processing bound to localhost, treat document text as untrusted and preserve the explicit single-user boundary. No automatic remote fallback.

## Revisit when

A real acceptance test fails, measured quality is insufficient, resource usage exceeds host capacity or multi-user deployment is required. Update this record with measured evidence rather than replacing limitations with claims.

## Implementation

`apps/api/app/domains/extensions.py`. See `docs/PROJECT_STATUS.md` for verified behavior and `docs/TESTING.md` for reproduction.
