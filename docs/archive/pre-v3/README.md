# dockument.ai

Local-first contract intelligence with source evidence and human review.

**Phase 1 remains incomplete.** Real native/scanned/mixed PDF processing, Docling/Tesseract OCR, local Qwen, PostgreSQL/Docker and upload→review→export are verified. All 510 CUAD PDFs are aligned; baseline evaluation covers the 102-contract official test. Experimental model quality and larger model evaluations remain limited. See [project status](docs/PROJECT_STATUS.md).

The Next.js frontend includes an original dark landing page, a clearly labeled precomputed synthetic playground, local document management, PDF review workspace, generated evaluation dashboard and documentation routes. The FastAPI backend uses SQLAlchemy, Alembic, durable leased jobs and local filesystem storage. No mandatory paid API is used.

## Start on Windows

From the repository root:

```powershell
python -m venv .venv
.venv/Scripts/python -m pip install -r apps/api/requirements-dev.lock
.venv/Scripts/python -m pip install --no-deps -e apps/api
.venv/Scripts/python -m alembic -c apps/api/alembic.ini upgrade head
.venv/Scripts/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

In a second terminal:

```powershell
.venv/Scripts/python -m app.workers
```

In a third terminal:

```powershell
cd apps/web
npm.cmd ci
npm.cmd run dev
```

Open http://127.0.0.1:3000. Upload `apps/web/public/samples/contract.pdf`, choose **Deterministic baseline**, and process. The default Ollama mode requires an installed local server and model; it fails explicitly when absent.

Core dependencies were installed and verified with Python 3.14.7 and Node 24.18.0 on Windows 11. The optional Docling 2.156.0 stack also ran on Python 3.14.7 here; its separate Windows freeze is apps/api/requirements-layout.lock and is not a portable Linux lock. On Unix, replace `.venv/Scripts/python` with `.venv/bin/python` and `npm.cmd` with `npm`.

## Optional local model and OCR

Install Ollama separately, verify the model license, then `ollama pull qwen2.5:0.5b`. Set `RUN_LOCAL_MODEL=1` and run `pytest apps/api/tests/test_local_model.py`. The model download is approximately 398 MB; allow several GB of free RAM for execution. Current host: 16 GB total RAM, only approximately 1 GB free during inspection, Intel Core Ultra 5 135U, disk usage depends on optional dependencies, caches and Docker layers. A full synthetic 41-category pass took 28.50 seconds on CPU; this is not a throughput guarantee. No GPU inference has been verified.

Docling and Tesseract are optional and verified on original synthetic native/scanned/mixed fixtures. Install Tesseract separately, then the optional layout dependencies (`pip install -e "apps/api[layout]"`), and run `scripts/acquire_layout_models.py` before offline processing. See [models](docs/MODELS.md), [pipeline](docs/PIPELINE.md), and [limitations](docs/KNOWN_LIMITATIONS.md). Never expose local Ollama publicly.

## Data and evaluation

```powershell
python datasets/scripts/acquire.py
.venv/Scripts/python scripts/build_samples.py
.venv/Scripts/python evaluation/scripts/run.py --profile smoke
```

The acquisition script pins an upstream commit and records source checksums. It downloads official CUAD v1 annotations. `datasets/scripts/acquire_pdfs.py` acquires the original PDF corpus; `datasets/scripts/align_pdfs.py` verifies all 510 mappings. The registry has 41 official categories. Baseline extraction covers 11 categories; registry completeness is not extraction accuracy. [Evaluation](docs/EVALUATION.md) documents actual baseline 3/10/25/50/102 profiles and Qwen smoke. Run `evaluation/scripts/resumable.py --provider baseline --profile full-test` with `PYTHONPATH=apps/api`; replace provider with ollama for local inference. Checkpoints and raw predictions remain ignored. These are custom scores, not the official CUAD scorer.

## Verify

```powershell
# Tests delete tables: always use a disposable database.
$env:DATABASE_URL='sqlite:///./runtime/tests.db'
.venv/Scripts/python -m pytest apps/api/tests -q
.venv/Scripts/python -m ruff check --config apps/api/pyproject.toml apps/api datasets evaluation scripts
.venv/Scripts/python -m mypy --config-file apps/api/pyproject.toml apps/api/app
cd apps/web
npm.cmd test
npm.cmd run lint
npm.cmd run typecheck
npm.cmd run build
# With API, worker and frontend running:
npx.cmd playwright test
```

Docker Compose with PostgreSQL 17.7, separate worker and frontend was built and exercised through real upload/review/export. Use `docker compose up --build` after starting Docker Desktop. The core image excludes the optional large OCR stack and weights; full OCR was separately verified natively. Stop native port 8000/3000 services before starting Compose.

## Documentation and artifacts

- [Documentation index](docs/INDEX.md), [quickstart](docs/QUICKSTART.md), [architecture](docs/ARCHITECTURE.md), [API](docs/API.md).
- [English interview guide](docs/INTERVIEW_GUIDE.md), [Persian guides](docs/fa/01-product-overview.md), [ADRs](docs/adr/0001-local-first-architecture.md).
- [Test evidence and blockers](docs/PROJECT_STATUS.md), [engineering journal](docs/IMPLEMENTATION_JOURNAL.md), [license strategy](docs/LICENSES.md).
- [Desktop screenshot](design/screenshots/landing-desktop.png), [mobile screenshot](design/screenshots/landing-mobile.png).

GitHub repository: https://github.com/dansonofbass/dockument.ai. Public synthetic demonstration: https://dockument-ai-contracts.elegantninja256.chatgpt.site. Phase 1 remains incomplete; see the verification ledger.

## License

MIT for original project code and synthetic fixtures. CUAD definitions/annotations: The Atticus Project, CC BY 4.0; underlying contracts have separate rights. Ubuntu fonts: Ubuntu Font Licence 1.0, included beside the self-hosted fonts. Model and optional dependency licenses are separate. FUNSD is disabled, not downloaded and not redistributed. See [license considerations](docs/LICENSES.md).
