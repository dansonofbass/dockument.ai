"""Distinct admin and BYOK policies. All private endpoints authorize independently."""

import csv
import hashlib
import io
import os
from datetime import timedelta
from typing import Literal
from uuid import uuid4

from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel, ConfigDict, Field, SecretStr, ValidationError
from sqlalchemy import delete, func, select

from . import auth, benchmarks
from .admin_settings import SettingsInput, get_settings, save_settings
from .aggregate_import import AggregateImport, import_aggregate
from .config import number, production
from .control_db import (
    AdminSession,
    AuditEvent,
    BenchmarkRun,
    DocumentRunReview,
    ModelCatalog,
    PrivateDocumentFile,
    UsageEvent,
)
from .dataset_inputs import available_profiles
from .db import Document, Session, now
from .eligibility import metadata as eligibility_metadata
from .eligibility import public_approvals
from .online import PROVIDERS, OnlineProvider, ProviderError, credential
from .parsing import inspect_pdf, page
from .registry import categories
from .schemas import CanonicalDocument, ReviewInput
from .selections import ExtractionConfig, prompt, resolve, selection_schema

router = APIRouter(prefix="/api/v1")


def owner(request: Request):
    return auth.current_admin(request, mutation=request.method not in {"GET", "HEAD", "OPTIONS"})


def provider_error(error: ProviderError):
    explanations = {
        "model_pricing_unknown": "This exact model has no verified free-tier entry. Select an eligible model or ask the owner to review its official pricing. Your key authenticated; generation was not started.",
        "paid_model_blocked": "This model has documented paid pricing and is blocked. Choose a verified free-tier model; account acknowledgement does not authorize charges.",
        "model_not_contract_compatible": "This model is not compatible with text contract extraction. Select an eligible text model.",
        "account_eligibility_acknowledgement_required": "Confirm that your provider account is eligible for the model's documented free tier before sending document text.",
        "quota_exhausted": "Provider quota is exhausted. Completed results are preserved; resume after quota resets or explicitly select another eligible provider/model.",
        "provider_output_token_limit": "The provider rejected the expected output allowance. Retry the remaining categories with smaller groups and the reported lower output limit; completed results are preserved.",
    }
    status = (
        429
        if error.code in {"rate_limited", "quota_exhausted", "concurrency_limit"}
        else (403 if error.code == "free_tier_not_verified" else 422)
    )
    raise HTTPException(
        status,
        {
            "message": explanations.get(error.code, error.code.replace("_", " ")),
            "code": error.code,
            "generation_requests": error.requests,
            "usage": error.usage,
            "seconds": error.seconds,
            "retry_after": error.retry_after,
            "suggested_output_tokens": error.suggested_output_tokens,
            "successful_requests": error.successful_requests,
            "failed_requests": error.failed_requests,
            "request_outcomes": error.request_outcomes,
        },
        headers={"Retry-After": str(error.retry_after)} if error.retry_after else None,
    )


class StrictBody(BaseModel):
    model_config = ConfigDict(extra="forbid")


class LoginBody(StrictBody):
    username: str = Field(min_length=1, max_length=100)
    password: SecretStr = Field(min_length=1, max_length=1024)


@router.post("/auth/login")
def login(request: Request, payload: LoginBody):
    token = auth.login(request, payload.username, payload.password.get_secret_value())
    response = JSONResponse(
        {"username": os.getenv("ADMIN_USERNAME", "ADMIN"), "csrf_token": auth.csrf_token(token)}
    )
    response.set_cookie(
        auth.COOKIE,
        token,
        max_age=number("ADMIN_SESSION_MAX_AGE_SECONDS", 28800, 300, 86400),
        httponly=True,
        secure=production(),
        samesite="strict",
        path="/",
    )
    response.headers["Cache-Control"] = "no-store"
    return response


@router.get("/auth/session")
def session(request: Request):
    return auth.current_admin(request)


@router.post("/auth/logout", dependencies=[Depends(owner)])
def logout(request: Request):
    with Session.begin() as db:
        db.execute(
            delete(AdminSession).where(
                AdminSession.token_hash == auth.token_digest(request.cookies.get(auth.COOKIE, ""))
            )
        )
    response = JSONResponse({"logged_out": True})
    response.delete_cookie(auth.COOKIE, path="/", secure=production(), httponly=True, samesite="strict")
    return response


@router.get("/admin/overview", dependencies=[Depends(owner)])
def overview():
    settings = get_settings()
    with Session() as db:
        recent = list(db.scalars(select(BenchmarkRun).order_by(BenchmarkRun.created_at.desc()).limit(10)))
        events = list(db.scalars(select(UsageEvent).order_by(UsageEvent.created_at.desc()).limit(1000)))
        count = db.scalar(
            select(func.count()).select_from(BenchmarkRun).where(BenchmarkRun.state == "completed")
        )
        processed = db.scalar(
            select(func.count()).select_from(Document).where(Document.canonical.is_not(None))
        )
    return {
        "providers": {key: bool(os.getenv(value["key"])) for key, value in PROVIDERS.items()},
        "active_provider": settings["provider"],
        "active_model": settings["model"] or None,
        "completed_benchmarks": count,
        "processed_documents": processed,
        "recent_benchmarks": [
            {"id": r.id, "state": r.state, "profile": r.configuration.get("profile")} for r in recent
        ],
        "generation_requests": sum(e.payload.get("requests", 0) for e in events),
        "reported_tokens": sum(e.payload.get("usage", {}).get("total_tokens") or 0 for e in events),
        "usage_scope": "latest 1000 recorded admin events",
        "deployment_mode": os.getenv("DEPLOYMENT_MODE", "local"),
        "dataset_profiles": available_profiles(),
        "settings": settings,
        "connection_status": "Test each configured provider; key presence alone is not verification",
    }


@router.get("/admin/settings", dependencies=[Depends(owner)])
def settings_get():
    return get_settings()


@router.put("/admin/settings", dependencies=[Depends(owner)])
def settings_put(payload: SettingsInput):
    try:
        return save_settings(payload)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from None


@router.get("/admin/providers", dependencies=[Depends(owner)])
def providers_get():
    with Session() as db:
        result = []
        for name, metadata in PROVIDERS.items():
            catalog = db.get(ModelCatalog, name)
            result.append(
                {
                    "id": name,
                    "configured": bool(os.getenv(metadata["key"])),
                    "key_link": metadata["keys"],
                    "privacy": metadata["privacy"],
                    "catalog": {
                        **catalog.payload,
                        "models": [
                            eligibility_metadata(name, m, get_settings()["approved_free_models"])
                            for m in catalog.payload.get("models", [])
                        ],
                    }
                    if catalog
                    else None,
                    "cache_expires_at": catalog.expires_at.isoformat() if catalog else None,
                }
            )
    return result


@router.post("/admin/providers/{provider}/refresh", dependencies=[Depends(owner)])
def provider_refresh(provider: str):
    client = None
    try:
        client = OnlineProvider(provider, credential(provider, "admin"))
        result = client.connection()
        with Session.begin() as db:
            row = db.get(ModelCatalog, provider)
            if not row:
                row = ModelCatalog(provider=provider, payload={}, expires_at=now())
                db.add(row)
            row.payload, row.expires_at = result, now() + timedelta(hours=1)
            db.add(AuditEvent(id=str(uuid4()), action="provider_test", detail=provider + ":authenticated"))
        return result
    except ProviderError as exc:
        provider_error(exc)
    finally:
        if client:
            client.close()


@router.get("/admin/logs", dependencies=[Depends(owner)])
def logs():
    with Session() as db:
        events = db.scalars(select(AuditEvent).order_by(AuditEvent.created_at.desc()).limit(100))
        return [
            {"id": e.id, "action": e.action, "detail": e.detail, "created_at": e.created_at.isoformat()}
            for e in events
        ]


@router.get("/admin/usage", dependencies=[Depends(owner)])
def usage():
    with Session() as db:
        rows = db.scalars(select(UsageEvent).order_by(UsageEvent.created_at.desc()).limit(100))
        return [
            {
                "provider": r.provider,
                "requested_model": r.requested_model,
                "resolved_model": r.resolved_model,
                "upstream_provider": r.upstream_provider,
                "created_at": r.created_at.isoformat(),
                **r.payload,
            }
            for r in rows
        ]


@router.get("/admin/benchmarks", dependencies=[Depends(owner)])
def benchmark_list():
    with Session() as db:
        rows = list(db.scalars(select(BenchmarkRun).order_by(BenchmarkRun.created_at.desc()).limit(100)))
        return [
            {
                "id": r.id,
                "state": r.state,
                "configuration": r.configuration,
                "metrics": r.metrics,
                "created_at": r.created_at.isoformat(),
            }
            for r in rows
        ]


@router.post("/admin/import", dependencies=[Depends(owner)])
def aggregate_import(payload: AggregateImport):
    try:
        return import_aggregate(payload)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from None


@router.post("/admin/benchmarks/estimate", dependencies=[Depends(owner)])
def benchmark_estimate(payload: benchmarks.BenchmarkCreate):
    return benchmarks.estimate(payload)


@router.post("/admin/benchmarks", dependencies=[Depends(owner)])
def benchmark_create(payload: benchmarks.BenchmarkCreate):
    try:
        return benchmarks.create(payload)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from None


@router.get("/admin/benchmarks/{identifier}", dependencies=[Depends(owner)])
def benchmark_get(identifier: str):
    try:
        return benchmarks.details(identifier)
    except ValueError:
        raise HTTPException(404, "Benchmark not found") from None


class BudgetInput(StrictBody):
    max_requests: int = Field(ge=1, le=1000)
    max_tokens: int = Field(ge=1000, le=5000000)


@router.put("/admin/benchmarks/{identifier}/budgets", dependencies=[Depends(owner)])
def benchmark_budgets(identifier: str, payload: BudgetInput):
    with Session.begin() as db:
        run = db.get(BenchmarkRun, identifier, with_for_update=True)
        if not run or run.state not in {"draft", "paused", "quota_exhausted", "partially_completed"}:
            raise HTTPException(409, "Pause a nonterminal executable run before changing budgets")
        if (
            run.configuration.get("aggregate_only")
            or payload.max_requests < run.requests_reserved
            or payload.max_tokens < run.tokens_reserved
        ):
            raise HTTPException(422, "Budgets cannot be below already reserved usage")
        run.request_budget, run.token_budget = payload.max_requests, payload.max_tokens
        db.add(
            AuditEvent(
                id=str(uuid4()),
                action="benchmark_budget_changed",
                detail=f"{identifier};requests={payload.max_requests};tokens={payload.max_tokens}",
            )
        )
    return benchmarks.details(identifier)


@router.post("/admin/benchmarks/{identifier}/{action}", dependencies=[Depends(owner)])
def benchmark_action(identifier: str, action: str):
    try:
        return benchmarks.step(identifier) if action == "step" else benchmarks.control(identifier, action)
    except ProviderError as exc:
        provider_error(exc)
    except ValueError as exc:
        raise HTTPException(409, str(exc)) from None


@router.get("/admin/benchmarks/{identifier}/export/{format}", dependencies=[Depends(owner)])
def benchmark_export(identifier: str, format: Literal["json", "csv", "markdown"]):
    run = benchmark_get(identifier)
    aggregate = {
        key: run[key]
        for key in [
            "id",
            "state",
            "config_hash",
            "configuration",
            "metrics",
            "progress",
            "created_at",
            "finished_at",
        ]
    }
    if format == "json":
        return JSONResponse(
            aggregate, headers={"Content-Disposition": 'attachment; filename="benchmark.json"'}
        )
    rows = [
        {
            "model": model,
            "split": run["configuration"].get("split"),
            "state": run["state"],
            **{k: v for k, v in metrics.items() if not isinstance(v, dict)},
        }
        for model, metrics in run["metrics"].items()
    ]
    if format == "markdown":
        text = "| Model | Split | State | Presence F1 | Questions |\n| --- | --- | --- | --- | --- |\n"
        text += "\n".join(
            f"| {r['model']} | {r['split']} | {r['state']} | {r.get('f1')} | {r.get('questions')} |"
            for r in rows
        )
        return Response(
            text,
            media_type="text/markdown",
            headers={"Content-Disposition": 'attachment; filename="benchmark.md"'},
        )
    stream = io.StringIO()
    if rows:
        writer = csv.DictWriter(stream, fieldnames=sorted({key for row in rows for key in row}))
        writer.writeheader()
        writer.writerows(
            {
                k: "'" + str(v) if str(v).lstrip().startswith(("=", "+", "-", "@")) else v
                for k, v in row.items()
            }
            for row in rows
        )
    return Response(
        stream.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="benchmark.csv"'},
    )


class ProviderBody(StrictBody):
    provider: Literal["gemini", "groq", "openrouter"]
    api_key: SecretStr = Field(min_length=8, max_length=1024)


@router.post("/public/providers/test")
def public_connection(request: Request, payload: ProviderBody):
    auth.validate_origin(request)
    client = None
    try:
        client = OnlineProvider(
            payload.provider, credential(payload.provider, "public", payload.api_key.get_secret_value())
        )
        result = client.connection()
        # No administrator key, account catalog or private configuration participates.
        return result
    except ProviderError as exc:
        provider_error(exc)
    finally:
        if client:
            client.close()


@router.get("/public/policy")
def public_policy():
    return {
        "providers": [
            {"id": name, "key_link": value["keys"], "privacy": value["privacy"]}
            for name, value in PROVIDERS.items()
        ],
        "categories": categories(),
        "hosted_scan_support": False,
        "limits": {"max_bytes": 3 * 1024**2, "max_pages": 20, "max_canonical_chars": 100000},
        "credential_policy": "User key in short-lived memory only; never administrator fallback",
        "billing_notice": "Model-list access does not prove account free-tier eligibility. Unknown pricing is blocked without owner review; application policy cannot override provider billing terms.",
    }


@router.post("/public/parse")
async def public_parse(request: Request, file: UploadFile = File()):  # noqa: B008
    auth.validate_origin(request)
    data = await file.read(3 * 1024**2 + 1)
    if len(data) > 3 * 1024**2:
        raise HTTPException(413, "Hosted/transient PDFs are limited to 3 MiB")
    try:
        reader = inspect_pdf(data)
        if len(reader.pages) > 20:
            raise ValueError("Transient PDFs are limited to 20 pages")
        pages = [page(i + 1, p.extract_text() or "") for i, p in enumerate(reader.pages)]
        if any(len(p.text.strip()) < 40 for p in pages):
            raise ValueError(
                "Scanned/sparse PDFs need the optional self-hosted OCR workflow; hosted OCR is not enabled"
            )
        if sum(len(p.text) for p in pages) > 100000:
            raise ValueError("PDF text exceeds the bounded hosted context limit")
        return CanonicalDocument(
            id=str(uuid4()),
            filename=(file.filename or "contract.pdf").replace("\\", "/").split("/")[-1][:255],
            checksum=hashlib.sha256(data).hexdigest(),
            pages=pages,
            parser="pypdf",
            route_reason="Explicit transient native-PDF parse; no external provider transmission",
        ).model_dump()
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from None


class PublicExtract(ProviderBody):
    model: str = Field(min_length=1, max_length=150)
    document: CanonicalDocument
    category_ids: list[str] = Field(min_length=1, max_length=12)
    config: ExtractionConfig = Field(default_factory=ExtractionConfig)
    consent: Literal[True]
    free_tier_acknowledged: bool = False


@router.post("/public/extract")
def public_extract(request: Request, payload: PublicExtract):
    auth.validate_origin(request)
    if len(payload.document.pages) > 20 or sum(len(p.text) for p in payload.document.pages) > 100000:
        raise HTTPException(413, "Document exceeds hosted limits")
    block_ids = set()
    if not payload.document.pages or [p.number for p in payload.document.pages] != list(
        range(1, len(payload.document.pages) + 1)
    ):
        raise HTTPException(422, "Invalid canonical page sequence")
    for p in payload.document.pages:
        if len(p.blocks) > 2000 or p.tables:
            raise HTTPException(422, "Unsupported canonical block count or tables")
        for b in p.blocks:
            if (
                b.id in block_ids
                or len(b.id) > 100
                or not 0 <= b.start < b.end <= len(p.text)
                or p.text[b.start : b.end] != b.text
                or b.bbox is not None
            ):
                raise HTTPException(422, "Invalid transient canonical source block")
            block_ids.add(b.id)
    known = {c["id"] for c in categories()}
    if len(set(payload.category_ids)) != len(payload.category_ids) or not set(payload.category_ids) <= known:
        raise HTTPException(422, "Select unique official category IDs")
    client = None
    result = None
    try:
        client = OnlineProvider(
            payload.provider, credential(payload.provider, "public", payload.api_key.get_secret_value())
        )
        # Metadata is fetched with this caller's credential; no admin credential or catalog fallback.
        models = client.discover()
        metadata = client.enforce_model(
            payload.model, models, public_approvals(), payload.free_tier_acknowledged
        )
        text, supplied = prompt(payload.document, payload.category_ids, payload.config)
        result = client.generate(
            payload.model,
            text,
            selection_schema(payload.category_ids, payload.config.evidence_method),
            payload.config.output_tokens,
            payload.config.temperature,
            metadata["structured_output"],
            payload.config.timeout_seconds,
        )
        values = resolve(
            payload.document,
            payload.category_ids,
            supplied,
            result.output,
            payload.provider + ":" + payload.model,
        )
        return {
            "results": [v.model_dump() for v in values],
            "requested_model": result.requested_model,
            "structured_output_mode": result.structured_output_mode,
            "requested_output_tokens": result.requested_output_tokens,
            "effective_output_tokens": result.effective_output_tokens,
            "output_adjustments": result.adjustments,
            "successful_requests": result.successful_requests,
            "failed_requests": result.failed_requests,
            "request_outcomes": result.request_outcomes,
            "resolved_model": result.resolved_model,
            "upstream_provider": result.upstream_provider,
            "usage": result.usage,
            "seconds": result.seconds,
            "requests": result.requests,
            "retries": result.retries,
            "rate_limit": result.rate_limit,
            "cost": result.cost,
            "storage": "transient; not persisted",
            "configuration": payload.config.model_dump(),
            "source_scope": {
                "included_blocks": len(supplied),
                "available_blocks": sum(len(p.blocks) for p in payload.document.pages),
                "note": "Not found describes the disclosed excerpts; broader document absence and semantic correctness require review",
            },
        }
    except ProviderError as exc:
        provider_error(exc)
    except (ValueError, ValidationError):
        error = ProviderError("invalid_structured_selection")
        if result is not None:
            error.requests, error.usage, error.seconds = result.requests, result.usage, result.seconds
        provider_error(error)
    finally:
        if client:
            client.close()


# Hosted owner document workflow: durable bounded runs, no public owner-key proxy.
@router.post("/admin/documents/parse", dependencies=[Depends(owner)])
async def private_parse(request: Request, file: UploadFile = File()):  # noqa: B008
    data = await file.read(3 * 1024**2 + 1)
    if len(data) > 3 * 1024**2:
        raise HTTPException(
            413, "Private hosted PDFs are limited to 3 MiB; use native processing for larger inputs"
        )
    await file.seek(0)
    parsed = await public_parse(request, file)
    with Session.begin() as db:
        row = db.scalar(select(Document).where(Document.checksum == parsed["checksum"]))
        if row is None:
            row = Document(
                id=parsed["id"],
                filename=parsed["filename"],
                checksum=parsed["checksum"],
                page_count=len(parsed["pages"]),
                canonical=parsed,
            )
            db.add(row)
            db.flush()
        parsed["id"] = row.id
        row.canonical = parsed
        artifact = db.get(PrivateDocumentFile, row.id)
        if artifact is None:
            db.add(PrivateDocumentFile(document_id=row.id, data=data))
        db.add(AuditEvent(id=str(uuid4()), action="private_pdf_parsed", detail=row.id))
    return parsed


@router.get("/admin/documents/{identifier}/file", dependencies=[Depends(owner)])
def private_pdf(identifier: str):
    with Session() as db:
        artifact = db.get(PrivateDocumentFile, identifier)
        if artifact is None:
            raise HTTPException(404, "No durable PDF artifact for this document")
        return Response(
            artifact.data,
            media_type="application/pdf",
            headers={"Content-Disposition": 'inline; filename="document.pdf"', "Cache-Control": "no-store"},
        )


@router.get("/admin/document-runs", dependencies=[Depends(owner)])
def private_runs():
    return [run for run in benchmark_list() if run["configuration"].get("profile") == "private"]


@router.get("/admin/document-runs/{identifier}", dependencies=[Depends(owner)])
def private_results(identifier: str):
    run = benchmark_get(identifier)
    if run["configuration"].get("profile") != "private":
        raise HTTPException(404, "Private document run not found")
    models = {}
    for selection in run["configuration"]["models"]:
        key = selection["provider"] + ":" + selection["model"]
        saved = [
            result
            for task in run["tasks"]
            if task["model"] == key and task["state"] == "completed"
            for result in (task["result"] or {}).get("results", [])
        ]
        found_ids = {r["category"] for r in saved}
        models[key] = saved + [
            {
                "category": category,
                "status": "not_processed",
                "values": [],
                "source_verified": False,
                "requires_review": True,
                "method": key,
            }
            for category in run["configuration"]["categories"]
            if category not in found_ids
        ]
    with Session() as db:
        reviews = list(
            db.scalars(
                select(DocumentRunReview)
                .where(DocumentRunReview.run_id == identifier)
                .order_by(DocumentRunReview.created_at)
            )
        )
        document = db.get(Document, run["configuration"]["document_id"])
        return {
            **run,
            "models": models,
            "document": {"id": document.id, "filename": document.filename, "pages": document.page_count}
            if document
            else None,
            "reviews": [
                {
                    "id": r.id,
                    "model_key": r.model_key,
                    "category": r.category,
                    **r.payload,
                    "created_at": r.created_at.isoformat(),
                }
                for r in reviews
            ],
            "accuracy": "Unlabelled document: no accuracy, precision, recall or F1 claims",
        }


class PrivateReview(StrictBody):
    model_key: str = Field(min_length=1, max_length=200)
    category: str = Field(min_length=1, max_length=100)
    review: ReviewInput


@router.post("/admin/document-runs/{identifier}/reviews", dependencies=[Depends(owner)])
def private_review(identifier: str, payload: PrivateReview):
    run = private_results(identifier)
    if payload.model_key not in run["models"] or payload.category not in run["configuration"]["categories"]:
        raise HTTPException(422, "Review must reference an actual selected model and category")
    with Session.begin() as db:
        db.add(
            DocumentRunReview(
                id=str(uuid4()),
                run_id=identifier,
                model_key=payload.model_key,
                category=payload.category,
                payload=payload.review.model_dump(),
            )
        )
    return {"appended": True, "machine_output_modified": False}


@router.get("/admin/document-runs/{identifier}/export/{format}", dependencies=[Depends(owner)])
def private_export(identifier: str, format: Literal["json", "csv"]):
    run = private_results(identifier)
    if format == "json":
        return JSONResponse(
            {
                k: run[k]
                for k in [
                    "id",
                    "state",
                    "configuration",
                    "config_hash",
                    "models",
                    "reviews",
                    "progress",
                    "metrics",
                    "document",
                    "accuracy",
                ]
            },
            headers={"Content-Disposition": 'attachment; filename="private-document-results.json"'},
        )
    rows = []
    for model, results in run["models"].items():
        for result in results:
            reviews = [
                r for r in run["reviews"] if r["model_key"] == model and r["category"] == result["category"]
            ]
            latest = reviews[-1] if reviews else {}
            rows.append(
                {
                    "model": model,
                    "category": result["category"],
                    "status": result["status"],
                    "machine_value": "; ".join(v["normalized_value"] for v in result["values"]),
                    "evidence": "; ".join(
                        f"Page {e['page']}: {e['quote']}" for v in result["values"] for e in v["evidence"]
                    ),
                    "source_verified": result["source_verified"],
                    "review_status": latest.get("status", "unreviewed"),
                    "reviewed_value": latest.get("normalized_value", ""),
                    "review_note": latest.get("note", ""),
                }
            )
    stream = io.StringIO()
    if rows:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(
            {
                k: "'" + str(v) if str(v).lstrip().startswith(("=", "+", "-", "@")) else v
                for k, v in row.items()
            }
            for row in rows
        )
    return Response(
        stream.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="private-document-results.csv"'},
    )
