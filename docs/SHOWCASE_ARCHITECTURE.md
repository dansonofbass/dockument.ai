# Public showcase boundary

The Next.js frontend bundles only an authored synthetic services agreement for the interactive demo. The public /api catch-all rejects every operation except POST /api/v1/early-access before contacting FastAPI. Workspace pages redirect to /demo and administrator pages are unavailable.

FastAPI independently blocks all routes other than health and early access whenever SHOWCASE_ONLY is true (the default), or whenever APP_ENV=production or VERCEL is set. Local opt-out never weakens existing authorization. Legacy implementations remain in source for engine development; no production environment switch enables them.

## Onboarding

Migration 0005 adds early_access_requests and early_access_throttles without modifying engine tables. Email is normalized and unique; concurrent duplicates use INSERT ON CONFLICT DO NOTHING, preserving the first consented payload. All valid/duplicate submissions receive the same 202 acknowledgement. No public read route exists. Production requires PostgreSQL, a strong AUTH_SECRET and HTTPS APP_BASE_URL. Do not deploy this migration to a private database without normal backup and operational review.

The frontend and backend each enforce a streaming 16 KiB body limit. The backend validates exact allowed fields and bounded values, checks Origin, rejects a populated honeypot and atomically increments durable keyed email/socket-peer counters. Limits are 3 per email and 30 per socket peer per 15 minutes. The proxy does not trust arbitrary forwarded IPs; its shared peer limit is conservative and may constrain high-volume legitimate traffic. Expired counters reset on use; operators should periodically purge stale counters according to retention policy. Consent is not email-ownership verification. Email confirmation and automated mailing are not implemented.

Only server-side credentials configure database/storage. No AI keys, NEXT_PUBLIC secrets, plaintext key persistence, public contact listing or third-party form service is added. Actual retention/deletion procedures and database privileges require deployment operator setup.

## Product truthfulness

Offline distribution, approved local model packaging and hardware requirements remain unpublished. The existing V3 language-model adapters use approved online APIs, and the current public showcase cannot reach them. Local native/OCR parsing and evidence/review systems remain intact. No local LLM execution or download is started.

The typed performance configuration separates a 14% relative Presence F1 research target from measured benchmarks. No verified matched comparison is currently configured: unvalidated owner-reported scores are withheld from the public landing and evaluation documentation. A verified benchmark must include valid baseline/model scores, reviewed report reference, run IDs, verification date and scope. Relative and absolute improvements are calculated from measured scores, never from the target. Once verified, viewport-triggered counters/bars and a prominent measured percentage appear, with stable accessible values and reduced-motion alternatives. Private evaluation report contents are not copied into public assets.

## Deployment

Vercel Services configuration is preserved; Services is beta. Apply reviewed server-only variables and migration through normal deployment operations. Never automatically upload root .env. The existing ChatGPT Sites deployment remains frozen. No deployment is performed by this implementation task.
