## Update — 2026-12-03

Shared documented free-tier eligibility, real three-provider inference and durable private PDF comparison are implemented. Prior missing-key notes below are historical. Live signed-in production admin check remains pending by owner choice. See [current delivery](FINAL_DELIVERY.md).

# Online provider engine

FastAPI owns a shared Python provider layer for private document jobs, durable benchmark units and public BYOK. Fixed allowlisted bases are Gemini `generativelanguage.googleapis.com/v1beta`, Groq `api.groq.com/openai/v1`, OpenRouter `openrouter.ai/api/v1`. Caller-supplied URLs are forbidden. Redirects are disabled. Gemini uses an API-key header; Groq/OpenRouter use Bearer headers. Raw upstream errors and keys are excluded from API errors and logs.

Discovery reads actual `/models` metadata. OpenRouter additionally authenticates `/key`; its global catalog is marked catalog-only. Gemini/Groq model listing authenticates the supplied key but cannot verify plan eligibility. Context/output limits and modalities are metadata, not invented constants. Native structured output is used where supported, otherwise JSON mode plus strict Pydantic validation. Model IDs are exact; `openrouter/auto` and `openrouter/free` routing aliases are rejected. OpenRouter fallbacks are disabled and required parameters enforced.

Default policy is free-tier-only with paid models disabled. Zero advertised OpenRouter token/request pricing is recognized; unknown pricing requires a saved private owner review for the exact model. This does not override provider account terms or guarantee that a user has not enabled billing. Review https://ai.google.dev/gemini-api/docs/pricing, https://console.groq.com/docs/structured-outputs and https://openrouter.ai/docs.

Each generation is bounded to 45 seconds, concurrency one per process, and at most two retries. Retry-After is honored only within that bound; daily quota exhaustion stops instead of immediate retry loops. Durable benchmark leases serialize administrator benchmark units across workers and reserve conservative request/token budgets before transmission. Completed request/retry/token/cost metadata is recorded only as supplied or measured; missing cost and token fields remain unavailable. Failed generation attempts are counted without persisting raw responses. Public usage is transient and separate.

No local language model or embedding model is imported, downloaded or started by the active application. Optional OCR/layout assets remain separate.
