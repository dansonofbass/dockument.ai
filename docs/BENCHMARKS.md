# Measured baseline

See reports/evaluations/latest.json for the actual run configuration, sample size, duration and scores. The first smoke run returned presence precision 0.5, recall 0.06977, F1 0.12245, positive span token F1 0.03357 and positive exact match 0.0. These poor results illustrate baseline limitations. Three documents cannot justify P95/P99 or production throughput claims. No comparative model or parser benchmark is complete.

## Implementation

`reports/evaluations/latest.json`

## Reproduce and verify

Re-run smoke using the pinned dataset manifest and compare saved raw predictions. Do not tune against official test labels.

## Trade-off and next decision

Read the related ADR and `docs/PROJECT_STATUS.md` before changing supported behavior. Adapter existence is separate from verified runtime compatibility. Changes to parsing, schema, prompts or extraction require cache-version changes and a new saved evaluation run.
