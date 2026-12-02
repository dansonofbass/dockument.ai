# Known limitations

See [the acceptance ledger](PROJECT_STATUS.md) for current evidence. The historical journal records failures that have since been repaired.

- Baseline supports 11 categories; 30 are explicitly unsupported. Experimental Ollama attempts all 41, but short excerpts are not reliable normalized legal answers. The three-contract Qwen run had zero positive-span exact matches and 43 evidence-validation failures.
- Qwen 10/25/50/full-test runs are incomplete until their saved reports declare completion. Never generalize the smoke metrics to all CUAD.
- Native/scanned/mixed OCR is real and verified on synthetic fixtures. The 40-character heuristic is not calibrated; complex/rotated/bad scans and table-cell accuracy need broader testing. Tesseract emits orientation warnings on some small regions. RapidOCR exceeded the budget on this host.
- Normalization collapses Unicode/whitespace and converts one unambiguous English/ISO date. Ambiguous or multiple dates stay unchanged. Entity aliases are not inferred. Human edits remain separate.
- Canonical geometry is real only when the parser provides it. Cross-block evidence may have no single box. Native pypdf provides no box and PDF.js draws the original page, not a fabricated highlight.
- Local trusted single-user deployment only. Optional bearer token is not tenant authorization. Parser subprocess deadlines do not bound memory or sandbox native libraries. Do not expose the private API publicly.
- Core Docker image excludes optional large layout dependencies and model weights. Core container flow and full native OCR/model flow are separately verified; a full layout-enabled container has not been verified.
- Fixed/structure × semantic/hybrid comparisons are a small offline study; the application still defaults to keyword retrieval. Query timings exclude index/model acquisition costs.
- JSON projections avoid excessive early relational fragmentation but limit SQL analytics of pages/spans. Local filesystem storage is not distributed.
- No GPU inference, throughput SLA, confidence calibration, legal-advice claim, FUNSD processing or invoice extraction.

## Original corpus versus upload limits

The 510 aligned original PDFs range from 1 to 154 pages; seven exceed the API?s deliberately retained 100-page upload limit. Dataset alignment reads the corpus independently, while CUAD evaluation uses official annotated text. Neither is a claim that every original PDF can be uploaded/processed within the local API budget.
