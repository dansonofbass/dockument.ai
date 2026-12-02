# Evaluation methodology

Smoke evaluates three validation contracts and all 41 categories. Positive-only span metrics avoid inflated accuracy from absent labels. Presence precision/recall are separate from symmetric multi-span token F1. This scorer is custom, not the official CUAD benchmark scorer. Unsupported baseline fields count as empty predictions. Raw predictions and references stay local and ignored by Git. No model, semantic retrieval or parser comparison has been measured.

## Implementation

`evaluation/scripts/run.py`

## Reproduce and verify

Run --profile smoke, inspect reports/evaluations/latest.json and latest.csv. Development defaults to 30 validation documents. Official held-out scoring is unfinished.

## Trade-off and next decision

Read the related ADR and `docs/PROJECT_STATUS.md` before changing supported behavior. Adapter existence is separate from verified runtime compatibility. Changes to parsing, schema, prompts or extraction require cache-version changes and a new saved evaluation run.
