# Phase 1 extraction quality — 2026-12-04

Experiments began on2026-12-03UTC; delivery date follows the client timezone.

The active pipeline adds deterministic category-balanced retrieval and exact anchored source fragments grouped by answer. Source existence is checked separately from semantic category correctness. Forms/invoices remain disabled. No local LLM, local embedding model, paid infrastructure or ChatGPT Sites changes.

## Matched three-contract baseline

All four original-configuration runs are now complete on the same 123 training-derived validation questions. Gemini resumed its existing frozen run without repeating completed units. Historical saved reports remain unchanged. Custom scorer, not an official CUAD leaderboard.

| Provider | Exact model | Presence F1 | Positive token F1 |
|---|---|---:|---:|
| Gemini Flash Lite | gemini-3.1-flash-lite | 67.65% | 19.65% |
| Groq GPT-OSS 120B | openai/gpt-oss-120b | 54.84% | 16.02% |
| Groq Qwen | qwen/qwen3.8-27b | 62.69% | 22.77% |
| OpenRouter Nemotron | nvidia/nemotron-3.5-super-vl:free | 59.38% | 20.90% |

## Completed improved result

Qwen exact-anchor/hybrid retrieval completed the same 123 questions: Presence F1=73.42%, Positive Token F1=47.16%, up from 62.69%/22.77%. OpenRouter completed 123 questions at 64.00%/34.21%, up from 59.38%/20.90%. These small development results do not establish10/25-contract performance or held-out quality. The 10-contract expansion paused at163/410questions; selected-model daily quota subsequently blocked further resumption. The25-contract online run was not started. Checkpoints and actual errors are preserved in the private final report. Incomplete runs are excluded from full-scope rankings.

The Qwen change increased generation requests12 → 18 and reported tokens33,490 → 66,403. It improved measured quality at a higher cost in requests/tokens, not a demonstrated token reduction. Failed usage is unknown where absent. Reported cost:null means unavailable. API account billing cannot be guaranteed by this application.

## Retrieval and error diagnosis

The previous grouped strategy unions per-category BM25 hits, restores source order, then packs the shared character budget from the beginning. Early text can crowd out late responsive clauses. One validation input has 152,649 characters, making a 6,000-character shared budget particularly restrictive. Expanded legal queries, headings and neighboring context improve candidate coverage; round-robin allocation across categories prevents early-page packing from monopolizing the budget. No gold labels enter inference or ranking.

Offline retrieval on 25 training-derived validation contracts,330 locatable positive questions, at K=5: baseline52.65% macro answer hit versus hybrid77.24%. Hit means at least 50% of a gold answer’s characters are covered. Complete annotated-answer character coverage is separately recorded at 75.23%; it is not inferred from model agreement. Official training answer_start offsets are used where valid. Results at K=1,3,5,10 and the unbounded full-context source-coverage reference are saved privately. Full-context source coverage1.0 does not promise a 152,649-character input fits hosted or provider limits.

Every imperfect baseline output is saved with gold, raw predictions, diagnostic classes and source coverage. Missing context is the main measured false-negative bottleneck. Broad whole-line values also fragment names/clauses and dilute token overlap. Category interpretation remains a distinct error source: generic termination is not necessarily convenience termination; exclusivity is not automatically non-transferability; a reserved right is not automatically an affiliate license; blank date templates do not supply executed dates. Normalization does not explain raw-span scoring errors.

## Evidence and semantic verification

Precise mode asks for exact unique quote anchors inside disclosed source IDs, groups segments of one answer, and resolves page offsets deterministically. Invalid/ambiguous anchors, overlapping segments, fabricated quotes and undisclosed IDs are rejected. Original raw quotation and normalized value remain separate. Instructions preserve operative parties, negation, conditions and exceptions; phrases are not shortened merely to increase overlap. All machine output still requires human review.

Gemini nested anchor requests use JSON mode with strict application schema/source validation after native-schema requests stalled in the diagnostic. Native capability and application validation are distinct. The diagnostic succeeded in JSON mode; larger Gemini trials remain subject to observed provider unavailability.

A separate optional experiment verifies the first-pass category/evidence against the same source and records the extra requests/tokens. It is fallible and is not independent ground truth. OpenRouter’s attempted verification experiment hit quota. A separate Qwen paired study completed21-questions across3contracts and7focused categories: Presence F1=.461538 and positive token F1=.279326 were unchanged by verification. It used8submissions including2failed retries and23,874 reported tokens. The verifier remains off by default because no measured gain justified its extra work. Deterministic rules are compared separately and can be supplied as fallible proposals, never authoritative answers.

## Application usage

Public /documents defaults to exact evidence spans with bounded hybrid retrieval; the legacy whole-block option remains available before a run. Gemini/OpenRouter permit 4,096 output tokens and Groq 2,048; selected context is bounded 10,000 characters. Output/token admission errors preserve successful results; explicitRetry uses smaller remaining batches. JSON exports include each batch’s extraction configuration and measured failures.

Authenticated owner Documents uses server-only keys and supports exact spans with smaller four-category groups to reduce output pressure. Saved runs retain their frozen configuration. Owner settings expose retrieval method and evidence protocol choices. This smaller hosted preset is distinct from the eight-category research comparison. Existing Ubuntu typography, button contrast, authorization, CSRF and BYOK separation are retained.

## Cleanup, validation and remaining work

Removed only project-owned retired .cache/ollama and .cache/embedding: 485,680,476 logical file bytes. Shared assets, OCR/Docling/Tesseract, datasets, contracts, credentials and historical results are preserved. Physical filesystem free-space delta was not measured; logical removed bytes are exact. Other discovered model artifacts belong to Docling OCR/layout and were retained.

Regression evidence: 61 backend tests passed / 3 optional skipped, 30 browser journeys passed / 2 optional OCR skipped; 2 frontend unit tests, lint/types/build. The production exact-span API/browser flow passed genuine Qwen inference; full10/25online validation remains incomplete. Live production owner login remains pending because the computer-use runtime failed to initialize and no authorized production password/session is available; credentials are unchanged. Phase 1 acceptance is not declared complete while core verification/quality scope remains outstanding.

See the private timestamped quality run for all model checkpoints, failures, gold-based error analysis, retrieval observations and private contract comparison. No private source text or predictions are published in this documentation.

## Output-admission recovery

A genuine Groq rejection identified an output-tokens-per-minute (OTPM) ceiling of1,000 for the observed account/request, distinct from input TPM and daily quota. Waiting cannot fix a request whose expected output exceeds that ceiling. The adapter now classifies this rejection separately and, only within the existing bounded attempt/deadline budget, lowers max_tokens to a valid ceiling explicitly reported by the provider. It does not change models, pricing eligibility or billing policy. Limits can vary by account/model.

Requested and effective output allowances, adjustments and individual sanitized HTTP outcomes are retained. A rejected request followed by a successful response is counted as two submissions with one failure, not two successful requests. If a smaller allowance truncates generation, incomplete JSON is rejected; publicRetry uses smaller remaining category groups. Completed immutable outputs remain available. Unknown failed-request usage stays unknown.

Groq documents separate input/output token limits and notes that account-specific exceptions may apply: [official rate-limit reference](https://console.groq.com/docs/rate-limits). Neighbor expansion uses larger candidate windows than the original BM25 chunks; Recall@K is not an equal-token-budget ranking comparison. Actual generation retains a fixed bounded context budget.

## Delivery status

Both supplied PDFs were reprocessed with the selected improved configuration, with comparisons and review checklists retained exclusively in the ignored private run. No private accuracy score was created. The original private artifacts remain unchanged.

The final code passed61backend tests/3 optional skips,30 browser journeys/2 optional OCRskips,2 frontend units,lint,types and productionbuild. The production code release and prior PostgreSQL CI are verified in [release verification](RELEASE_VERIFICATION.md); the final documentation/test commit is checked before handoff. Free-only/paid-disabled policy, credentials, authentication, existingNeon/Vercel architecture and the frozenChatGPT Site were preserved. Phase 1 is not declared fully accepted while larger validation and live signed-in administrator verification remain incomplete.

In that focused paired study, the three successful verification calls added 12,411 reported tokens to 11,463 tokens from three first passes. Two rejected attempts had no reported usage. Scored metrics were unchanged, so the extra work was not enabled by default.
