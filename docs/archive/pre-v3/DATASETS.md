# Datasets

The official upstream data.zip contains CUADv1.json (510 documents), train_separate_questions.json (408 documents) and test.json (102 documents). Training repeats contexts across separate question paragraphs. Evaluation groups by document and category. A SHA-256 title rule selects validation only from training. The adapter checks answer offsets. All 510 original PDFs have been acquired, checked against official Git/LFS hashes and aligned to annotation titles. The manifest has zero missing/ambiguous/low-coverage records and one explicit Harpoon filename alias. Evaluation still uses official annotated text, not reconstructed PDF pages; native vocabulary coverage is an alignment sanity check, not exact offset equivalence.

## Implementation

`datasets/scripts/acquire.py`

## Reproduce and verify

Run acquisition, inspect data/manifests/cuad.json and coverage-training.json, and run evaluation smoke. No held-out test labels are used for development.

## Trade-off and next decision

Read the related ADR and `docs/PROJECT_STATUS.md` before changing supported behavior. Adapter existence is separate from verified runtime compatibility. Changes to parsing, schema, prompts or extraction require cache-version changes and a new saved evaluation run.

## Acquisition and rights

Run datasets/scripts/acquire_pdfs.py after annotations, then datasets/scripts/align_pdfs.py. Existing manifests pin the source revision for later acquisition. Manifests contain portable relative paths, source URLs, lengths and SHA-256. The complete local 510-PDF re-hash test passes; CI skips it because source documents are intentionally not committed. CUAD annotation CC BY 4.0 does not clear all underlying contract rights. Keep PDFs/text under ignored data/raw and do not redistribute raw predictions.

The original corpus ranges from 1 to 154 pages. Seven PDFs exceed the supported 100-page API upload limit; alignment success does not imply all files fit the processing budget.
