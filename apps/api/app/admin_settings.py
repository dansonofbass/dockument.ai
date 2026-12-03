"""Versioned non-secret settings; no API credential fields are accepted."""

import os
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field

from .control_db import AdminSettings, AuditEvent
from .db import Session, now
from .selections import ExtractionConfig


class SettingsInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    provider: Literal["gemini", "groq", "openrouter"] = "gemini"
    model: str = Field(default="", max_length=150)
    extraction: ExtractionConfig = Field(default_factory=ExtractionConfig)
    approved_free_models: list[str] = Field(default_factory=list, max_length=30)
    free_review_note: str = Field(default="", max_length=500)


def get_settings() -> dict:
    with Session() as db:
        row = db.get(AdminSettings, 1)
        if row:
            return {"version": row.version, **row.payload}
    provider = os.getenv("AI_PROVIDER", "gemini")
    return {
        "version": 0,
        **SettingsInput.model_validate(
            {"provider": provider, "model": os.getenv(provider.upper() + "_MODEL", "")}
        ).model_dump(),
    }


def save_settings(settings: SettingsInput):
    if settings.approved_free_models and len(settings.free_review_note.strip()) < 12:
        raise ValueError(
            "Record the official pricing source and account-tier review before approving free models"
        )
    with Session.begin() as db:
        row = db.get(AdminSettings, 1, with_for_update=True)
        if row is None:
            row = AdminSettings(id=1, version=0, payload={})
            db.add(row)
        row.version += 1
        row.payload, row.updated_at = settings.model_dump(), now()
        db.add(
            AuditEvent(
                id=str(uuid4()),
                action="settings_updated",
                detail=f"version={row.version};provider={settings.provider};model={settings.model}",
            )
        )
    return get_settings()
