# Product showcase implementation report

Delivery date: 5 December 2026 (Asia/Yerevan). Repository work only; no deployment or push was performed. The existing ChatGPT Sites deployment and local root environment remain untouched.

## Architecture and preserved work

Next.js now serves the public product showcase. Its API proxy permits only POST /api/v1/early-access and bounds streamed bodies to 16 KiB. FastAPI independently closes all engine/control-plane endpoints by default and always in production, including direct calls and administrator credentials. Legacy workspace/playground URLs redirect to /demo; administrator pages are unavailable.

Public uploads, live inference, BYOK/provider/model/key controls, chat, job access and administrator configuration are removed from reachable routes. Preserved source components and backend implementations remain available for explicitly authorized nonproduction development. Native pypdf parsing, optional Docling/Tesseract OCR/layout, evidence verification, retrieval, baseline, approved online adapters, immutable results, append-only reviews, exports, PostgreSQL jobs/fencing, evaluation resources and private historical artifacts were preserved. No local LLM execution/download path was introduced or started. The actual V3 inference adapters still use online APIs; a verified offline language-model distribution is not yet published.

## Visual and interactive product

The redesign retains the original SVG brand, self-hosted Ubuntu/Ubuntu Mono and red/orange accents on charcoal surfaces. It adds an editorial landing page, document-to-evidence hero with a pause control, responsive navigation, capabilities, an animated privacy-boundary architecture, preliminary evaluation, documentation and early access. Reduced-motion styles suppress animation. No application dependency was added.

The flagship demo contains a typed fictional three-page services agreement and 14 predefined findings. It supports start/pause/resume/replay/step, progressively revealed results, page navigation, zoom, search, bidirectional source/result selection with internal scrolling, overview/details, JSON output/download, a plain-text extraction report and append-only browser-session review decisions. Desktop region coordinates are authored HTML layout values; narrow screens reflow text. They are not fabricated PDF measurements. Missing insurance evidence and review-required exceptions remain explicit. No confidence percentages or live processing claims are shown.

## Early access

Additive Alembic revision 0005 creates private onboarding and throttle tables using the existing database stack. Requests contain the required contact, organization, role, use case, purpose, deployment, message and explicit privacy-consent fields. Server validation rejects unknown/oversized/invalid fields, honeypot submissions and untrusted origins. Durable atomic limits are 3 per email and 30 per socket peer per 15 minutes. The proxy deliberately does not trust arbitrary forwarded client IPs.

Email uniqueness and conflict-safe insertion preserve the first submission. New and duplicate requests receive the same acknowledgement, preventing address enumeration and unauthenticated overwrites. No public read/list/lookup endpoint exists. Production fails closed without PostgreSQL, strong server secret and HTTPS origin. Accessible errors, loading, retry and confirmation states are implemented. No AI API is needed.

## Documentation and evaluation

Fifteen documentation topics are available: Introduction; Architecture; Privacy/data handling; System requirements; Offline installation; Running the application; Document workflow; Supported fields; Evidence review; Export formats; Deployment; API reference; Troubleshooting; Releases; Evaluation. Privacy and terms pages are separate. Existing V3 engineering guides are labelled historical/preserved. Source commands are distinguished from the unpublished installer and model assets; no release URLs, images or model endpoints were invented.

The centralized typed performance configuration separates a **14% relative Presence F1 research target** over RoBERTa from verified measurements. No matched verified comparison is configured, so the public landing and evaluation documentation withhold unvalidated owner-reported numbers. Publication requires valid bounded scores and reviewed report/run/date/scope provenance. Relative improvement and the absolute percentage-point change derive only from validated scores. Once available, the verified comparison displays viewport-triggered counters, comparison bars and a prominent measured percentage, with stable accessible values and reduced-motion alternatives. A regression is labelled a change, not an improvement. Research targets never substitute for observed results.


## Executed verification

| Check | Result |
| --- | --- |
| Full backend suite, disposable SQLite | 99 passed, 3 optional OCR/layout skips |
| Full backend suite, disposable PostgreSQL 17.7 | 99 passed, 3 optional OCR/layout skips |
| Additive migration / downgrade / upgrade | Passed on isolated synthetic data; existing engine record preserved |
| Ruff across backend, datasets, evaluation and scripts | Passed |
| mypy on backend | Passed, 31 source files |
| Frontend ESLint and strict TypeScript | Passed |
| Vitest | 28 passed on verified-only performance follow-up |
| Production build with Gemini/Groq/OpenRouter keys explicitly empty | Passed, including PNG Open Graph route, sitemap and robots |
| Playwright / Edge at 1440, 1280, 768, 390 px | 44 passed on verified-only performance follow-up |
| Automated axe WCAG 2 A/AA and 2.1 AA checks | Passed on landing, demo, onboarding and architecture docs at all four widths |
| Supplemental source secret scan, pip check, diff whitespace check | Passed |

Browser coverage includes rendering, mobile menu, state controls, source/result navigation, pages, actual zoom size, search, sample reviews/download contents, real onboarding/duplicates, invalid/native validation, errors/retry, docs, SEO, keyboard entry, reduced motion and inaccessible legacy routes. Backend tests cover explicit consent, bounded streaming, durable rate limits/expiry, concurrent duplicates, storage failure, production prerequisites and direct API protection. Old browser sources for retired public BYOK/admin workflows remain in the tree as historical references; the default Playwright configuration now targets the replacement showcase suite.

An initial PostgreSQL run encountered Windows temp-directory permissions; a unique workspace test directory resolved it, and the complete rerun passed. Browser verification found a hidden responsive progress element; it was fixed and the full suite passed. Screenshots were inspected, resulting in mobile text reflow and stable capture framing. Optional native OCR/layout tests were not enabled in this redesign; their implementations and prior artifacts remain preserved. No new model inference or benchmark was run.

## Screenshots

All captures contain synthetic sample/contact content. Screenshots exist for desktop, laptop, tablet and mobile in design/screenshots/showcase-*.png (28 files): landing, capabilities, architecture, performance, complete demo, empty onboarding form and submission confirmation.

| Experience | Desktop | Mobile |
| --- | --- | --- |
| Landing | [Desktop](../design/screenshots/showcase-home-desktop.png) | [Mobile](../design/screenshots/showcase-home-mobile.png) |
| Demo | [Desktop](../design/screenshots/showcase-demo-desktop.png) | [Mobile](../design/screenshots/showcase-demo-mobile.png) |
| Early access | [Desktop](../design/screenshots/showcase-form-desktop.png) | [Mobile](../design/screenshots/showcase-form-mobile.png) |
| Architecture | [Desktop](../design/screenshots/showcase-architecture-desktop.png) | [Mobile](../design/screenshots/showcase-architecture-mobile.png) |
| Performance | [Desktop](../design/screenshots/showcase-performance-desktop.png) | [Mobile](../design/screenshots/showcase-performance-mobile.png) |

## Commit sequence and attribution

The verified configured email belongs to GitHub account dansonofbass. Its existing Git settings were preserved. New commits use the requested author display name Danial Farahbakhshi with that verified email and no co-author trailers.

1. cae83b1 — refactor: separate public showcase from contract inference services
2. 0c74cee — feat: redesign offline-first product landing experience
3. 5cd648d — feat: build interactive contract intelligence demonstration
4. 81b2e51 — feat: add early access onboarding and offline documentation
5. Final delivery commit — test: validate product showcase and production readiness (hash supplied in the delivery reply; inspect git log -5).

No existing history was rewritten, no force push was performed and no merge commit was added.

## Remaining release dependencies

- Reviewed Vercel deployment and migration 0005 on its selected database; server-only DATABASE_URL, AUTH_SECRET and APP_BASE_URL. Vercel Services remains beta. No production deployment or migration was performed here.
- Approved offline inference model/assets, distributable package, installation verification and hardware requirements. Phase 1 is not declared complete.
- Matched artifacts/provenance before publishing a model comparison; the separate 14% research target is not achieved or verified by this work.
- Operational contact retention/deletion and least-privilege database configuration. Email confirmation and automated mailing are not implemented. The conservative shared proxy-peer throttle may need a reviewed trusted-client-IP design for high-volume onboarding.
- Automated accessibility checks do not replace an independent manual assistive-technology audit.
