# Development

Use the root README setup and keep Python and Node dependencies in their respective components. `apps/api/requirements.lock` pins the installed core runtime environment; `apps/web/package-lock.json` pins the web environment. The optional layout runtime was verified on Windows/Python 3.14.7 and frozen separately in requirements-layout.lock. That full environment includes platform-specific packages; do not install it blindly on Linux. The permissive layout extra resolves independently on other platforms and needs its own verification.

Python packages import from the editable `apps/api` installation. The category registry is stored at `packages/contracts/categories.json`; its hash participates in job caching. Change the pipeline version when parser, prompt, or verification behavior changes.

Backend commands:

```powershell
.venv/Scripts/python -m ruff check --config apps/api/pyproject.toml apps/api datasets evaluation scripts
.venv/Scripts/python -m mypy --config-file apps/api/pyproject.toml apps/api/app
$env:DATABASE_URL='sqlite:///./runtime/tests.db'
.venv/Scripts/python -m pytest apps/api/tests -q
```

Use only a disposable database for tests. Tests drop application tables. Model integration is explicit with `RUN_LOCAL_MODEL=1`; ordinary CI never downloads model weights. Regenerate samples after a pipeline change and re-run evaluation. Do not commit `runtime`, complete datasets, weights, secret `.env` files, or raw CUAD predictions.


Runtime dependencies are pinned separately in requirements.lock (26 packages); requirements-dev.lock includes tests and audit tools. Docker uses the runtime lock; developer/CI setup uses the dev lock. Optional Docling is not included in either core/dev lock; its separately verified Windows environment freeze is requirements-layout.lock.
