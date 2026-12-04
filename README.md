# dockument.ai

Private contract intelligence. Built to run locally.

The public website is now a product showcase with a deterministic, synthetic contract demonstration. It accepts no contract uploads, exposes no inference or administrator workflows, and runs without AI provider credentials. Offline distribution is being prepared; the current repository does **not** contain a verified offline language-model release.

## Current architecture

- **Public Next.js showcase:** product, architecture, preliminary evaluation, documentation, interactive demo, early access and contact. The proxy permits only POST early-access.
- **FastAPI boundary:** showcase mode defaults on; production always enforces it. Only health and early-access routes are available. All analysis/control-plane paths return 410.
- **Private onboarding:** additive Alembic migration 0005, existing PostgreSQL integration, origin validation, durable limits and consent. No public read/lookup endpoints. Missing production storage or strong secrets fails closed.
- **Preserved engine:** native PDF parsing, optional Docling/Tesseract OCR, evidence validation, retrieval, deterministic baseline, approved online adapters, immutable results, append-only review, exports, job fencing and evaluation infrastructure. No local LLM download/startup path is introduced.

See [showcase architecture](docs/SHOWCASE_ARCHITECTURE.md), [current status](docs/PROJECT_STATUS.md) and [implementation journal](docs/IMPLEMENTATION_JOURNAL.md). The website documentation at /docs distinguishes intended offline installation from actual source-development commands.

## Development

Configure the ignored root .env using .env.example placeholders. Never transfer it automatically to hosting. Keep SHOWCASE_ONLY=true for the showcase. Install core dependencies and migrate a local development database:

```powershell
python -m venv .venv
.venv/Scripts/python -m pip install -r apps/api/requirements.lock
.venv/Scripts/python -m pip install --no-deps -e apps/api
.venv/Scripts/python -m alembic -c apps/api/alembic.ini upgrade head
.venv/Scripts/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
# Another terminal
cd apps/web
npm.cmd ci
npm.cmd run dev
```

Trusted engine developers may explicitly set SHOWCASE_ONLY=false on a nonproduction API, with existing authorization still required. The public frontend proxy remains closed. This is not an offline-model installer. Historical engineering guides describe the preserved V3 implementation and are labelled accordingly.

New deployment targets remain Vercel (Services is beta). The existing ChatGPT Sites deployment is frozen. This work does not publish, transfer secrets or run inference.

Source: MIT. CUAD category definitions © The Atticus Project, CC BY 4.0; original contracts have separate rights. Ubuntu fonts retain their license. Private datasets, checkpoints, historical predictions, reports and environment files remain preserved and uncommitted. Forms and invoices are disabled extension interfaces; FUNSD remains isolated pending license verification.
