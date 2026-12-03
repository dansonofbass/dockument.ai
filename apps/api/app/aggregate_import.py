"""Bounded aggregate-only imports. Imported reports cannot create executable tasks."""

import hashlib
import json
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field

from .control_db import AuditEvent, BenchmarkRun
from .db import Session, now


class AggregateImport(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    schema_version: str = "aggregate-v1"
    source: str = Field(min_length=1, max_length=200)
    split: str = Field(min_length=1, max_length=100)
    dataset_sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    pipeline: str = Field(min_length=1, max_length=100)
    state: str = Field(pattern=r"^(completed|partially_completed)$")
    contracts: int = Field(ge=1, le=510)
    models: dict[str, dict[str, float | int | None]] = Field(min_length=1, max_length=6)


def import_aggregate(payload: AggregateImport):
    allowed = {
        "precision",
        "recall",
        "f1",
        "positive_token_f1",
        "exact_match",
        "questions",
        "latency_median_seconds",
        "latency_p95_seconds",
        "latency_p99_seconds",
        "generation_requests",
        "tokens_reported",
    }
    for model, metrics in payload.models.items():
        if len(model) > 200 or set(metrics) - allowed:
            raise ValueError("Only known aggregate metrics are accepted; raw predictions are forbidden")
        for name, value in metrics.items():
            if value is not None and (
                value < 0
                or (name in {"precision", "recall", "f1", "positive_token_f1", "exact_match"} and value > 1)
            ):
                raise ValueError("Metric outside its valid range")
    identifier = str(uuid4())
    config = {
        "name": payload.source,
        "historical": True,
        "aggregate_only": True,
        "profile": "imported",
        "split": payload.split,
        "dataset_sha256": payload.dataset_sha256,
        "pipeline": payload.pipeline,
        "contracts": payload.contracts,
        "reported_state": payload.state,
        "categories": [],
        "source_schema": payload.schema_version,
    }
    with Session.begin() as db:
        db.add(
            BenchmarkRun(
                id=identifier,
                state="imported",
                configuration=config,
                config_hash=hashlib.sha256(json.dumps(config, sort_keys=True).encode()).hexdigest(),
                metrics=payload.models,
                finished_at=now(),
            )
        )
        db.add(AuditEvent(id=str(uuid4()), action="aggregate_import", detail=identifier))
    return {"id": identifier, "state": "imported", "executable": False}
