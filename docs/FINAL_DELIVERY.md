## Extraction quality update —2026-12-03

See [Phase1 quality optimization](PHASE1_QUALITY.md). The frozen Gemini baseline is now complete and Qwen has a matching complete baseline. New Qwen exact-anchor/hybrid smoke measured73.42%presenceF1/47.16%positiveTokenF1. Older partial-run and test-count notes below describe the preceding release. Larger validation/private reprocessing and the new release record are being finalized.

# Contract extraction follow-up — 2026-12-03

The original free-tier rejection is fixed by shared versioned documented model eligibility plus explicit account acknowledgement. See [root cause and policy](FREE_TIER_ELIGIBILITY.md). Public discovery and generation use only the caller’s credential; owner keys remain server-only.

A dedicated authenticated Documents workspace now saves bounded PDFs and canonical text durably in PostgreSQL, runs multiple exact eligible models, preserves progress/checkpoints, supports source-page navigation, append-only review and JSON/CSV export. Migration0004 adds private PDF artifacts and document-run review records. Deletion removes associated private runs and refuses active ones.

Genuine Gemini, Groq and OpenRouter generation was executed. The owner’s two PDFs and all predictions, evidence, failure history, usage, timings, separate26-field extended metadata and development benchmark results remain under ignored reports/private-contract-tests/. A private22-item report accompanies that run. Nothing confidential is included in Git or public assets. Gemini’s labeled benchmark remains partial because of provider unavailability; Groq/OpenRouter completed the same three-document development subset. These are custom metrics, not an official leaderboard.

Verification: backend49tests plus3optional skips (SQLite/PostgreSQL), frontend2unit tests, browser26journeys plus2optional OCR skips, lint/types/build, migration/no-drift and secret scans. Release evidence is recorded after deployment. Production: https://dockument-ai.vercel.app ; repository: https://github.com/dansonofbass/dockument.ai . Live signed-in production admin verification remains pending at the owner’s explicit request. Existing production credentials were preserved.

For usage see [Persian public workflow](fa/byok.md), [Persian owner workflow](fa/admin-panel.md), [public workflow](BYOK.md) and [owner guide](ADMIN_GUIDE.md). Universal PDF support and authoritative legal accuracy are not claimed.

Production all-three-provider genuine synthetic inference and actual Qwen public browser journey passed. [Release evidence](RELEASE_VERIFICATION.md).
