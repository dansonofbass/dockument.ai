# ADR 0001: Local execution

Status: accepted for the initial implementation; unverified integrations remain conditional.

## Context and problem

Keep private documents on the host; no paid external API dependency.

## Options considered

Local execution; Remote managed APIs.

## Decision and rationale

Local execution. Privacy and zero mandatory API charges.

## Advantages

Privacy and zero mandatory API charges.

## Disadvantages

CPU latency and memory constraints.

## Cost implications

No mandatory paid service is introduced. Local hardware, storage and electricity still have costs.

## Performance implications

Do not assume a speedup without measurement. See the saved smoke run and current limitations; unsupported comparisons have no reported numbers.

## Security implications

Keep processing bound to localhost, treat document text as untrusted and preserve the explicit single-user boundary. No automatic remote fallback.

## Revisit when

A real acceptance test fails, measured quality is insufficient, resource usage exceeds host capacity or multi-user deployment is required. Update this record with measured evidence rather than replacing limitations with claims.

## Implementation

`apps/api/app/providers.py`. See `docs/PROJECT_STATUS.md` for verified behavior and `docs/TESTING.md` for reproduction.
