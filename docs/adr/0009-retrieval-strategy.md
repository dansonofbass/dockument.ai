# ADR 0009: Keyword default with measured optional semantic study

Status: accepted and verified within the disclosed local scope, 2026-12-03.

## Decision and evidence

Keep paragraph/structure chunks and BM25-like keyword retrieval as the application default. An optional local ONNX MiniLM int8 encoder compares semantic and hybrid retrieval offline. No remote embeddings.

## Alternatives and trade-offs

Three validation contracts gave structure+semantic Recall@3 0.424359 versus structure+keyword 0.354293. Structure+hybrid was 0.364132, so hybrid was not automatically superior. The small study cannot establish a production default; query timing excludes acquisition/index costs. Fixed/structure alternatives and MRR are recorded.

## Implementation and verification

`apps/api/app/retrieval.py; apps/api/app/semantic.py; evaluation/scripts/retrieval_compare.py; reports/retrieval-comparison.json`. Follow docs/TESTING.md and the linked reports. Real OCR/model tests are opt-in and use local dependencies; ordinary CI cannot prove their runtime behavior.

## Operational consequences

No mandatory paid service. Models and documents remain local, ignored by Git. CPU/RAM limits and parser deadlines constrain concurrency. Revisit after a broader measured failure or a requirement for multi-user/distributed operation; preserve evidence and change configuration hashes when behavior changes.
