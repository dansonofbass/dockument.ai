import csv
import hashlib
import io
import json
import os
from typing import Literal
from uuid import uuid4

from fastapi import Depends, FastAPI, File, Header, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from .db import Document, Job, Result, Review, Session
from .domains.extensions import FEATURES
from .parsing import MAX_BYTES, inspect_pdf
from .providers import OllamaProvider
from .registry import ROOT, categories
from .schemas import ReviewInput
from .storage import LocalStorage
from .workers import cache_key


def authorize(authorization: str | None = Header(default=None), origin: str | None = Header(default=None)):
    if origin and origin not in {"http://localhost:3000", "http://127.0.0.1:3000"}:
        raise HTTPException(403, "Origin is not permitted")
    expected = os.getenv("API_TOKEN")
    if expected:
        import secrets

        if not secrets.compare_digest(authorization or "", f"Bearer {expected}"):
            raise HTTPException(401, "Bearer token required")


app = FastAPI(title="dockument.ai", version="0.1.0", dependencies=[Depends(authorize)])
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)
PREFIX = "/api/v1"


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
    return {"status": "ok", "version": "0.1.0"}


@app.get(PREFIX + "/readiness")
def readiness():
    with Session() as db:
        db.execute(select(1))
    return {"database": True, "ollama_model": OllamaProvider().available()}


@app.get(PREFIX + "/capabilities")
def capabilities():
    import importlib.util

    return {
        "features": FEATURES,
        "providers": ["baseline", "ollama"],
        "parsers": ["auto", "pypdf", "docling"],
        "docling_installed": importlib.util.find_spec("docling") is not None,
        "mode": "local-single-user",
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
        db.delete(doc)
    LocalStorage().delete(identifier)


@app.get(PREFIX + "/documents/{identifier}/file")
def original(identifier: str):
    with Session() as db:
        get_document(db, identifier)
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
    provider: Literal["baseline", "ollama"] = "ollama"
    retry: bool = False


@app.post(PREFIX + "/documents/{identifier}/process", status_code=202)
def process(identifier: str, config: ProcessInput):
    configuration = {
        "parser": config.parser,
        "provider": config.provider,
        "model": os.getenv("OLLAMA_MODEL", "qwen2.5:0.5b") if config.provider == "ollama" else None,
        "model_digest": OllamaProvider().digest() if config.provider == "ollama" else None,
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
                    "ollama": "experimental",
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
