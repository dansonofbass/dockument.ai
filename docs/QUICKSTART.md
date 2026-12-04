> Historical/preserved V3 engineering guide. Public uploads, inference and administrator workflows are now disabled. Read [the showcase architecture](SHOWCASE_ARCHITECTURE.md) for the current public boundary. Offline distribution is not yet released.

# V3 local quickstart

From the repository root, use Python 3.12+ and Node 24+:

```powershell
python -m venv .venv
.venv/Scripts/python -m pip install -r apps/api/requirements-dev.lock
.venv/Scripts/python -m pip install --no-deps -e apps/api
.venv/Scripts/python scripts/configure_environment.py --password --development
.venv/Scripts/python -m alembic -c apps/api/alembic.ini upgrade head
.venv/Scripts/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

In another terminal: `cd apps/web`, `npm.cmd ci`, `npm.cmd run dev`. Root `.env` is loaded automatically by API and Next locally; existing nonempty process variables take precedence. The private self-hosted document workflow additionally needs `.venv/Scripts/python -m app.workers`. Hosted benchmarks use bounded units and need no permanent worker. Open http://127.0.0.1:3000/documents for transient BYOK, `/admin/login` for private administration, or `/playground` for precomputed synthetic results.

Enter the requested development password only at the utility’s hidden prompt. It is hashed, localhost-only and rejected in production. Configure own provider keys in the ignored root `.env`; see API_KEYS.md. Missing keys do not prevent baseline/synthetic verification. Production requires a separate strong password hash, auth secret, HTTPS origin and PostgreSQL. Never enable local language inference or download embedding weights.

Optional self-hosted OCR uses `pip install -e "apps/api[layout]"`, separately installed Tesseract and `scripts/acquire_layout_models.py`. Real native/scanned/mixed fixtures and provenance remain preserved. Hosted sparse/scanned PDFs fail explicitly.

Tests use disposable databases only: `python -m pytest apps/api/tests -q`. `python scripts/browser_ci.py` creates isolated credentials and database, starts dynamic Next/API/worker, runs real browser journeys and stops its own processes. It does not call an online provider without keys. Unix uses `.venv/bin/python` and `npm`.
