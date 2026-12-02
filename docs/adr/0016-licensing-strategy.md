# ADR 0016: MIT original code; separate attribution and inventories

Status: accepted for the initial implementation; unverified integrations remain conditional.

## Context and problem

Code, documents, annotations and model weights have different rights.

## Options considered

MIT original code; separate attribution and inventories; Assume all public assets are unrestricted.

## Decision and rationale

MIT original code; separate attribution and inventories. Explicit source and rights boundaries.

## Advantages

Explicit source and rights boundaries.

## Disadvantages

Optional layout transitive/model license audit is incomplete.

## Cost implications

No mandatory paid service is introduced. Local hardware, storage and electricity still have costs.

## Performance implications

Do not assume a speedup without measurement. See the saved smoke run and current limitations; unsupported comparisons have no reported numbers.

## Security implications

Keep processing bound to localhost, treat document text as untrusted and preserve the explicit single-user boundary. No automatic remote fallback.

## Revisit when

A real acceptance test fails, measured quality is insufficient, resource usage exceeds host capacity or multi-user deployment is required. Update this record with measured evidence rather than replacing limitations with claims.

## Implementation

`docs/LICENSES.md`. See `docs/PROJECT_STATUS.md` for verified behavior and `docs/TESTING.md` for reproduction.
