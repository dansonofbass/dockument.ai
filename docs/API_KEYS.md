> Historical/preserved V3 engineering guide. Public uploads, inference and administrator workflows are now disabled. Read [the showcase architecture](SHOWCASE_ARCHITECTURE.md) for the current public boundary. Offline distribution is not yet released.

# API keys

Owner keys belong only in the ignored root `.env` locally and server-side Secret variables in Vercel Production. Leave `.env.example` placeholders empty. Never use NEXT_PUBLIC, browser storage, source files, screenshots, URL parameters, logs or benchmark configuration for keys. The public BYOK key is a separate credential path.

| Provider | Obtain a key | Variable | Billing and verification |
| --- | --- | --- | --- |
| Gemini | https://aistudio.google.com/apikey | GEMINI_API_KEY | Choose a project eligible for the free tier; do not enable Cloud Billing for this project. Review https://ai.google.dev/gemini-api/docs/pricing and quota/terms. |
| Groq | https://console.groq.com/keys | GROQ_API_KEY | Review https://console.groq.com/docs/rate-limits and your account plan. Do not upgrade to a paid plan for this verification. |
| OpenRouter | https://openrouter.ai/keys | OPENROUTER_API_KEY | Review https://openrouter.ai/collections/free-models/ and per-model pricing. Do not buy credits or use automatic paid routing. |

Create a restricted key where the provider supports restrictions. Paste the value only into the local ignored file or the provider’s masked BYOK field. Admin Providers → Test and refresh verifies authentication and live metadata. A configured key is not a passed generation test. Revoke a key in the provider console, replace its environment variable, and redeploy server environment changes; never retain the old key in reports. Public users can disconnect to clear their page-memory key.

Current implementation does not claim genuine provider success without a real authenticated generation and evidence check. Missing keys are reported as external blockers. Exact current model IDs come from live discovery, not a hardcoded candidate list.
