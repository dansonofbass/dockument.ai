# Local models

The verified default is `qwen2.5:0.5b` Q4_K_M, 494.03M parameters, served by Ollama 0.40.19 on CPU. Download size: 397,821,319 bytes. The retrieved model license is Apache-2.0. Larger 1.5B/7B models are future comparisons, not verified alternatives.

The initial 1.5B proposal was revised after inspecting free memory and completing a smaller real test. A first actual extraction returned no quote. Making the quotes field required and placing the schema explicitly in the prompt produced a passing integration test. Do not interpret that one synthetic success as general contract accuracy.

## Reproduce

Install official Ollama, then `ollama pull qwen2.5:0.5b`. Optional Windows CPU-only acquisition is in scripts/install_ollama_cpu.py; it retrieves selected official ZIP members over bounded HTTP ranges with CRC checks and records per-file hashes. It does not verify the whole archive digest. Ollama creates its standard identity key outside the workspace; model storage was directed into .cache/ollama/models and cloud use disabled during verification.

Set RUN_LOCAL_MODEL=1 and run the local integration test. Run scripts/local_model_smoke.py for the complete synthetic example. No provider automatically falls back to a paid service or to deterministic extraction.

## Measured scope

The synthetic 41-category pass took 28.50 seconds, returned eight source-backed categories and one category-level evidence validation failure. See reports/local-model-smoke.json. Exact digest: `a8b0c51577010a279d933d14c2a8ab4b268079d44c5c8830c0a93900f1827c67`. New jobs include the available model digest in their cache configuration and the worker rejects a digest mismatch before processing.

Model loading and sustained throughput were not separately benchmarked. Host free memory was approximately 1–2 GB during this experiment. No GPU inference or larger-model comparison is claimed.

## Current measured configuration

The provider bounds output to two verbatim excerpts of at most 280 characters each, temperature 0, num_ctx 2048, num_predict 256 and four CPU threads. This avoids unbounded clause JSON but truncates legal coverage. The three-contract CUAD model smoke completed with presence F1 0.510204, positive exact match 0 and 41 category validation failures. See EVALUATION.md.
