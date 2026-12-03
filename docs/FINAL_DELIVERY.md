# Phase 1 quality delivery — 2026-12-04

Deployed application: https://dockument-ai.vercel.app. See the [measured quality report](PHASE1_QUALITY.md), [release verification](RELEASE_VERIFICATION.md) and [Persian guide](fa/extraction-quality.md).

Balanced retrieval and exact source anchors improved Qwen’s matched three-contract Presence F1 from 62.69% to 73.42%, and positive token F1 from 22.77% to 47.16%. Offline retrieval on 25 training-derived validation contracts measured 77.24% answer-hit Recall@5 and 75.23% complete-answer recall. These custom development metrics do not establish semantic or legal correctness.

All four original model baselines completed the same 123 questions, including resumed Gemini and newly added Groq Qwen. The improved Qwen and OpenRouter runs completed; improved GPT-OSS and Gemini runs remain partial or unavailable. The 10-contract expansion is partial at 163 of 410 questions. The selected model subsequently exhausted its daily quota, so the online 25-contract run was not started. Incomplete runs are not ranked as complete. A paired 21-question semantic-verification study showed no score gain despite additional work; verification stays off by default.

Both supplied PDFs were reprocessed privately. Old/new values, evidence and human-review checklists remain under ignored reports/private-contract-tests/. Historical reports were preserved. No private-contract precision, recall or F1 was invented, and no confidential output was published.

Retired project-only caches removed 485,680,476 logical file bytes. OCR/shared assets, datasets, credentials, contracts and historical benchmarks were preserved. Physical free-space change was not measured.

Validation passed 61 backend tests with 3 optional skips, 30 browser journeys with 2 optional OCR skips, 2 frontend units, lint, types, production build and secret scans. Genuine production synthetic exact-span inference and browser review/export passed with Qwen. Existing provider/auth/database entries were unchanged.

Live signed-in production administrator verification remains pending: no authorized session/password was available and computer-use initialization failed. Authentication was not weakened. Phase 1 is not fully accepted while larger validation and live owner verification remain incomplete. Forms and invoices were not started.
