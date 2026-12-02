# ADR 0008: Verified Qwen2.5 0.5B CPU via Ollama

Status: accepted and verified within the disclosed local scope, 2026-12-03.

## Decision and evidence

Use Qwen2.5:0.5b Q4_K_M on Ollama 0.40.19 CPU, 397,821,319 bytes, Apache-2.0. Larger 1.5B/7B models were not verified on this memory-constrained host. No paid or cloud fallback. Temperature 0, context 2048, output 256 tokens, four threads, two quotes bounded at 280 characters.

## Alternatives and trade-offs

The 600-token output attempt exhausted its budget with malformed JSON. Bounded excerpts allowed a complete three-contract labeled run, but it still had 43 category evidence-validation failures, zero positive-span exact match and presence F1 0.479167. Quotes are experimental evidence candidates, not reliable legal conclusions. Hash/model-digest keyed checkpoints preserve interrupted work.

## Implementation and verification

`apps/api/app/providers.py; apps/api/app/schemas.py; reports/evaluations/runs/ollama-smoke-structure/summary.json`. Follow docs/TESTING.md and the linked reports. Real OCR/model tests are opt-in and use local dependencies; ordinary CI cannot prove their runtime behavior.

## Operational consequences

No mandatory paid service. Models and documents remain local, ignored by Git. CPU/RAM limits and parser deadlines constrain concurrency. Revisit after a broader measured failure or a requirement for multi-user/distributed operation; preserve evidence and change configuration hashes when behavior changes.
