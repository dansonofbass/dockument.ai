"""AI-independent onboarding with durable abuse controls and private records."""

import hashlib
import hmac
import os
import re
from datetime import timedelta
from typing import Literal
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy import case
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.exc import SQLAlchemyError

from .auth import validate_origin
from .config import production
from .control_db import EarlyAccessRequest, EarlyAccessThrottle
from .db import DATABASE_URL, Session, now

router = APIRouter()
DEPLOYMENTS = Literal[
    "Personal offline installation",
    "Company-managed infrastructure",
    "On-premises deployment",
    "Evaluation and research",
    "Other",
]


class EarlyAccessInput(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, strict=True)
    full_name: str = Field(min_length=2, max_length=100)
    email: str = Field(min_length=3, max_length=254)
    organization: str = Field(min_length=2, max_length=150)
    role: str = Field(min_length=2, max_length=100)
    use_case: str = Field(min_length=10, max_length=1000)
    deployment: DEPLOYMENTS
    purpose: Literal[
        "Join early access", "Request product information", "Send a message", "Evaluate the offline product"
    ]
    message: str = Field(default="", max_length=2000)
    consent: Literal[True]
    website: str = Field(default="", max_length=200)

    @field_validator("consent", mode="before")
    @classmethod
    def explicit_consent(cls, value):
        if value is not True:
            raise ValueError("Explicit consent is required")
        return value

    @field_validator("email")
    @classmethod
    def email_address(cls, value):
        value = value.lower()
        if not re.fullmatch(
            r"[a-z0-9.!#$%&'*+/=?^_`{|}~-]+@[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?\.[a-z]{2,63}", value
        ):
            raise ValueError("Enter a valid email address")
        if ".." in value or len(value.split("@")[0]) > 64:
            raise ValueError("Enter a valid email address")
        return value

    @field_validator("full_name", "organization", "role", "use_case", "message")
    @classmethod
    def no_control_characters(cls, value):
        if any(ord(c) < 32 and c not in "\n\r\t" for c in value):
            raise ValueError("Control characters are not permitted")
        return value


def rate_limit(request: Request, email: str):
    # Trust the socket peer, never arbitrary X-Forwarded-For. Behind the same-origin
    # proxy this is a conservative shared limit (30 / 15 min); email is 3 / 15 min.
    secret = os.getenv("AUTH_SECRET", "local-showcase-development-only")
    ip = request.client.host if request.client else "unknown"
    moment, deadline = now(), now() + timedelta(minutes=15)
    insert = pg_insert if DATABASE_URL.startswith("postgresql") else sqlite_insert
    exceeded = False
    with Session.begin() as db:
        for scope, value, limit in [("peer", ip, 30), ("email", email, 3)]:
            key = hmac.new(
                secret.encode(), f"early-access:{scope}:{value}".encode(), hashlib.sha256
            ).hexdigest()
            statement = insert(EarlyAccessThrottle).values(id=key, count=1, expires_at=deadline)
            upsert = statement.on_conflict_do_update(
                index_elements=[EarlyAccessThrottle.id],
                set_={
                    "count": case(
                        (EarlyAccessThrottle.expires_at <= moment, 1), else_=EarlyAccessThrottle.count + 1
                    ),
                    "expires_at": case(
                        (EarlyAccessThrottle.expires_at <= moment, deadline),
                        else_=EarlyAccessThrottle.expires_at,
                    ),
                },
            ).returning(EarlyAccessThrottle.count)
            exceeded |= (db.scalar(upsert) or 0) > limit
    if exceeded:
        raise HTTPException(
            429, "Too many requests. Please try again in 15 minutes.", headers={"Retry-After": "900"}
        )


@router.post("/api/v1/early-access", status_code=202)
def submit(request: Request, body: EarlyAccessInput):
    validate_origin(request)
    if production() and (
        not DATABASE_URL.startswith("postgresql")
        or len(os.getenv("AUTH_SECRET", "")) < 32
        or len(set(os.getenv("AUTH_SECRET", ""))) < 12
        or not os.getenv("APP_BASE_URL", "").startswith("https://")
    ):
        raise HTTPException(503, "Registration is not configured. Please try again later.")
    if body.website:
        raise HTTPException(422, "Unable to accept this submission.")
    try:
        rate_limit(request, body.email)
        insert = pg_insert if DATABASE_URL.startswith("postgresql") else sqlite_insert
        with Session.begin() as db:
            db.execute(
                insert(EarlyAccessRequest)
                .values(
                    id=str(uuid4()),
                    email=body.email,
                    payload=body.model_dump(exclude={"email", "website", "consent"}),
                    consent_version="2026-12-04",
                    created_at=now(),
                )
                .on_conflict_do_nothing(index_elements=[EarlyAccessRequest.email])
            )
    except SQLAlchemyError as exc:
        # No request data or database exception details are returned or logged.
        raise HTTPException(503, "Registration is temporarily unavailable. Please try again later.") from exc
    # Identical response for duplicates prevents address enumeration. First submission
    # is retained unchanged; no unauthenticated overwrite by someone knowing an email.
    return {
        "message": "Your request has been received. If this email is already registered, your original request is retained."
    }
