# Datasets

The official upstream data.zip contains CUADv1.json (510 documents), train_separate_questions.json (408 documents) and test.json (102 documents). Training repeats contexts across separate question paragraphs. Evaluation groups by document and category. A SHA-256 title rule selects validation only from training. The adapter checks answer offsets. Underlying PDFs have not been acquired or mapped; current evaluation uses official annotated text, not reconstructed PDF pages.

## Implementation

`datasets/scripts/acquire.py`

## Reproduce and verify

Run acquisition, inspect data/manifests/cuad.json and coverage-training.json, and run evaluation smoke. No held-out test labels are used for development.

## Trade-off and next decision

Read the related ADR and `docs/PROJECT_STATUS.md` before changing supported behavior. Adapter existence is separate from verified runtime compatibility. Changes to parsing, schema, prompts or extraction require cache-version changes and a new saved evaluation run.
