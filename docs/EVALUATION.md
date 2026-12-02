# Reproducible evaluation

`evaluation/scripts/resumable.py` runs profiles smoke=3, development=10, extended=25, heldout=50 and full-test=102. Development documents are a deterministic training-only title-hash split. Held-out labels are joined only after predictions are checkpointed. Inference gets contract text and the category registry, never answers. The official 408/102 split remains intact. Annotation and original PDF mapping is 510/510 (`data/manifests/cuad-alignment.json`).

Set `PYTHONPATH=apps/api`, then run `.venv/Scripts/python evaluation/scripts/resumable.py --provider baseline --profile full-test`. Replace provider with ollama for genuine local inference. Each category is atomically checkpointed under ignored `.cache/evaluation-checkpoints`. A failed/interrupted run reuses compatible completed categories. Configuration hashes include input archive, category registry, prompt/provider, extraction and retrieval code, model digest and chunking. Source formatting changes also invalidate a hash. Never transplant incompatible caches. Reports disclose the completed document count and `complete` flag; the public dashboard publishes only complete aggregates.

## Actual findings

Full baseline official test: 102 contracts, 4,182 category questions. Presence precision 0.889796, recall 0.175241, F1 0.292814; 27 false positives, 1,026 false negatives, 218 true positives. Positive-span exact match 0.015273 and token F1 0.076319. Only 11 categories have baseline rules; 30 explicitly return unsupported. Unsupported categories remain in the denominator. Negative-heavy overall exact match is not the headline score.

Qwen2.5:0.5b CPU validation smoke: 3 contracts, 123 questions, presence precision 0.454545, recall 0.581395, F1 0.510204, positive-span exact match 0 and token F1 0.122126. There were 41 category schema failures. Valid raw quotes passed source verification at 0.404624. Sum of category processing durations was 1,696.48 seconds (not an isolated wall-clock benchmark). It is experimental, and excerpt correctness is distinct from legal field correctness. Larger Qwen runs are separately tracked and must not be called complete before their report says so.

The same raw model outputs, before evidence rejection, yielded precision 0.427083, recall 0.953488, F1 0.589928 with 55 false positives versus 30 after verification. Verification reduces unsupported predictions, but its lower presence F1 shows the precision/recall trade-off. This replay ablation does not require new model calls. Failed JSON outputs cannot contribute raw quotes to that denominator.

## Retrieval study

`evaluation/scripts/retrieval_compare.py` measured keyword, MiniLM semantic and hybrid retrieval with fixed/structure chunks on three training-derived validation contracts. Structure+semantic Recall@3 was 0.424359; structure+keyword 0.354293; structure+hybrid 0.364132. Fixed+keyword was 0.355605. See the full precision@3, MRR and query timings in `reports/retrieval-comparison.json`. This small study does not justify replacing the default keyword pipeline. ONNX MiniLM is an optional local experiment, not a hidden remote dependency.

## Meaning and limitations

Presence precision is TP/(TP+FP); recall is TP/(TP+FN); F1 is their harmonic mean. Positive-span scoring symmetrically matches predicted and annotated spans by tokens. Exact match compares raw span sets. These are custom metrics, not the official CUAD scorer. Source verification proves text exists, not that it answers the category. There is no semantic legal-accuracy or normalized-date gold benchmark. PDF OCR quality is separately evaluated on synthetic fixtures, while CUAD scoring uses official text; do not attribute these scores to OCR. Model-heldout 50/102, category tuning and broad scanned-contract performance remain unfinished until actual reports exist.
