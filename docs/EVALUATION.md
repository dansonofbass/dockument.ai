# V3 migration note

The methodology and Qwen results below are historical. Local language inference is retired. The 25-contract Qwen validation completed with presence F1 0.428941; the held-out run stopped after nine category checkpoints and has no complete summary. New online runs are not verified without keys. Use [multi-model benchmarking](MULTI_MODEL_BENCHMARKING.md) for current execution. No archived local-model command is current startup guidance.

# Reproducible evaluation

`evaluation/scripts/resumable.py` runs profiles smoke=3, development=10, extended=25, heldout=50 and full-test=102. Development documents are a deterministic training-only title-hash split. Held-out labels are joined only after predictions are checkpointed. Inference gets contract text and the category registry, never answers. The official 408/102 split remains intact. Annotation and original PDF mapping is 510/510 (`data/manifests/cuad-alignment.json`).

Set `PYTHONPATH=apps/api`, then run `.venv/Scripts/python evaluation/scripts/resumable.py --provider baseline --profile full-test`. Replace provider with ollama for genuine local inference. Each category is atomically checkpointed under ignored `.cache/evaluation-checkpoints`. A failed/interrupted run reuses compatible completed categories. Configuration hashes include input archive, category registry, prompt/provider, extraction/retrieval code, output schema, normalization code, model digest and chunking. New runs keep a frozen source copy beside ignored checkpoints. Older reports retain their originally recorded configuration (before the output-schema/normalization hash additions); do not silently reuse them as the new pipeline. Source formatting changes also invalidate a hash. Never transplant incompatible caches. Reports disclose the completed document count and `complete` flag; the public dashboard publishes only complete aggregates.

## Actual findings

Full baseline official test: 102 contracts, 4,182 category questions. Presence precision 0.889796, recall 0.175241, F1 0.292814; 27 false positives, 1,026 false negatives, 218 true positives. Positive-span exact match 0.015273 and token F1 0.076319. Only 11 categories have baseline rules; 30 explicitly return unsupported. Unsupported categories remain in the denominator. Negative-heavy overall exact match is not the headline score.

Qwen2.5:0.5b CPU validation smoke: 3 contracts, 123 questions, presence precision 0.433962, recall 0.534884, F1 0.479167, positive-span exact match 0 and token F1 0.113673. There were 43 category evidence-validation failures. Valid raw quotes passed source verification at 0.395349. Sum of category processing durations was 532.57 seconds (not an isolated wall-clock benchmark). It is experimental, and excerpt correctness is distinct from legal field correctness. Larger Qwen runs are separately tracked and must not be called complete before their report says so.

The same raw model outputs, before evidence rejection, yielded precision 0.427083, recall 0.953488, F1 0.589928 with 55 false positives versus 30 after verification. Verification reduces unsupported predictions, but its lower presence F1 shows the precision/recall trade-off. This replay ablation does not require new model calls. Failed JSON outputs cannot contribute raw quotes to that denominator.

## Retrieval study

`evaluation/scripts/retrieval_compare.py` measured keyword, MiniLM semantic and hybrid retrieval with fixed/structure chunks on three training-derived validation contracts. Structure+semantic Recall@3 was 0.424359; structure+keyword 0.354293; structure+hybrid 0.364132. Fixed+keyword was 0.355605. See the full precision@3, MRR and query timings in `reports/retrieval-comparison.json`. This small study does not justify replacing the default keyword pipeline. ONNX MiniLM is an optional local experiment, not a hidden remote dependency.

## Meaning and limitations

Presence precision is TP/(TP+FP); recall is TP/(TP+FN); F1 is their harmonic mean. Positive-span scoring symmetrically matches predicted and annotated spans by tokens. Exact match compares raw span sets. These are custom metrics, not the official CUAD scorer. Source verification proves text exists, not that it answers the category. There is no semantic legal-accuracy or normalized-date gold benchmark. PDF OCR quality is separately evaluated on synthetic fixtures, while CUAD scoring uses official text; do not attribute these scores to OCR. Model-heldout 50/102, category tuning and broad scanned-contract performance remain unfinished until actual reports exist.

## Date-value canonicalization study

`evaluation/scripts/normalization_compare.py` reuses the final baseline full-test checkpoints. It transforms official raw date answer spans with the conservative normalizer and separately counts the references that become unambiguous ISO dates. Agreement Date: 47 eligible questions of 93 positives, 14 exact normalized-set matches; Effective Date: 28 of 70, 2 matches; Expiration Date: 12 of 78, 0 matches. See reports/normalization-evaluation.json. This is an eligible-subset comparison against mechanically canonicalized spans, not independently annotated normalized legal values or a general date accuracy score. It exposes weak extraction rather than disguising it with successful unit tests.

## Ten-contract local-model comparison and checkpoint provenance

The completed training-derived validation development profile contains 10 contracts and 410 category questions. Baseline presence F1 is 0.182927; Qwen is 0.446541 (precision 0.410405, recall 0.489655, 102 FP, 74 FN, 71 TP). Qwen positive token F1 is 0.135656 and positive exact match remains zero. There are 162 category validation failures; source acceptance among valid raw quotes is 0.397415. The summed recorded category durations are 3161.75 seconds, including reused checkpoints, not a new wall-clock inference measurement.

The final deterministic date normalization was applied to the existing model responses only after exact guards proved the provider/prompt, model digest, output schema, retrieval, registry and input data unchanged. Extraction AST equivalence is required after removing only the expected normalization call. `evaluation/scripts/reuse_inference.py` and reports/evaluation-reuse.json record all 410 reused category responses. This is explicit postprocessing replay, not 410 new model calls. Historical pre-normalization aggregates remain in reports/evaluations/archive. The current 3-contract profile is the first three outputs of this same guarded run; it has presence F1 0.479167 and 43 evidence-validation failures.

The continuing command is `evaluation/scripts/progressive.py --provider ollama --profiles smoke development extended heldout` with PYTHONPATH=apps/api. It reuses compatible checkpoints and performs new inference for the additional 25-validation and 50-heldout scopes. The full 102-contract local-model test is not queued automatically on this constrained host. Partial reports stay local/repository evidence and are excluded from the public dashboard until complete. No unattended publishing or Git push occurs.

## Source-byte reproducibility

Configuration hashes use exact local bytes, so LF/CRLF formatting can conservatively invalidate a cache without changing behavior. reports/evaluation-source-provenance.json verifies all final pipeline modules and registry match implementation commit 4257253 after newline normalization and records both local and Git LF hashes. A fresh checkout can recreate the recorded newline form to reproduce the exact configuration identity. This distinction does not alter recorded predictions or scores.

## Validation metric correction

Earlier reports used the field schema_failure_count for all validation_failed categories, conflating valid JSON with unsupported source quotes. Reports with metric_schema presence-span-v2/validation-reasons-v1 now separate JSON/schema failures, category validation failures, evidence failures and rejected-quote counts. The final three- and ten-contract model profiles have **zero JSON/schema failures**; their 43 and 162 failed categories are evidence failures. The ten-contract run rejected 373 raw quotations in total, including partial rejections in otherwise found categories. Presence/span scores are unchanged. Historical archived reports retain the old field and must be interpreted with this correction. Re-scoring reused saved model outputs and made no new inference calls.

## Evidence denominator audit

The legacy evidence_verification_rate is the final acceptance rate: accepted deduplicated values divided by generated quotes. Its rejection count includes duplicate discards, not only unsupported source quotations. Ten contracts generated 619 quotes, 570 distinct; 246 distinct values were accepted. There were 49 duplicates and 324 unsupported distinct quotes. Pure distinct-quote source verification is therefore 246/570 = 0.431579, while the reported generated-quote acceptance is 246/619 = 0.397415. reports/evidence-accounting.json provides both denominators for three and ten contracts. Do not describe the legacy rate as a calibrated correctness probability or all 373 discards as unsupported quotations.
