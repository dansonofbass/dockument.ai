"""Database CAS claiming and fenced commits work with SQLite and PostgreSQL."""

import hashlib
import json
import logging
import time
from datetime import timedelta
from pathlib import Path
from typing import cast
from uuid import uuid4

from sqlalchemy import case, select, update
from sqlalchemy.engine import CursorResult

from .control_db import UsageEvent
from .db import Document, Job, Result, Session, now
from .extraction import extract
from .online import OnlineProvider, ProviderError, credential
from .parsing import parse_isolated
from .registry import REGISTRY
from .selections import PROMPT_VERSION, ExtractionConfig, groups, prompt, resolve, selection_schema
from .storage import LocalStorage

log = logging.getLogger("dockument.worker")


def cache_key(checksum: str, config: dict) -> str:
    payload = {
        "input": checksum,
        "config": config,
        "pipeline": "3.0.0",
        "parser": "pypdf-v1/docling-geometry-v2",
        "chunking": "paragraph-1400-180-v1",
        "retrieval": "bm25-v1",
        "prompt": "exact-anchors-v4-balanced"
        if config.get("extraction", {}).get("evidence_method") == "source_spans"
        else PROMPT_VERSION,
        "implementation": hashlib.sha256(
            b"".join(
                (Path(__file__).parent / name).read_bytes()
                for name in (
                    "parsing.py",
                    "extraction.py",
                    "retrieval.py",
                    "providers.py",
                    "online.py",
                    "selections.py",
                    "quality_retrieval.py",
                    "precise_selection.py",
                    "eligibility.py",
                    "schemas.py",
                    "normalization.py",
                )
            )
        ).hexdigest(),
        "registry": hashlib.sha256(REGISTRY.read_bytes()).hexdigest(),
    }
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()


def claim() -> tuple[str, str] | None:
    with Session.begin() as db:
        # CAS plus lease tokens avoids duplicate claims even where SKIP LOCKED is unavailable.
        db.execute(
            update(Job)
            .where(Job.state == "running", Job.lease_until < now())
            .values(
                state=case((Job.attempts < 3, "queued"), else_="failed"),
                error="Worker lease expired",
                lease=None,
            )
        )
        ids = list(
            db.scalars(
                select(Job.id)
                .where(Job.state == "queued", Job.available_at <= now())
                .order_by(Job.created_at)
                .limit(10)
            )
        )
        for identifier in ids:
            token = str(uuid4())
            changed = db.execute(
                update(Job)
                .where(Job.id == identifier, Job.state == "queued")
                .values(
                    state="running",
                    lease=token,
                    lease_until=now() + timedelta(minutes=5),
                    attempts=Job.attempts + 1,
                )
            )
            if cast(CursorResult, changed).rowcount:
                return identifier, token
    return None


def run_once() -> bool:
    claimed = claim()
    if not claimed:
        return False
    identifier, token = claimed
    deadline = time.monotonic() + 900

    def cancelled():
        if time.monotonic() > deadline:
            raise TimeoutError("Processing exceeded the 15-minute job deadline")
        with Session() as db:
            job = db.get(Job, identifier)
            return not job or job.state != "running" or job.lease != token

    def progress(stage, _i=0, _n=0):
        with Session.begin() as db:
            changed = db.execute(
                update(Job)
                .where(Job.id == identifier, Job.lease == token, Job.state == "running")
                .values(stage=stage, lease_until=now() + timedelta(minutes=5))
            )
            if not cast(CursorResult, changed).rowcount:
                raise InterruptedError("Lease revoked")

    try:
        with Session() as db:
            job = db.get(Job, identifier)
            if job is None:
                raise InterruptedError("Job deleted")
            doc = db.get(Document, job.document_id)
            if doc is None:
                raise InterruptedError("Document deleted")
            config = job.config
        progress("parsing")
        canonical = parse_isolated(LocalStorage().path(doc.id), doc.id, doc.filename, config["parser"])
        if config["provider"] == "baseline":
            results = extract(canonical, progress=progress, cancelled=cancelled)
        else:
            if not config.get("consent"):
                raise ValueError("Explicit provider-transmission consent is required")
            provider = OnlineProvider(config["provider"], credential(config["provider"], "admin"))
            options = ExtractionConfig.model_validate(config.get("extraction", {}))
            results = []
            try:
                from .registry import categories

                batches = groups([c["id"] for c in categories()], options)
                for index, ids in enumerate(batches):
                    if cancelled():
                        raise InterruptedError("Job cancelled")
                    progress(f"online-group:{index + 1}/{len(batches)}")
                    text, supplied = prompt(canonical, ids, options)
                    answer = provider.generate(
                        config["model"],
                        text,
                        selection_schema(ids, options.evidence_method),
                        options.output_tokens,
                        options.temperature,
                        config.get("model_metadata", {}).get("structured_output", False),
                        options.timeout_seconds,
                    )
                    with Session.begin() as db:
                        db.add(
                            UsageEvent(
                                id=str(uuid4()),
                                provider=config["provider"],
                                requested_model=config["model"],
                                resolved_model=answer.resolved_model,
                                upstream_provider=answer.upstream_provider,
                                payload={
                                    "job_id": identifier,
                                    "requests": answer.requests,
                                    "retries": answer.retries,
                                    "usage": answer.usage,
                                    "seconds": answer.seconds,
                                    "cost": answer.cost,
                                    "request_outcomes": answer.request_outcomes,
                                    "output_adjustments": answer.adjustments,
                                    "effective_output_tokens": answer.effective_output_tokens,
                                },
                            )
                        )
                    results.extend(
                        resolve(
                            canonical,
                            ids,
                            supplied,
                            answer.output,
                            config["provider"] + ":" + config["model"],
                        )
                    )
            finally:
                provider.close()
        with Session.begin() as db:
            locked = db.execute(
                update(Job)
                .where(Job.id == identifier, Job.lease == token, Job.state == "running")
                .values(state="completed", stage="completed", lease=None, error=None)
            )
            if not cast(CursorResult, locked).rowcount:
                return True
            stored = db.get(Document, doc.id)
            if stored is None:
                raise InterruptedError("Document deleted")
            stored.canonical = canonical.model_dump()
            for result in results:
                db.add(
                    Result(
                        id=str(uuid4()),
                        document_id=doc.id,
                        job_id=identifier,
                        category=result.category,
                        payload=result.model_dump(),
                    )
                )
    except Exception as exc:  # noqa: BLE001 - durable worker boundary records terminal failures
        log.warning(json.dumps({"event": "job_failed", "job": identifier, "type": type(exc).__name__}))
        with Session.begin() as db:
            if isinstance(exc, ProviderError) and exc.requests:
                db.add(
                    UsageEvent(
                        id=str(uuid4()),
                        provider=config["provider"],
                        requested_model=config["model"],
                        resolved_model=None,
                        upstream_provider=None,
                        payload={
                            "job_id": identifier,
                            "requests": exc.requests,
                            "retries": max(0, exc.requests - 1),
                            "usage": exc.usage,
                            "seconds": exc.seconds,
                            "error": exc.code,
                            "status": exc.status,
                            "request_outcomes": exc.request_outcomes,
                            "suggested_output_tokens": exc.suggested_output_tokens,
                        },
                    )
                )
            job = db.get(Job, identifier)
            if job and job.lease == token and job.state == "running":
                retry = job.attempts < 3 and not isinstance(
                    exc, (ValueError, InterruptedError, ProviderError)
                )
                job.state = "queued" if retry else "failed"
                job.stage = "retry_wait" if retry else "failed"
                job.available_at = now() + timedelta(seconds=2**job.attempts * 5)
                job.error = str(exc) if isinstance(exc, (RuntimeError, ValueError)) else type(exc).__name__
                job.lease = None
    return True


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    while True:
        if not run_once():
            time.sleep(1)
