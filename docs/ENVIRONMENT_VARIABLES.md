> Historical/preserved V3 engineering guide. Public uploads, inference and administrator workflows are now disabled. Read [the showcase architecture](SHOWCASE_ARCHITECTURE.md) for the current public boundary. Offline distribution is not yet released.

# Environment variables

Root `.env` is the canonical local configuration, loaded automatically without overwriting nonempty process variables. `.env.example` contains placeholders only. Production/VERCEL does not load that file. Enter deployment values individually in Vercel Settings → Environment Variables; choose Production only for secrets. Environment edits require redeployment; database-backed model/settings edits do not.

| Variable | Required | Secret | Format / default | Local | Vercel / scope | Redeploy |
| --- | --- | --- | --- | --- | --- | --- |
| GEMINI_API_KEY | For Gemini admin | Yes | Provider-issued key | Optional | Production only | Yes |
| GROQ_API_KEY | For Groq admin | Yes | Provider-issued key | Optional | Production only | Yes |
| OPENROUTER_API_KEY | For OpenRouter admin | Yes | Provider-issued key | Optional | Production only | Yes |
| GEMINI_MODEL | Optional model default | No | Exact discovered model ID; database setting overrides | Optional | Optional Production | Yes |
| GROQ_MODEL | Optional model default | No | Exact discovered model ID; database setting overrides | Optional | Optional Production | Yes |
| OPENROUTER_MODEL | Optional model default | No | Exact discovered model ID; database setting overrides | Optional | Optional Production | Yes |
| AI_PROVIDER | Preferred default | No | gemini/groq/openrouter | Default | Optional | Yes |
| AI_FREE_TIER_ONLY | Safety policy | No | true | true | true Production | Yes |
| AI_ALLOW_PAID_MODELS | Safety policy | No | false | false | false Production | Yes |
| AI_MAX_CONCURRENT_REQUESTS | Compatibility configuration | No | 1 only currently enforced | 1 | 1 Production | Yes |
| AI_REQUEST_TIMEOUT_SECONDS | Optional | No | 5..60, bounded generation deadline45 | 60 | 60 Production | Yes |
| AI_MAX_RETRIES | Optional | No | 0..2 | 2 | 2 Production | Yes |
| ADMIN_ENABLED | Admin | No | true/false | true | Production | Yes |
| ADMIN_USERNAME | Admin | No | ADMIN or configured owner name | Default | Production | Yes |
| ADMIN_PASSWORD_HASH | Admin | Yes | scrypt:strong:salt:digest; dev hash local only | Admin | Production only | Yes |
| AUTH_SECRET | Admin | Yes | Random >=32 characters | Admin | Production only | Yes |
| ADMIN_SESSION_MAX_AGE_SECONDS | Optional | No | 300..86400; 28800 default | Optional | Optional | Yes |
| APP_ENV | Production | No | development/test/production | development | production Production | Yes |
| APP_BASE_URL | Mutations | No | Exact browser origin; HTTPS production | Default localhost:3000 | Production; Preview separate origin | Yes |
| DEPLOYMENT_MODE | Hosting | No | local/vercel | local | vercel Production | Yes |
| DATABASE_URL | Production admin | Yes | PostgreSQL TLS URL; SQLite local fallback | Optional | Integration Production only | Yes |
| BENCHMARK_STORAGE_MODE | Documentation / deployment intent | No | local/database; actual durability follows DATABASE_URL | local | database Production | Yes |
| STORAGE_ROOT | Native document storage | No | Private filesystem directory; runtime/files default | Default | Ephemeral hosted /tmp; no durable PDF claims | Yes |
| POSTGRES_PASSWORD | Compose only | Yes | Private database password | Compose | Not used | Yes |
| BACKEND_INTERNAL_URL | Frontend proxy | No | Local http://127.0.0.1:8000; automatic service binding | Default | Generated binding; never hardcode | Yes |

Public BYOK keys are request-memory values, never environment variables. No variable uses NEXT_PUBLIC. Provider keys, production hash and AUTH_SECRET are still owner-supplied manual configuration. Production database integration values are separate from the local `.env` and are never copied wholesale.

To generate a strong production hash and auth secret securely, run `python scripts/configure_environment.py --password` and enter the password at its hidden prompt. This updates only the ignored local file; copy the two required values privately through the dashboard, without sharing them in chat. Keep a separate development configuration if you need the requested localhost-only password. Never use the dev hash in Production.

Optional native OCR settings: TESSERACT_CMD (executable path), DOCLING_ARTIFACTS_PATH (optional layout assets path). These are non-secret local settings and are not needed on Vercel. Legacy API_TOKEN and LEGACY_LOCAL_OPEN are compatibility controls, disabled by default and not production authentication.
