# ADR 0006: Sparse text heuristic

Status: accepted for the initial implementation; unverified integrations remain conditional.

## Context and problem

OCR should run only when justified by page inspection.

## Options considered

Sparse text heuristic; Always OCR / manual only.

## Decision and rationale

Sparse text heuristic. Low setup complexity.

## Advantages

Low setup complexity.

## Disadvantages

40-character threshold is not calibrated; image-only and complex pages need richer signals.

## Cost implications

No mandatory paid service is introduced. Local hardware, storage and electricity still have costs.

## Performance implications

Do not assume a speedup without measurement. See the saved smoke run and current limitations; unsupported comparisons have no reported numbers.

## Security implications

Keep processing bound to localhost, treat document text as untrusted and preserve the explicit single-user boundary. No automatic remote fallback.

## Revisit when

A real acceptance test fails, measured quality is insufficient, resource usage exceeds host capacity or multi-user deployment is required. Update this record with measured evidence rather than replacing limitations with claims.

## Implementation

`apps/api/app/parsing.py`. See `docs/PROJECT_STATUS.md` for verified behavior and `docs/TESTING.md` for reproduction.
