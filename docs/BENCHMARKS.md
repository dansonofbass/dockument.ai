# Measured results

See [evaluation](EVALUATION.md), [pipeline](PIPELINE.md) and the machine-readable `reports/` artifacts. Baseline full-test covers 102 official held-out contracts; Qwen smoke covers three training-derived validation contracts. They answer different scope questions and should be compared only on matching profiles. Five complete baseline profiles and the complete Qwen smoke profile are available in the dashboard.

The host is Windows 11, Intel Core Ultra 5 135U, 15.43 GiB total RAM, CPU inference, often around 1 GiB free during verification. OCR and inference were measured under variable competing load. No GPU, throughput SLA, p95 latency, broad OCR accuracy or larger-model benchmark is claimed. Qwen's three-document category durations sum to about 28 minutes; 50–102 fresh contracts imply many hours on this CPU, and actual resumable progress must be reported separately from extrapolation.

The parser comparison uses original synthetic two-page native, scanned and mixed fixtures, not confidential contracts. Timings include conversion startup. PostgreSQL recovery is a correctness experiment, not queue throughput. Keep these distinctions when explaining performance in an interview.
