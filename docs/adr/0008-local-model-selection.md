# ADR 0008: Propose Qwen2.5 1.5B via Ollama

Status: accepted for the initial implementation; unverified integrations remain conditional.

## Context and problem

Host has 16 GB RAM but approximately 1 GB free.

## Options considered

Propose Qwen2.5 1.5B via Ollama; Larger 7B / proprietary API.

## Decision and rationale

Propose Qwen2.5 1.5B via Ollama. Small Apache-2.0 model candidate and JSON schema support.

## Advantages

Small Apache-2.0 model candidate and JSON schema support.

## Disadvantages

Not executed; selection must be validated after freeing RAM.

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


## Revised after actual experiment

Selected qwen2.5:0.5b Q4_K_M for the verified small-memory CPU path. Ollama 0.40.19 completed a synthetic 41-category run in 28.50 seconds, with eight source-backed categories and one evidence validation failure. The 1.5B model remains a future comparison. Exact digest and license are recorded in reports/local-model-smoke.json and local-model-metadata.json. This supersedes the initial unexecuted proposal above; no labeled model benchmark is claimed.
