# ADR 0005: Native fast path, real Docling layout

Status: accepted and verified within the disclosed local scope, 2026-12-03.

## Decision and evidence

Native pypdf is the default for adequate text. Docling 2.156.0 with ONNX Heron/TableFormer preserves real provenance and table structure when layout is requested or a page is sparse. On the synthetic native fixture pypdf took 0.033 seconds versus 41.21 seconds for explicit Docling; native-only scanned parsing yielded zero text.

## Alternatives and trade-offs

Always Docling, always OCR, and native-only parsing were considered. Fast native text avoids startup cost; full layout remains optional. Nine genuine comparisons are in reports/parser-comparison.json. Complex tables and broad scanned contracts still require evaluation.

## Implementation and verification

`apps/api/app/parsing.py; scripts/verify_parsers.py; apps/api/tests/test_real_layout.py`. Follow docs/TESTING.md and the linked reports. Real OCR/model tests are opt-in and use local dependencies; ordinary CI cannot prove their runtime behavior.

## Operational consequences

No mandatory paid service. Models and documents remain local, ignored by Git. CPU/RAM limits and parser deadlines constrain concurrency. Revisit after a broader measured failure or a requirement for multi-user/distributed operation; preserve evidence and change configuration hashes when behavior changes.
