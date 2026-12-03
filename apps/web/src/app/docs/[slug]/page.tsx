import Link from "next/link";
const entries: Record<string, { title: string; body: string; code: string }> = {
  quickstart: {
    title: "Run locally.",
    body: "Use Python 3.12 or newer for the core API. The optional Docling stack was verified on Windows with Python 3.14.7; install its dependencies, local models and Tesseract separately. In PowerShell, use npm.cmd if execution policy blocks npm.ps1. Run these commands from the repository root; keep the API and worker in separate terminals.",
    code: `python -m venv .venv\n.venv/Scripts/python -m pip install -r apps/api/requirements.lock\n.venv/Scripts/python -m pip install --no-deps -e apps/api\n.venv/Scripts/python -m alembic -c apps/api/alembic.ini upgrade head\n.venv/Scripts/python -m uvicorn app.main:app --host 127.0.0.1\n\n# Separate terminal\n.venv/Scripts/python -m app.workers\n\n# Frontend terminal\ncd apps/web\nnpm.cmd ci\nnpm.cmd run dev\n\n# Configure ignored root .env using the secure utility\n.venv/Scripts/python scripts/configure_environment.py --password`,
  },
  architecture: {
    title: "Small pieces. One evidence pipeline.",
    body: "The browser talks to a versioned FastAPI API. Uploads are validated and stored with generated UUID filenames. PostgreSQL is the production-oriented store; SQLite supports native single-user development. A separate worker claims database jobs with compare-and-swap updates and commits results only while its lease is valid. Native pypdf and optional Docling consume the same canonical page schema.",
    code: `Browser → API → Database job\n                   ↓\n            Leased local worker\n                   ↓\n  PDF → Pages → Chunks → Retrieval\n                   ↓\n   Baseline / Online providers → Evidence verification\n                   ↓\n       Immutable results + review history`,
  },
  api: {
    title: "An API for the whole review loop.",
    body: "Interactive OpenAPI documentation is available at http://127.0.0.1:8000/docs when the API is running. Uploading registers a PDF. Processing enqueues a durable job and returns immediately. Poll job state, then inspect extractions. Reviews append new records; they never overwrite the original machine output.",
    code: `POST /api/v1/documents                 # multipart PDF\nPOST /api/v1/documents/{id}/process     # parser + provider\nGET  /api/v1/jobs/{id}\nGET  /api/v1/documents/{id}/extractions\nPATCH /api/v1/extractions/{id}/review\nGET  /api/v1/documents/{id}/exports/json\nGET  /api/v1/documents/{id}/exports/csv`,
  },
  evaluation: {
    title: "Scores with a paper trail.",
    body: "Official CUAD training and test documents remain separate. Validation assignment is stable by document hash and derives exclusively from training. Baseline evaluation covers all 102 official test contracts. Qwen has separate disclosed validation runs and remains experimental. Category metrics and configurations are published; raw predictions and source contracts remain local. This is not an official reproduction of CUAD benchmark scoring.",
    code: `python datasets/scripts/acquire.py\n$env:PYTHONPATH='apps/api'\n.venv/Scripts/python evaluation/scripts/resumable.py --provider baseline --profile full-test\n\n# Online runs use private provider keys and explicit consent\n.venv/Scripts/python scripts/online_benchmark.py configuration.json --max-units 1\n\n# Complete aggregates and per-category metrics\nreports/evaluations/runs/`,
  },
};
export function generateStaticParams() {
  return Object.keys(entries).map((slug) => ({ slug }));
}
export default async function DocPage({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  const entry = entries[slug];
  return (
    <article className="wrap section prose">
      <Link href="/docs" className="text-link">
        Documentation index
      </Link>
      <p className="eyebrow" style={{ marginTop: 35 }}>
        {slug.toUpperCase()}
      </p>
      <h1 className="page-title">{entry.title}</h1>
      <p className="lede">{entry.body}</p>
      <pre className="code-panel" style={{ padding: 25 }}>
        {entry.code}
      </pre>
      <h2>Verification and limits</h2>
      <p>
        See the repository’s PROJECT_STATUS.md for commands actually executed,
        results and environment blockers. The presence of an adapter or setup
        command does not mean that the corresponding service has passed
        integration testing.
      </p>
    </article>
  );
}
