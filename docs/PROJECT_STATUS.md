# Current acceptance ledger â€” 2026-12-04

The quality update is deployed. Genuine production Qwen inference with exact spans, browser review and export passed. On the matched three-contract subset, Presence F1 is 73.42% and positive token F1 is 47.16%. Strict offline Recall@5 is 75.23% on 25 training-derived validation contracts. See the [quality report](PHASE1_QUALITY.md).

All four original three-contract baselines are complete. Improved Qwen and OpenRouter runs completed 123 questions; improved GPT-OSS and Gemini runs remain partial or unavailable. The ten-contract expansion is paused at 163 of 410 questions, and daily quota subsequently blocked further work. The online 25-contract run was not started. Valid checkpoints are retained. Paired verification on 21 focused questions did not improve scores and remains disabled by default.

Both private PDFs were reprocessed and compared locally; historical reports remain unchanged. Cleanup removed 485,680,476 logical file bytes from retired project caches. OCR/shared assets, datasets, credentials, contracts and historical benchmarks were preserved. Vercel/Neon architecture, Ubuntu typography, accessible buttons and the frozen ChatGPT Site remain unchanged.

Validation passed 61 backend tests with 3 optional skips, 30 browser journeys with 2 optional OCR skips, 2 frontend units, lint, types, build and secret scanning. Live signed-in production administrator verification remains pending because authorized access was unavailable. No credentials changed and authentication remains enforced. Phase 1 is not fully accepted; forms and invoices remain disabled.

## Showcase redesign — 2026-12-04
Public inference is being retired. Default API policy now blocks all engine/control-plane paths; production cannot opt out. Local engine compatibility requires SHOWCASE_ONLY=false and existing authorization. Offline distribution remains unpublished; current provider adapters are preserved. No deployment performed. Checks pending.
