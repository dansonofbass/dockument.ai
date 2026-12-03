# Quality optimization update —2026-12-03

See [Phase1 quality](PHASE1_QUALITY.md). Gemini frozen baseline and matching Qwen baseline completed; exact-anchor/hybrid Qwen smoke improved to73.42%presenceF1/47.16%positiveTokenF1. Larger online validation, private reprocessing and release verification are in progress; free-quota/provider failures are preserved. Historical115private files remain byte-identical. Phase1 is not marked complete.

# Current acceptance ledger — 2026-12-03

The eligibility fix, public recovery workflow and dedicated durable owner document workspace are implemented. All three configured providers authenticated and generated real structured source-backed outputs. The two owner-supplied PDFs were evaluated privately with all three providers; no source, predictions or private comparison metrics are published here.

The small labeled development benchmark completed on Groq/OpenRouter; Gemini paused after two of three contracts on repeated temporary service failures. Its checkpoints and partial scores are retained privately. No held-out tuning or invented private-contract accuracy is claimed. Quality remains experimental: exact source existence does not establish semantic category correctness.

Existing production project: https://dockument-ai.vercel.app . All three production provider environment entries and existing authentication configuration are present; values were not changed. Production Neon migrated to0004 (17tables). Live signed-in production administrator verification is explicitly pending at the owner’s request. No new password, authentication reset or public owner-key fallback was introduced.

Hosted limits remain native PDF3MiB/20pages/100kcharacters; scanned OCR is available only through the supported self-hosted workflow. No local language-model inference or weight downloads were used. Existing ChatGPT Site remains unchanged.

See [final delivery](FINAL_DELIVERY.md), [eligibility](FREE_TIER_ELIGIBILITY.md), [owner guide](ADMIN_GUIDE.md), [public guide](BYOK.md) and [limitations](KNOWN_LIMITATIONS.md). Private run reports remain exclusively under ignored reports/private-contract-tests/.

Production all-three-provider genuine synthetic inference and actual Qwen public browser journey passed. [Release evidence](RELEASE_VERIFICATION.md).
