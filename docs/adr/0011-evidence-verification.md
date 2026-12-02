# ADR 0011: Source-indexed Unicode and whitespace verification

Status: accepted for the initial implementation; unverified integrations remain conditional.

## Context and problem

Models can invent plausible evidence.

## Options considered

Source-indexed Unicode and whitespace verification; Trust model page numbers / fuzzy arbitrary matching.

## Decision and rationale

Source-indexed Unicode and whitespace verification. Real offsets and explicit rejection.

## Advantages

Real offsets and explicit rejection.

## Disadvantages

Same-document matching cannot prove legal entailment.

## Cost implications

No mandatory paid service is introduced. Local hardware, storage and electricity still have costs.

## Performance implications

Do not assume a speedup without measurement. See the saved smoke run and current limitations; unsupported comparisons have no reported numbers.

## Security implications

Keep processing bound to localhost, treat document text as untrusted and preserve the explicit single-user boundary. No automatic remote fallback.

## Revisit when

A real acceptance test fails, measured quality is insufficient, resource usage exceeds host capacity or multi-user deployment is required. Update this record with measured evidence rather than replacing limitations with claims.

## Implementation

`apps/api/app/extraction.py`. See `docs/PROJECT_STATUS.md` for verified behavior and `docs/TESTING.md` for reproduction.
