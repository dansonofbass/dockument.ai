import csv
import hashlib
import io
import json
import os
from typing import Literal
from uuid import uuid4

from fastapi import Depends, FastAPI, File, Header, HTTPException, Request, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, Response
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from .admin_settings import get_settings
from .auth import current_admin
from .auth import readiness as admin_readiness
from .config import enabled, hosted, production
from .control_api import router as control_router
from .control_db import BenchmarkRun, PrivateDocumentFile
from .db import Document, Job, Result, Review, Session
from .domains.extensions import FEATURES
from .early_access import router as early_access_router
from .online import OnlineProvider, ProviderError, credential
from .parsing import MAX_BYTES, inspect_pdf
from .registry import ROOT, categories
from .schemas import ReviewInput
from .storage import LocalStorage
from .workers import cache_key


def authorize(
    request: Request,
    authorization: str | None = Header(default=None),
    origin: str | None = Header(default=None),
):
    if request.url.path == "/api/v1/early-access":
        return  # Validated, origin-checked and durably throttled by its own handler.
    if request.url.path.startswith(("/api/v1/public/", "/api/v1/auth/", "/api/v1/admin/")):
        return  # New routes independently enforce their own explicit policy.
    allowed = {os.getenv("APP_BASE_URL", "http://localhost:3000").rstrip("/")}
    if not production():
        allowed |= {"http://localhost:3000", "http://127.0.0.1:3000"}
    if origin and origin not in allowed:
        raise HTTPException(403, "Origin is not permitted")
    if request.url.path in {
        "/api/v1/health",
        "/api/v1/readiness",
        "/api/v1/capabilities",
        "/api/v1/schemas",
        "/api/v1/schemas/contracts",
        "/api/v1/evaluations",
    } or request.url.path.startswith("/api/v1/evaluations/"):
        return
    expected = os.getenv("API_TOKEN")
    if expected and not hosted():
        import secrets

        if secrets.compare_digest(authorization or "", f"Bearer {expected}"):
            return
        raise HTTPException(401, "Bearer token required")
    if enabled("LEGACY_LOCAL_OPEN") and not production():
        return  # Explicit trusted-local compatibility only; never enabled in production.
    current_admin(request, mutation=request.method not in {"GET", "HEAD", "OPTIONS"})


app = FastAPI(title="dockument.ai", version="3.0.0", dependencies=[Depends(authorize)])
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        os.getenv("APP_BASE_URL", "http://localhost:3000"),
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]
    if not production()
    else [os.getenv("APP_BASE_URL", "")],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type", "X-CSRF-Token"],
)
app.include_router(control_router)
app.include_router(early_access_router)
PREFIX = "/api/v1"


@app.exception_handler(RequestValidationError)
async def invalid_request(request: Request, error: RequestValidationError):
    # FastAPI's default errors can echo body values, including a malformed secret field.
    return JSONResponse(
        status_code=422,
        content={
            "detail": "Invalid request data",
            "errors": [{"location": list(item["loc"]), "type": item["type"]} for item in error.errors()],
        },
    )


@app.middleware("http")
async def bounded_control_requests(request: Request, call_next):
    # Production is always a showcase. Local developers must explicitly opt in
    # to the preserved engine; API tokens/admin cookies cannot bypass this boundary.
    if (production() or enabled("SHOWCASE_ONLY", True)) and request.url.path not in {
        "/api/v1/health", "/api/v1/early-access"
    }:
        return JSONResponse(status_code=410, content={"detail": "Analysis is unavailable on the public showcase"})
    if request.url.path == "/api/v1/early-access":
        chunks, size = [], 0
        async for chunk in request.stream():
            size += len(chunk)
            if size > 16 * 1024:
                return JSONResponse(status_code=413, content={"detail": "Submission is too large"})
            chunks.append(chunk)
        request._body = b"".join(chunks)
    limit = 4 * 1024**2 if hosted() else 21 * 1024**2
    try:
        if int(request.headers.get("content-length", "0")) > limit:
            return JSONResponse(status_code=413, content={"detail": "Request exceeds configured size limit"})
    except ValueError:
        return JSONResponse(status_code=400, content={"detail": "Invalid content length"})
    response = await call_next(request)
    if request.url.path.startswith(("/api/v1/admin/", "/api/v1/auth/", "/api/v1/public/", "/api/v1/early-access")):
        response.headers["Cache-Control"] = "no-store"
    return response


def get_document(db, identifier):
    doc = db.get(Document, identifier)
    if not doc:
        raise HTTPException(404, "Document not found")
    return doc


def serialize_job(job):
    return {
        "id": job.id,
        "document_id": job.document_id,
        "state": job.state,
        "stage": job.stage,
        "attempts": job.attempts,
        "error": job.error,
        "config": job.config,
    }


def document_payload(db, doc):
    job = db.scalar(select(Job).where(Job.document_id == doc.id).order_by(Job.created_at.desc()))
    return {
        "id": doc.id,
        "filename": doc.filename,
        "checksum": doc.checksum,
        "page_count": doc.page_count,
        "created_at": doc.created_at.isoformat(),
        "job": serialize_job(job) if job else None,
    }


@app.get(PREFIX + "/health")
def health():
    return {"status": "ok", "version": "3.0.0"}


@app.get(PREFIX + "/readiness")
def readiness():
    with Session() as db:
        db.execute(select(1))
    return {
        "database": True,
        "durable_database": os.getenv("DATABASE_URL", "").startswith("postgresql"),
        "administrator_ready": admin_readiness()[0],
        "inference": "online providers; explicit connection test required",
    }


@app.get(PREFIX + "/capabilities")
def capabilities():
    import importlib.util

    return {
        "features": FEATURES,
        "providers": ["baseline", "gemini", "groq", "openrouter"],
        "parsers": ["auto", "pypdf", "docling"],
        "docling_installed": importlib.util.find_spec("docling") is not None,
        "mode": os.getenv("DEPLOYMENT_MODE", "local"),
        "max_bytes": MAX_BYTES,
        "max_pages": 100,
    }


@app.post(PREFIX + "/documents", status_code=201)
async def upload(file: UploadFile = File()):  # noqa: B008 - FastAPI dependency declaration
    data = await file.read(MAX_BYTES + 1)
    try:
        reader = inspect_pdf(data)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    checksum = hashlib.sha256(data).hexdigest()
    with Session.begin() as db:
        old = db.scalar(select(Document).where(Document.checksum == checksum))
        if old:
            if not hosted() and not LocalStorage().path(old.id).exists():
                LocalStorage().put(old.id, data)
            return document_payload(db, old)
        identifier = str(uuid4())
        filename = (file.filename or "contract.pdf").replace("\\", "/").split("/")[-1][:255]
        doc = Document(id=identifier, filename=filename, checksum=checksum, page_count=len(reader.pages))
        storage = LocalStorage()
        storage.put(identifier, data)
        try:
            db.add(doc)
            db.flush()
        except IntegrityError:
            storage.delete(identifier)
            raise HTTPException(409, "Concurrent duplicate upload; refresh documents")
        return document_payload(db, doc)


@app.get(PREFIX + "/documents")
def documents(q: str = "", offset: int = 0, limit: int = 30):
    with Session() as db:
        query = (
            select(Document)
            .where(Document.filename.contains(q[:200], autoescape=True))
            .order_by(Document.created_at.desc())
        )
        return [
            document_payload(db, d)
            for d in db.scalars(query.offset(max(0, offset)).limit(max(1, min(limit, 100))))
        ]


@app.get(PREFIX + "/documents/{identifier}")
def document(identifier: str):
    with Session() as db:
        doc = get_document(db, identifier)
        return {**document_payload(db, doc), "canonical": doc.canonical}


@app.delete(PREFIX + "/documents/{identifier}", status_code=204)
def delete(identifier: str):
    with Session.begin() as db:
        doc = get_document(db, identifier)
        if db.scalar(select(Job.id).where(Job.document_id == identifier, Job.state == "running")):
            raise HTTPException(409, "Cancel active processing before deleting")
        private_runs = list(
            db.scalars(
                select(BenchmarkRun).where(
                    BenchmarkRun.configuration["document_id"].as_string() == identifier
                )
            )
        )
        if any(r.state in {"running", "queued"} for r in private_runs):
            raise HTTPException(409, "Cancel private document runs before deleting")
        for run in private_runs:
            db.delete(run)
        db.delete(doc)
    LocalStorage().delete(identifier)


@app.get(PREFIX + "/documents/{identifier}/file")
def original(identifier: str):
    with Session() as db:
        get_document(db, identifier)
        if not LocalStorage().path(identifier).exists():
            artifact = db.get(PrivateDocumentFile, identifier)
            if artifact is not None:
                return Response(
                    artifact.data,
                    media_type="application/pdf",
                    headers={
                        "Content-Disposition": 'inline; filename="contract.pdf"',
                        "Cache-Control": "no-store",
                    },
                )
            raise HTTPException(404, "Original PDF is unavailable; upload an authorized copy again")
    return FileResponse(
        LocalStorage().path(identifier),
        media_type="application/pdf",
        headers={
            "Content-Disposition": 'inline; filename="contract.pdf"',
            "X-Content-Type-Options": "nosniff",
        },
    )


@app.get(PREFIX + "/documents/{identifier}/pages")
def pages(identifier: str):
    with Session() as db:
        doc = get_document(db, identifier)
        return doc.canonical.get("pages", []) if doc.canonical else []


class ProcessInput(BaseModel):
    parser: Literal["auto", "pypdf", "docling"] = "auto"
    provider: Literal["baseline", "gemini", "groq", "openrouter"] = "baseline"
    retry: bool = False
    consent: bool = False
    model: str | None = None


@app.post(PREFIX + "/documents/{identifier}/process", status_code=202)
def process(identifier: str, config: ProcessInput):
    if hosted():
        raise HTTPException(
            409, "Use bounded admin benchmark units or the transient BYOK workspace on Vercel"
        )
    settings = get_settings()
    model = config.model or settings["model"]
    metadata = {}
    if config.provider != "baseline":
        if not config.consent or not model:
            raise HTTPException(422, "Select a model and explicitly consent to provider transmission")
        provider = None
        try:
            provider = OnlineProvider(config.provider, credential(config.provider, "admin"))
            metadata = provider.enforce_model(
                model, provider.discover(), settings["approved_free_models"], config.consent
            )
        except ProviderError as exc:
            raise HTTPException(422, exc.code.replace("_", " ")) from None
        finally:
            if provider:
                provider.close()
    configuration = {
        "parser": config.parser,
        "provider": config.provider,
        "model": model if config.provider != "baseline" else None,
        "extraction": settings["extraction"],
        "consent": config.consent,
        "model_metadata": metadata,
    }
    with Session.begin() as db:
        doc = get_document(db, identifier)
        key = cache_key(doc.checksum, configuration)
        job = db.scalar(select(Job).where(Job.cache_key == key))
        if job:
            if config.retry and job.state in {"failed", "cancelled"}:
                from .db import now

                job.state, job.stage, job.attempts, job.error = "queued", "queued", 0, None
                job.available_at = now()
            return serialize_job(job)
        job = Job(
            id=str(uuid4()),
            document_id=identifier,
            cache_key=key,
            config=configuration,
            state="queued",
            stage="queued",
            attempts=0,
        )
        db.add(job)
        try:
            db.flush()
        except IntegrityError:
            raise HTTPException(409, "Concurrent processing request; retry to retrieve existing job")
        return serialize_job(job)


@app.get(PREFIX + "/jobs/{identifier}")
def job_status(identifier: str):
    with Session() as db:
        job = db.get(Job, identifier)
        if not job:
            raise HTTPException(404, "Job not found")
        return serialize_job(job)


@app.post(PREFIX + "/jobs/{identifier}/cancel")
def cancel(identifier: str):
    with Session.begin() as db:
        job = db.get(Job, identifier)
        if not job:
            raise HTTPException(404, "Job not found")
        if job.state in {"queued", "running"}:
            job.state, job.stage, job.lease = "cancelled", "cancelled", None
        return serialize_job(job)


def extraction_payload(db, result):
    reviews = list(
        db.scalars(select(Review).where(Review.result_id == result.id).order_by(Review.created_at, Review.id))
    )
    return {
        "id": result.id,
        "job_id": result.job_id,
        **result.payload,
        "reviews": [{"id": r.id, "created_at": r.created_at.isoformat(), **r.payload} for r in reviews],
    }


@app.get(PREFIX + "/documents/{identifier}/extractions")
def extractions(identifier: str):
    with Session() as db:
        get_document(db, identifier)
        return [
            extraction_payload(db, r)
            for r in db.scalars(select(Result).where(Result.document_id == identifier))
        ]


@app.patch(PREFIX + "/extractions/{identifier}/review", status_code=201)
def review(identifier: str, payload: ReviewInput):
    with Session.begin() as db:
        result = db.get(Result, identifier)
        if not result:
            raise HTTPException(404, "Extraction not found")
        record = Review(id=str(uuid4()), result_id=identifier, payload=payload.model_dump())
        db.add(record)
        db.flush()
        return extraction_payload(db, result)


def csv_safe(value):
    text = str(value)
    return "'" + text if text.lstrip().startswith(("=", "+", "-", "@", "\t", "\r")) else text


@app.get(PREFIX + "/documents/{identifier}/exports/{format}")
def export(identifier: str, format: Literal["json", "csv"]):
    records = extractions(identifier)
    headers = {"Content-Disposition": f'attachment; filename="extractions.{format}"'}
    if format == "json":
        return Response(
            json.dumps({"schema_version": "1.0", "document_id": identifier, "results": records}),
            media_type="application/json",
            headers=headers,
        )
    stream = io.StringIO(newline="")
    writer = csv.writer(stream)
    writer.writerow(
        ["category", "machine_status", "machine_value", "review_status", "review_value", "note", "pages"]
    )
    for record in records:
        latest = record["reviews"][-1] if record["reviews"] else {}
        writer.writerow(
            [
                csv_safe(x)
                for x in [
                    record["category"],
                    record["status"],
                    " | ".join(v["normalized_value"] for v in record["values"]),
                    latest.get("status", "pending"),
                    latest.get("normalized_value", ""),
                    latest.get("note", ""),
                    ",".join(str(e["page"]) for v in record["values"] for e in v["evidence"]),
                ]
            ]
        )
    return Response(stream.getvalue(), media_type="text/csv", headers=headers)


@app.get(PREFIX + "/schemas")
@app.get(PREFIX + "/schemas/contracts")
def schema():
    from .extraction import BASELINE_TERMS

    return {
        "version": "1.1",
        "categories": [
            {
                **c,
                "support": {
                    "baseline": c["name"] in BASELINE_TERMS,
                    "online": "source-ID selection; semantic quality requires review",
                    "scope": "source-backed evidence excerpts; human review required",
                },
            }
            for c in categories()
        ],
    }


@app.get(PREFIX + "/evaluations")
def evaluations():
    report = ROOT / "reports/evaluations/latest.json"
    reports = [json.loads(report.read_text(encoding="utf-8"))] if report.exists() else []
    for saved in sorted((ROOT / "reports/evaluations/runs").glob("*/summary.json")):
        data = json.loads(saved.read_text(encoding="utf-8"))
        if data.get("complete"):
            reports.append(data)
    return reports


@app.get(PREFIX + "/evaluations/{identifier}")
def evaluation(identifier: str):
    reports = evaluations()
    report = next((r for r in reports if r["id"] == identifier), None)
    if report is None:
        raise HTTPException(404, "Evaluation not found")
    return report
