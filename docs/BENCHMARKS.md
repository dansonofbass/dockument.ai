> V3: current runtime uses online providers, isolated BYOK and private administrator sessions. Any local language-model experiments below are historical. Current commands: [Quickstart](QUICKSTART.md), [Benchmarks](MULTI_MODEL_BENCHMARKING.md), [Status](PROJECT_STATUS.md).

# Measured results

See [evaluation](EVALUATION.md), [pipeline](PIPELINE.md) and the machine-readable `reports/` artifacts. Baseline full-test covers 102 official held-out contracts; Qwen covers completed three- and ten-contract training-derived validation profiles. They answer different scope questions and should be compared only on matching profiles. Five complete baseline profiles and the complete Qwen three- and ten-contract profiles are available in the dashboard.

The host is Windows 11, Intel Core Ultra 5 135U, 15.43 GiB total RAM, CPU inference, often around 1 GiB free during verification. OCR and inference were measured under variable competing load. No GPU, throughput SLA, p95 latency, broad OCR accuracy or larger-model benchmark is claimed. Qwen's ten-document recorded category durations sum to about 52.7 minutes; 50–102 fresh contracts imply many hours on this CPU, and actual resumable progress must be reported separately from extrapolation.

The parser comparison uses original synthetic two-page native, scanned and mixed fixtures, not confidential contracts. Timings include conversion startup. PostgreSQL recovery is a correctness experiment, not queue throughput. Keep these distinctions when explaining performance in an interview.
