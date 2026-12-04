> Historical/preserved V3 engineering guide. Public uploads, inference and administrator workflows are now disabled. Read [the showcase architecture](SHOWCASE_ARCHITECTURE.md) for the current public boundary. Offline distribution is not yet released.

# Public document workflow

Open https://dockument-ai.vercel.app/documents . Select a provider, enter your own masked API key and test the connection. Choose a verified eligible model; Free models only is enabled by default. The key remains in browser memory and is transmitted only to the same-origin provider proxy. It is never replaced with an owner key.

Select and Read PDF, select CUAD categories, then explicitly confirm document transmission and your account’s eligibility for the documented free tier. Extract submits bounded groups sequentially. Completed categories remain available if a later batch fails; resolve the quota/service problem and Retry remaining categories. Failed attempt measurements are exported when reported; missing usage is unknown.

Inspect original quotations, source page and exact character evidence; review category meaning separately. Add human review, then download JSON (immutable machine outputs, measurements and separate reviews) or formula-safe CSV. Refresh/disconnect clears the transient public session, so export first. Not found applies to the disclosed selected context and requires full-document review.

Hosted native PDFs are limited to3MiB,20pages,100kcharacters. Encrypted/corrupt/oversized/no-native-text files receive actionable errors. Hosted OCR/multimodal document upload is not implemented; use the supported self-hosted OCR workflow for scans. See [eligibility](FREE_TIER_ELIGIBILITY.md) and [privacy](PROVIDER_PRIVACY.md).
