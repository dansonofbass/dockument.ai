# ADR 0013: Frozen configurations and resumable category checkpoints

Status: accepted and verified within the disclosed local scope, 2026-12-03.

## Decision and evidence

Preserve official test labels for scoring only. Derive validation by deterministic title hash from training. Checkpoint every category atomically by model, input, registry, extraction/retrieval/prompt/schema/normalization hashes. Report completeness and category metrics; publish aggregates only.

## Alternatives and trade-offs

Baseline full test is 102 contracts/4182 questions, presence F1 0.292814, positive token F1 0.076319. Qwen smoke is three validation contracts and is not a full benchmark. Evidence replay reduced false positives 55 to 30 but reduced presence F1. Raw evidence existence does not establish legal correctness. Use matching profiles for comparisons.

## Implementation and verification

`evaluation/scripts/resumable.py; evaluation/scripts/retrieval_compare.py; docs/EVALUATION.md`. Follow docs/TESTING.md and the linked reports. Real OCR/model tests are opt-in and use local dependencies; ordinary CI cannot prove their runtime behavior.

## Operational consequences

No mandatory paid service. Models and documents remain local, ignored by Git. CPU/RAM limits and parser deadlines constrain concurrency. Revisit after a broader measured failure or a requirement for multi-user/distributed operation; preserve evidence and change configuration hashes when behavior changes.
