# V3 acceptance ledger — 2026-12-03

**Phase 1 remains incomplete pending genuine provider verification and extraction-quality work.** V3 implementation and deployment are working within the documented hosted/native limits. No online inference success is claimed without owner keys.

| Area | Verified outcome |
| --- | --- |
| Architecture | Dynamic Next.js + private FastAPI via Vercel Services; existing Python core preserved. |
| Credentials | Root ignored `.env` canonical; local development scrypt hash and auth secret configured. Gemini/Groq/OpenRouter keys absent. No wholesale secret transfer. |
| Admin | Opaque durable sessions, expiry/logout, origin/CSRF, DB throttles; local admin routes protected. Production fails closed until a strong hash and AUTH_SECRET are manually added. |
| BYOK | Separate own-key-only endpoint, memory-only masked key, explicit upload and transmission consent, native PDF parsing, evidence/page navigation, immutable machine output, separate reviews, JSON/CSV downloads. |
| Benchmarks | Immutable source/config/prompt/code provenance; bounded durable tasks, leases, budgets, checkpoint controls, audited budget edits, aggregate-only imports, comparisons and exports; shared local CLI. |
| Database | SQLite and isolated PostgreSQL full tests pass; fresh migrations and drift check pass. Production Neon Free, Production-only, migration0003 and 15 tables verified without credential files. |
| Native pipeline | Existing native/OCR/layout, document storage/jobs/review/export preserved. Native browser upload→baseline→review→export passes. Optional OCR test is not rerun in the default V3 browser pass. |
| CUAD | 510 aligned PDFs and original 408/102 split retained ignored locally; validation derives only from training. Full data is excluded from hosted builds. |
| New baseline run | `reports/v3-baseline-smoke.json`: three validation contracts, 18 durable units, 123 categories, presence F1 .122449; 0 provider calls. Custom scorer, no official-quality claim. |
| Historical results | Baseline3/10/25/50/102 and Qwen3/10/25 retained. Qwen25 completed: F1 .428941, 1025 questions. Stopped held-out attempt: nine category checkpoints, one contract, no complete summary. |
| UI | Self-hosted Ubuntu/Ubuntu Mono; white button text, stable hover background and visible underline/focus. Computed contrast test >=4.5, axe desktop/mobile and responsive journeys pass. |
| Tests | API42 passed,3 skipped on SQLite and PostgreSQL; frontend unit2 passed; browser22 passed,2 optional OCR skipped; Ruff/mypy/lint/TypeScript/production build pass. Post-layout run22 passed; live production browser4 passed. |
| Hosting | https://dockument-ai.vercel.app ; Hobby account verified, Neon Free provisioned. Real hosted synthetic PDF parse200; private settings503 with missing-secret disclosure, /admin redirects to login. |
| Sites | Existing ChatGPT Site v6 frozen. No Sites calls, publication or config changes. |

Owner action: add provider keys locally for genuine tests; add separate strong ADMIN_PASSWORD_HASH and AUTH_SECRET as Vercel Production Secrets, then redeploy. APP_BASE_URL and the nonsecret policy/deployment variables are configured; database is attached. Review exact models’ free-tier eligibility before approvals. Hosted scanned OCR, broader model accuracy, semantic category correctness and enterprise multi-tenancy remain outside verified scope. GitHub implementation [0e2986a](https://github.com/dansonofbass/dockument.ai/commit/0e2986ab5d1463cbaeca66565f3324570eb55b6e) passed [remote CI](https://github.com/dansonofbass/dockument.ai/actions/runs/47012102179); Git-linked Vercel deployment is READY. See [limitations](KNOWN_LIMITATIONS.md), [environment](ENVIRONMENT_VARIABLES.md), [deployment](VERCEL_DEPLOYMENT.md) and [delivery](FINAL_DELIVERY.md).
