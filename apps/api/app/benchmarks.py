"""Durable bounded benchmark units shared by the private API and native online CLI."""

import hashlib
import json
import math
import time
from datetime import timedelta
from pathlib import Path
from statistics import median
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import func, select, update
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert

from .admin_settings import get_settings
from .control_db import BenchmarkInput, BenchmarkRun, BenchmarkTask, ExecutionLease, UsageEvent
from .dataset_inputs import PROFILES, load_inputs
from .db import DATABASE_URL, Document, Session, now
from .extraction import extract
from .online import OnlineProvider, ProviderError, credential
from .registry import REGISTRY, categories
from .schemas import CanonicalDocument
from .scoring import score, summarize
from .selections import (
    PROMPT_VERSION,
    ExtractionConfig,
    groups,
    prompt,
    resolve,
    selection_schema,
)


class ModelChoice(BaseModel):
    model_config = ConfigDict(extra="forbid")
    provider: Literal["baseline", "gemini", "groq", "openrouter"]
    model: str = Field(min_length=1, max_length=150, pattern=r"^[\w./:@-]+$")


class BenchmarkCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(default="Contract comparison", max_length=100)
    profile: Literal["synthetic", "smoke", "development", "extended", "heldout", "full-test", "private"] = (
        "synthetic"
    )
    document_id: str | None = Field(default=None, max_length=36)
    models: list[ModelChoice] = Field(min_length=1, max_length=6)
    categories: list[str] = Field(default_factory=lambda: [c["id"] for c in categories()], max_length=41)
    extraction: ExtractionConfig = Field(default_factory=ExtractionConfig)
    max_requests: int = Field(default=25, ge=1, le=1000)
    max_tokens: int = Field(default=200000, ge=1000, le=5000000)
    consent: bool = False
    free_tier_acknowledged: bool = False


def estimate(config: BenchmarkCreate):
    group_count = len(groups(config.categories, config.extraction))
    remote = sum(m.provider != "baseline" for m in config.models)
    contracts = 1 if config.profile == "private" else PROFILES[config.profile]
    return {
        "estimated": True,
        "models": len(config.models),
        "contracts": contracts,
        "contract_model_evaluations": len(config.models) * contracts,
        "generation_requests": remote * contracts * group_count,
        "approximate_token_upper_budget_per_request": config.extraction.context_chars
        + config.extraction.output_tokens
        + 4096,
        "note": "Retries and model definitions add overhead. Exact usage is recorded only when supplied by the provider.",
    }


def create(config: BenchmarkCreate):
    if any(m.provider == "baseline" and m.model != "deterministic-v1" for m in config.models):
        raise ValueError("The baseline model ID is deterministic-v1")
    if any(m.provider != "baseline" for m in config.models) and not config.consent:
        raise ValueError(
            "Explicit consent to transmit selected benchmark documents to selected providers is required"
        )
    keys = [m.provider + ":" + m.model for m in config.models]
    if len(set(keys)) != len(keys):
        raise ValueError("Select distinct exact models")
    records: list[dict]
    if config.profile == "private":
        if not config.document_id:
            raise ValueError("Select a private document ID")
        with Session() as db:
            document_row = db.get(Document, config.document_id)
            if document_row is None or not document_row.canonical:
                raise ValueError("Select a parsed private document")
            records = [
                {"id": document_row.id, "document": document_row.canonical, "gold": {}, "labeled": False}
            ]
            dataset_hash = document_row.checksum
    else:
        records, dataset_hash = load_inputs(config.profile)
    group_ids = groups(config.categories, config.extraction)
    frozen = {
        **config.model_dump(),
        "dataset_sha256": dataset_hash,
        "registry_sha256": hashlib.sha256(REGISTRY.read_bytes()).hexdigest(),
        "prompt_version": "exact-anchors-v4-balanced"
        if config.extraction.evidence_method == "source_spans"
        else PROMPT_VERSION,
        "implementation_sha256": hashlib.sha256(
            b"".join(
                (Path(__file__).parent / name).read_bytes()
                for name in [
                    "online.py",
                    "selections.py",
                    "retrieval.py",
                    "quality_retrieval.py",
                    "precise_selection.py",
                    "normalization.py",
                    "scoring.py",
                ]
            )
        ).hexdigest(),
        "settings_version": get_settings()["version"],
        "document_ids": [r["id"] for r in records],
        "split": "private unlabelled document"
        if config.profile == "private"
        else "official held-out test"
        if config.profile in {"heldout", "full-test"}
        else ("synthetic" if config.profile == "synthetic" else "training-derived validation"),
    }
    identifier = str(uuid4())
    with Session.begin() as db:
        db.add(
            BenchmarkRun(
                id=identifier,
                state="draft",
                configuration=frozen,
                config_hash=hashlib.sha256(json.dumps(frozen, sort_keys=True).encode()).hexdigest(),
                request_budget=config.max_requests,
                token_budget=config.max_tokens,
            )
        )
        db.flush()
        for record in records:
            input_id = identifier + ":" + record["id"]
            db.add(BenchmarkInput(id=input_id, run_id=identifier, payload=record))
            db.flush()
            for model in keys:
                for index, category_ids in enumerate(group_ids):
                    db.add(
                        BenchmarkTask(
                            id=str(uuid4()),
                            run_id=identifier,
                            input_id=input_id,
                            model_key=model,
                            group_index=index,
                            category_ids=category_ids,
                            state="queued",
                        )
                    )
    return details(identifier)


def details(identifier):
    with Session() as db:
        run = db.get(BenchmarkRun, identifier)
        if not run:
            raise ValueError("Benchmark not found")
        tasks = list(db.scalars(select(BenchmarkTask).where(BenchmarkTask.run_id == identifier)))
        completed = [t for t in tasks if t.state == "completed"]
        pairs = {(t.model_key, t.input_id) for t in tasks}
        complete_pairs = sum(
            all(t.state == "completed" for t in tasks if (t.model_key, t.input_id) == pair) for pair in pairs
        )
        events = list(db.scalars(select(UsageEvent).where(UsageEvent.run_id == identifier)))
        return {
            "id": run.id,
            "state": run.state,
            "configuration": run.configuration,
            "config_hash": run.config_hash,
            "created_at": run.created_at.isoformat(),
            "finished_at": run.finished_at.isoformat() if run.finished_at else None,
            "last_error": run.last_error,
            "metrics": run.metrics,
            "progress": {
                "tasks": len(tasks),
                "completed_tasks": len(completed),
                "completed_categories": sum(len(t.category_ids) for t in completed),
                "contract_model_evaluations": len(pairs),
                "completed_contract_model_evaluations": complete_pairs,
                "generation_requests": sum(e.payload.get("requests", 0) for e in events),
                "tokens_reported": sum(e.payload.get("usage", {}).get("total_tokens") or 0 for e in events),
            },
            "budgets": {
                "requests_reserved": run.requests_reserved,
                "tokens_reserved": run.tokens_reserved,
                "max_requests": run.request_budget,
                "max_tokens": run.token_budget,
            },
            "tasks": [
                {
                    "id": t.id,
                    "model": t.model_key,
                    "input_id": t.input_id,
                    "group": t.group_index,
                    "state": t.state,
                    "attempts": t.attempts,
                    "error": t.error,
                    "result": t.result,
                }
                for t in tasks
            ],
        }


def control(identifier, action):
    if action not in {"start", "pause", "resume", "cancel", "retry"}:
        raise ValueError("Unknown benchmark control")
    if action in {"start", "resume", "retry"}:
        run = details(identifier)
        approved = get_settings()["approved_free_models"]
        for model in run["configuration"]["models"]:
            if model["provider"] != "baseline":
                provider = OnlineProvider(model["provider"], credential(model["provider"], "admin"))
                try:
                    provider.enforce_model(
                        model["model"],
                        provider.discover(),
                        approved,
                        run["configuration"].get("free_tier_acknowledged", False),
                    )
                finally:
                    provider.close()
    with Session.begin() as db:
        row = db.get(BenchmarkRun, identifier, with_for_update=True)
        if not row:
            raise ValueError("Benchmark not found")
        if row.configuration.get("aggregate_only"):
            raise ValueError("Imported aggregates cannot execute; create a new benchmark")
        if row.state in {"completed", "cancelled"}:
            raise ValueError("Terminal benchmarks are immutable; create a new run")
        row.state = {
            "start": "queued",
            "pause": "paused",
            "resume": "queued",
            "cancel": "cancelled",
            "retry": "queued",
        }[action]
        if action in {"retry", "resume"}:
            db.execute(
                update(BenchmarkTask)
                .where(
                    BenchmarkTask.run_id == identifier,
                    BenchmarkTask.state.in_(["failed", "quota_exhausted", "rate_limited"]),
                )
                .values(state="queued", error=None)
            )
        if action == "cancel":
            db.execute(
                update(BenchmarkTask)
                .where(BenchmarkTask.run_id == identifier, BenchmarkTask.state != "completed")
                .values(state="cancelled", lease=None)
            )
        row.last_error = None
    return details(identifier)


def _claim(identifier):
    moment, token = now(), str(uuid4())
    reserved_requests, reserved_tokens = 0, 0
    with Session.begin() as db:
        insert = pg_insert if DATABASE_URL.startswith("postgresql") else sqlite_insert
        db.execute(
            insert(ExecutionLease)
            .values(id="admin-generation", expires_at=moment, token=None)
            .on_conflict_do_nothing()
        )
        lock = db.execute(
            update(ExecutionLease)
            .where(ExecutionLease.id == "admin-generation", ExecutionLease.expires_at <= moment)
            .values(token=token, expires_at=moment + timedelta(seconds=120))
        )
        if not getattr(lock, "rowcount", 0):
            raise ValueError("Another administrator unit is running; retry after it finishes")
        run = db.get(BenchmarkRun, identifier, with_for_update=True)
        if not run or run.state not in {"queued", "running"}:
            raise ValueError("Start or resume the benchmark before executing a unit")
        db.execute(
            update(BenchmarkTask)
            .where(
                BenchmarkTask.run_id == identifier,
                BenchmarkTask.state == "running",
                BenchmarkTask.lease_until < moment,
            )
            .values(state="queued", lease=None)
        )
        task = db.scalar(
            select(BenchmarkTask)
            .where(BenchmarkTask.run_id == identifier, BenchmarkTask.state == "queued")
            .order_by(BenchmarkTask.input_id, BenchmarkTask.model_key, BenchmarkTask.group_index)
            .limit(1)
        )
        if task is None:
            db.execute(
                update(ExecutionLease)
                .where(ExecutionLease.token == token)
                .values(expires_at=moment, token=None)
            )
            run.state = (
                "completed"
                if not db.scalar(
                    select(func.count())
                    .select_from(BenchmarkTask)
                    .where(BenchmarkTask.run_id == identifier, BenchmarkTask.state != "completed")
                )
                else "partially_completed"
            )
            run.finished_at = now()
            return None
        input_row = db.get(BenchmarkInput, task.input_id)
        if input_row is None:
            raise ValueError("Benchmark input missing")
        record = input_row.payload
        document = CanonicalDocument.model_validate(record["document"])
        config = ExtractionConfig.model_validate(run.configuration["extraction"])
        provider_name, model = task.model_key.split(":", 1)
        request_prompt, supplied = prompt(document, task.category_ids, config)
        if provider_name != "baseline":
            reserved_requests = 3
            reserved_tokens = (len(request_prompt.encode()) + config.output_tokens + 512) * 3
            if (
                run.requests_reserved + reserved_requests > run.request_budget
                or run.tokens_reserved + reserved_tokens > run.token_budget
            ):
                run.state, run.last_error = "paused", "request_or_token_budget_exhausted"
                db.execute(
                    update(ExecutionLease)
                    .where(ExecutionLease.token == token)
                    .values(expires_at=moment, token=None)
                )
                return None
            run.requests_reserved += reserved_requests
            run.tokens_reserved += reserved_tokens
        task.state, task.lease, task.lease_until = "running", token, moment + timedelta(seconds=120)
        task.attempts += 1
        task_id, category_ids = task.id, task.category_ids
        run.state = "running"
    return (
        token,
        task_id,
        category_ids,
        record,
        document,
        config,
        provider_name,
        model,
        request_prompt,
        supplied,
        reserved_requests,
        reserved_tokens,
    )


def step(identifier):
    claimed = _claim(identifier)
    if claimed is None:
        return details(identifier)
    (
        token,
        task_id,
        category_ids,
        record,
        document,
        config,
        provider_name,
        model,
        request_prompt,
        supplied,
        reserved_requests,
        reserved_tokens,
    ) = claimed
    generation, error, started = None, None, time.perf_counter()
    failed_requests = 0
    failed_usage: dict = {}
    failure_details: dict = {}
    try:
        if provider_name == "baseline":
            results = extract(document, category_ids=set(category_ids))
        else:
            provider = OnlineProvider(provider_name, credential(provider_name, "admin"))
            try:
                metadata = provider.enforce_model(
                    model, provider.discover(), get_settings()["approved_free_models"], True
                )
                generation = provider.generate(
                    model,
                    request_prompt,
                    selection_schema(category_ids, config.evidence_method),
                    config.output_tokens,
                    config.temperature,
                    metadata["structured_output"],
                    config.timeout_seconds,
                )
                results = resolve(
                    document, category_ids, supplied, generation.output, provider_name + ":" + model
                )
            finally:
                provider.close()
        rows = [
            {
                "category": r.category,
                **score([v.raw_value for v in r.values], record["gold"].get(r.category, [])),
                "status": r.status,
                "source_verified": r.source_verified,
            }
            for r in results
            if record.get("labeled", True)
        ]
        output = {
            "results": [r.model_dump() for r in results],
            "scores": rows,
            "seconds": time.perf_counter() - started,
            "source_scope": {
                "included_blocks": len(supplied),
                "available_blocks": sum(len(p.blocks) for p in document.pages),
            },
            "generation": {
                "requested_model": generation.requested_model,
                "structured_output_mode": generation.structured_output_mode,
                "requested_output_tokens": generation.requested_output_tokens,
                "effective_output_tokens": generation.effective_output_tokens,
                "output_adjustments": generation.adjustments,
                "successful_requests": generation.successful_requests,
                "failed_requests": generation.failed_requests,
                "request_outcomes": generation.request_outcomes,
                "resolved_model": generation.resolved_model,
                "upstream_provider": generation.upstream_provider,
                "usage": generation.usage,
                "requests": generation.requests,
                "retries": generation.retries,
                "seconds": generation.seconds,
                "rate_limit": generation.rate_limit,
                "cost": generation.cost,
            }
            if generation
            else None,
        }
    except ProviderError as exc:
        error = exc.code
        failed_requests = getattr(exc, "requests", 0)
        failed_usage = exc.usage
        failure_details = {
            "status": exc.status,
            "upstream_code": exc.upstream_code,
            "retry_after": exc.retry_after,
            "suggested_output_tokens": exc.suggested_output_tokens,
            "request_outcomes": exc.request_outcomes,
        }
    except (ValueError, KeyError):
        error = "invalid_structured_output"
    except Exception:  # noqa: BLE001 - sanitized durable task boundary
        error = "unit_failed"  # Never store arbitrary exceptions containing upstream bodies or credentials.
    with Session.begin() as db:
        task = db.get(BenchmarkTask, task_id, with_for_update=True)
        run = db.get(BenchmarkRun, identifier, with_for_update=True)
        lease = db.get(ExecutionLease, "admin-generation")
        if run is None:
            raise ValueError("Benchmark not found")
        owned_lease = lease is not None and lease.token == token
        valid_task = task and task.lease == token and owned_lease
        if generation or failed_requests:
            db.add(
                UsageEvent(
                    id=str(uuid4()),
                    provider=provider_name,
                    requested_model=model,
                    resolved_model=generation.resolved_model if generation else None,
                    upstream_provider=generation.upstream_provider if generation else None,
                    run_id=identifier,
                    payload={
                        "requests": generation.requests if generation else failed_requests,
                        "retries": generation.retries if generation else max(0, failed_requests - 1),
                        "usage": generation.usage if generation else failed_usage,
                        "failure_details": failure_details,
                        "request_outcomes": generation.request_outcomes
                        if generation
                        else failure_details.get("request_outcomes", []),
                        "output_adjustments": generation.adjustments if generation else [],
                        "seconds": time.perf_counter() - started,
                        "cost": generation.cost if generation else None,
                        "error": error,
                    },
                )
            )
            run.requests_reserved -= max(
                0, reserved_requests - (generation.requests if generation else failed_requests)
            )
            if generation and generation.usage.get("total_tokens") is not None:
                run.tokens_reserved -= max(0, reserved_tokens - generation.usage["total_tokens"])
        if owned_lease and lease is not None:
            lease.token, lease.expires_at = None, now()
        if not valid_task:
            # Usage is still recorded for a cancelled/revoked in-flight request.
            db.flush()
        elif error and task is not None:
            task.lease, task.updated_at = None, now()
            task.result = {"error_details": failure_details}
            task.state, task.error = ("quota_exhausted" if error == "quota_exhausted" else "failed"), error
            run.state, run.last_error = ("quota_exhausted" if error == "quota_exhausted" else "paused"), error
        elif run.state != "cancelled" and task is not None:
            task.lease, task.updated_at = None, now()
            task.state, task.result = "completed", output
    refresh_metrics(identifier)
    return details(identifier)


def refresh_metrics(identifier):
    with Session.begin() as db:
        run = db.get(BenchmarkRun, identifier)
        if run is None:
            raise ValueError("Benchmark not found")
        tasks = list(db.scalars(select(BenchmarkTask).where(BenchmarkTask.run_id == identifier)))
        comparison = {}
        for key in {t.model_key for t in tasks}:
            completed = [
                t for t in tasks if t.model_key == key and t.state == "completed" and t.result is not None
            ]
            rows = [r for t in completed for r in (t.result or {})["scores"]]
            times = sorted((t.result or {})["seconds"] for t in completed)
            count = len(times)
            comparison[key] = {
                **summarize(rows),
                "failed_tasks": sum(
                    t.model_key == key and t.state in {"failed", "quota_exhausted"} for t in tasks
                ),
                "json_schema_failures": sum(
                    t.model_key == key and t.error == "invalid_structured_output" for t in tasks
                ),
                "evidence_validation_failures": sum(
                    r["status"] == "validation_failed" for t in completed for r in (t.result or {})["results"]
                ),
                "source_verification_rate": sum(
                    r["source_verified"]
                    for t in completed
                    for r in (t.result or {})["results"]
                    if r["values"]
                )
                / max(1, sum(bool(r["values"]) for t in completed for r in (t.result or {})["results"]))
                if any(r["values"] for t in completed for r in (t.result or {})["results"])
                else None,
                "completed_tasks": count,
                "latency_median_seconds": median(times) if count else None,
                "latency_p95_seconds": times[max(0, math.ceil(count * 0.95) - 1)] if count >= 20 else None,
                "latency_p99_seconds": times[max(0, math.ceil(count * 0.99) - 1)] if count >= 100 else None,
                "category_metrics": {
                    c: summarize([r for r in rows if r["category"] == c])
                    for c in run.configuration["categories"]
                },
            }
            if run.configuration.get("profile") == "private":
                actual = [r for t in completed for r in (t.result or {})["results"]]
                comparison[key] = {
                    "processed_categories": len(actual),
                    "found": sum(r["status"] == "found" for r in actual),
                    "not_found": sum(r["status"] == "not_found" for r in actual),
                    "ambiguous": sum(r["status"] == "ambiguous" for r in actual),
                    "validation_failed": sum(r["status"] == "validation_failed" for r in actual),
                    "source_verified": sum(r["source_verified"] for r in actual),
                    "latency_median_seconds": median(times) if count else None,
                    "accuracy": "Unlabelled private input; no precision, recall or F1 is calculated",
                }
        run.metrics = comparison
        if tasks and all(t.state == "completed" for t in tasks):
            run.state, run.finished_at = "completed", now()
