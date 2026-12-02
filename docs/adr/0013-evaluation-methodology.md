# ADR 0013: Training-derived document validation and positive span scoring

Status: accepted for the initial implementation; unverified integrations remain conditional.

## Context and problem

Broad negative categories can inflate apparent accuracy.

## Options considered

Training-derived document validation and positive span scoring; Clause random split / held-out tuning.

## Decision and rationale

Training-derived document validation and positive span scoring. Reproducible honest baseline with saved predictions.

## Advantages

Reproducible honest baseline with saved predictions.

## Disadvantages

Three contracts only; custom scorer is not official CUAD evaluation.

## Cost implications

No mandatory paid service is introduced. Local hardware, storage and electricity still have costs.

## Performance implications

Do not assume a speedup without measurement. See the saved smoke run and current limitations; unsupported comparisons have no reported numbers.

## Security implications

Keep processing bound to localhost, treat document text as untrusted and preserve the explicit single-user boundary. No automatic remote fallback.

## Revisit when

A real acceptance test fails, measured quality is insufficient, resource usage exceeds host capacity or multi-user deployment is required. Update this record with measured evidence rather than replacing limitations with claims.

## Implementation

`evaluation/scripts/run.py`. See `docs/PROJECT_STATUS.md` for verified behavior and `docs/TESTING.md` for reproduction.
