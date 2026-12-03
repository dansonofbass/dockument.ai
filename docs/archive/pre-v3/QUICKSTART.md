# Local quickstart

Follow the three-terminal setup in README.md. All commands run from the repository root unless `cd apps/web` is shown. Environment files are examples; the API reads environment variables directly and does not automatically load `.env`.

Default development database: `sqlite:///./runtime/dockument.db`. Migrate before starting the API. Set `DATABASE_URL` to a PostgreSQL SQLAlchemy URL for the production-oriented path, then apply the same migration. PostgreSQL 17.7 migrations, real worker recovery and the Docker upload-to-export flow are verified; see DATABASE.md.

## First complete document

1. Open `/documents`, choose `apps/web/public/samples/contract.pdf`, and open its row.
2. Choose **Deterministic baseline** and **pypdf native**, then Process.
3. Watch actual job state. If it remains queued, start the worker.
4. Filter to governing law, inspect the quote, and navigate to its PDF page.
5. Edit the reviewed value to New York, add a note, and save. Machine output remains intact.
6. Export JSON or CSV. JSON includes machine output and review history; CSV has separate machine and latest-review columns.

The sample playground is precomputed and requires no API. Local uploads need the API and worker. Do not upload confidential contracts to a public or untrusted API URL.

## Model setup

Install Ollama using its official distribution. Run `ollama pull qwen2.5:0.5b`, verify the license, and use Local Ollama in the workspace. The provider uses JSON-schema structured output, a 2048-token context setting and bounded passages. A genuine qwen2.5:0.5b extraction and full synthetic pass have completed. See reports/local-model-smoke.json.

## Common failures

- `npm.ps1` blocked: use `npm.cmd`; no execution-policy change is necessary.
- Model unavailable: check `http://127.0.0.1:11434/api/tags` and the exact `OLLAMA_MODEL` value.
- Scanned PDF fails: install and verify Docling plus Tesseract. Native parsing is not an OCR substitute.
- Tables missing or offsets confusing: Docling supplies real provenance geometry; pypdf does not. Coordinates are never invented.
- Docker pipe missing: start Docker Desktop. Compose presence does not prove a successful deployment.
- API token configured: enter it under API connection settings. It is kept in browser session storage for this tab.


## This prepared workspace

The ignored .cache/ollama/cpu directory contains the verified portable CPU executable and .cache/ollama/models contains the downloaded 0.5B weights. To reuse them in a normal PowerShell terminal, set OLLAMA_MODELS to the absolute .cache/ollama/models path, OLLAMA_HOST to 127.0.0.1:11434 and OLLAMA_NO_CLOUD to 1, then run .cache/ollama/cpu/ollama.exe serve. These ignored artifacts are not in Git; a fresh clone needs its own official Ollama installation and model download.

## Current measured configuration

The provider bounds output to two verbatim excerpts of at most 280 characters each, temperature 0, num_ctx 2048, num_predict 256 and four CPU threads. This avoids unbounded clause JSON but truncates legal coverage. The three-contract CUAD model smoke completed with presence F1 0.479167, positive exact match 0 and 43 category validation failures. See EVALUATION.md.
