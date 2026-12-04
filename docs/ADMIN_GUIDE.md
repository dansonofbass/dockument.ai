> Historical/preserved V3 engineering guide. Public uploads, inference and administrator workflows are now disabled. Read [the showcase architecture](SHOWCASE_ARCHITECTURE.md) for the current public boundary. Offline distribution is not yet released.

# Dedicated owner PDF workspace

Use the existing /admin/login account. In Documents, test the selected server provider connection; no API key needs to be re-entered in this workspace. Pick eligible exact models and add them to the comparison (up to6). Read a bounded native PDF to store its bytes and canonical text privately in the database, then explicitly consent to provider transmission and account free-tier eligibility.

Start extraction, inspect real progress, pause/resume or cancel. Saved runs survive refresh. Each model has separate original results, measured usage and failures. Evidence opens the original private PDF page. Compare disagreements and record review separately; original machine output is retained. Download JSON/CSV from the authenticated run. Private PDFs and exports require owner authorization. Delete completed documents through the document controls; active private runs must be stopped first.

Live signed-in production verification is pending at the owner’s request. Existing production credentials were not changed. Free model documentation and acknowledgement do not guarantee billing status. See [eligibility](FREE_TIER_ELIGIBILITY.md).

## Existing administration reference

# Private administrator

Open `/admin/login`; the footer contains the only public Admin entry. Username defaults to `ADMIN`. Run `python scripts/configure_environment.py --password --development` to enter the requested local development password privately. No plaintext password is stored in source. Development hashes work on localhost only. For production use `--password` without `--development`, enter at least 16 characters with eight distinct characters, and configure a separate deployment auth secret.

The utility updates only the ignored root `.env`. Preserve existing provider keys. To rotate secrets, update that file locally or the specific production variable in Vercel; never copy the whole file. Rotating AUTH_SECRET invalidates every existing session. Logout deletes the current durable session. Sessions expire after eight hours by default. Cookies are HttpOnly, SameSite Strict, Secure in production. All private mutations require an allowed Origin and session-bound CSRF token. Login attempts are rate limited in the database (five per 15 minutes per direct peer; the BFF conservatively shares a peer).

The overview reports actual saved runs and usage, not simulated status. Providers shows configured/missing keys separately from an authenticated test. Test/refresh lists live models with context, structured-output support, metadata, and cache expiry. Catalog listing alone does not prove account access or free-tier eligibility. Models selects an exact preferred ID. Settings changes extraction parameters without deployment and increments a saved version. Unknown pricing requires an explicit owner review note and exact `provider:model` approval. Do not approve paid models as free.

Benchmarks creates immutable configurations, executes bounded durable units, and saves checkpoints. Start/resume, pause, cancel and retry have server-side guards; cancelled/completed runs cannot restart. Browser orchestration runs only while the tab remains open. Stop new requests cannot recall a provider request already submitted. JSON/CSV/Markdown exports contain aggregates. Historical imports have a separate schema and cannot execute. Documents retains self-hosted native/OCR processing, evidence, append-only review and export; long jobs do not run as hosted background workers.

Production admin requires durable PostgreSQL, a strong hash, AUTH_SECRET and HTTPS APP_BASE_URL. Missing requirements produce 503 and keep private data closed. Public BYOK never uses administrator keys. See ENVIRONMENT_VARIABLES.md and VERCEL_DEPLOYMENT.md.
