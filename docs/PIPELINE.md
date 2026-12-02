# Document pipeline

Upload validation accepts 1–100 page, unencrypted PDFs up to 20 MiB. UUID paths and SHA-256 deduplication precede a durable job. `apps/api/app/parsing.py` uses pypdf for native text; any page below 40 non-whitespace characters routes the whole document through optional Docling. This heuristic can misclassify sparse native pages. A user can override the parser.

Docling 2.156.0 uses local ONNX Heron layout, TableFormer and Tesseract CLI English OCR. Remote services and external plugins are disabled. Real page sizes, text blocks, labels, Unicode offsets, table data and provenance boxes retain the parser's coordinate origin. pypdf has no fabricated boxes. Cross-page quotation verification returns a separate real offset span per page. A quotation spanning multiple blocks may have no single containing box; the viewer still navigates to its page.

## Why and alternatives

pypdf avoids the cost of OCR for native contracts. Always running Docling gave richer layout but cost 41.21 seconds on the native synthetic fixture versus 0.033 seconds for pypdf. RapidOCR ONNX was tried but repeatedly exceeded the 110-second conversion budget on the scanned fixture under this host's CPU load. Tesseract succeeded. Neither result establishes general engine superiority. Small-region orientation warnings occurred before successful English OCR.

## Measured verification

`reports/parser-comparison.json` contains all nine actual runs: native/scanned/mixed × pypdf/Docling/auto. Auto native used pypdf (0.0179 s); auto scanned used Docling/Tesseract (35.96 s); auto mixed used it too (37.20 s), with OCR only on page 2. Explicit scanned Docling took 50.89 s and produced 21 real geometry blocks. Native-only parsing of the scanned fixture correctly produced no text and warned; it is not OCR.

Reproduce with `scripts/build_scan_fixtures.py`, `scripts/acquire_layout_models.py`, and `scripts/verify_parsers.py`. Install the optional layout dependencies and Tesseract first. `RUN_LAYOUT=1` enables real scanned/mixed integration tests. `RUN_LAYOUT_E2E=1` enables browser upload→OCR→geometry navigation. These consume actual local models, not mocks.

## Bounds and scaling

Conversion has a 110-second internal budget and a 120-second subprocess deadline. Jobs have a 15-minute deadline. There is no OS memory sandbox; use the trusted, local single-user boundary. Larger contracts may exceed these limits. Scale with bounded independent workers and measured CPU/RAM queues before increasing concurrency. Phase 2 can reuse this canonical representation; form-specific key/value links remain disabled.

## Table fixture verification

A genuine Docling conversion recovered the original synthetic ruled table as 4 rows ? 3 columns with all 12 expected cell texts, in 53.49 seconds under load. See reports/table-verification.json and test_real_synthetic_table. This establishes this fixture, not broad table accuracy.
