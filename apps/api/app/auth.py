"""Single-owner scrypt authentication, opaque DB sessions, durable throttles and CSRF."""

import hashlib
import hmac
import os
import secrets
from datetime import UTC, timedelta

from fastapi import HTTPException, Request
from sqlalchemy import case, delete
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert

from .config import enabled, number, production
from .control_db import AdminSession, LoginThrottle
from .db import DATABASE_URL, Session, now

COOKIE = "dockument_admin"


def password_hash(password: str, development=False) -> str:
    if not development and (len(password) < 16 or len(set(password)) < 8):
        raise ValueError("Production passwords require at least 16 characters and 8 distinct characters")
    if len(password) > 1024:
        raise ValueError("Password exceeds limit")
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, n=32768, r=8, p=3, maxmem=64 * 1024**2)
    return ":".join(["scrypt", "dev" if development else "strong", salt.hex(), digest.hex()])


def verify_password(password: str, encoded: str) -> bool:
    try:
        kind, policy, salt, digest = encoded.split(":")
        if kind != "scrypt" or policy not in {"dev", "strong"} or len(password) > 1024:
            return False
        if production() and (policy != "strong" or len(password) < 16):
            return False
        expected = hashlib.scrypt(
            password.encode(), salt=bytes.fromhex(salt), n=32768, r=8, p=3, maxmem=64 * 1024**2
        )
        return hmac.compare_digest(expected.hex(), digest)
    except (ValueError, TypeError):
        return False


def readiness() -> tuple[bool, str | None]:
    if not enabled("ADMIN_ENABLED", True):
        return False, "Administrator access is disabled"
    encoded = os.getenv("ADMIN_PASSWORD_HASH", "")
    if not encoded.startswith("scrypt:") or len(os.getenv("AUTH_SECRET", "")) < 32:
        return False, "Configure ADMIN_PASSWORD_HASH and AUTH_SECRET"
    if production() and (
        not encoded.startswith("scrypt:strong:") or not DATABASE_URL.startswith("postgresql")
    ):
        return False, "Production admin requires a strong password hash and durable PostgreSQL"
    if production() and not os.getenv("APP_BASE_URL", "").startswith("https://"):
        return False, "Configure the production HTTPS APP_BASE_URL"
    return True, None


def require_ready():
    okay, reason = readiness()
    if not okay:
        raise HTTPException(503, reason)


def validate_origin(request: Request):
    expected = os.getenv("APP_BASE_URL", "http://localhost:3000").rstrip("/")
    allowed = {expected}
    if not production():
        allowed |= {"http://localhost:3000", "http://127.0.0.1:3000"}
    if request.headers.get("origin", "").rstrip("/") not in allowed:
        raise HTTPException(403, "Request origin is not permitted")


def token_digest(token: str) -> str:
    return hmac.new(os.getenv("AUTH_SECRET", "").encode(), token.encode(), hashlib.sha256).hexdigest()


def csrf_token(token: str) -> str:
    return token_digest("csrf:" + token)


def current_admin(request: Request, mutation=False) -> dict:
    require_ready()
    token = request.cookies.get(COOKIE, "")
    if not token or len(token) > 150:
        raise HTTPException(401, "Administrator authentication required")
    with Session() as db:
        record = db.get(AdminSession, token_digest(token))
        if (
            not record
            or (record.expires_at if record.expires_at.tzinfo else record.expires_at.replace(tzinfo=UTC))
            <= now()
        ):
            raise HTTPException(401, "Administrator authentication required")
    if mutation:
        validate_origin(request)
        if not hmac.compare_digest(request.headers.get("x-csrf-token", ""), csrf_token(token)):
            raise HTTPException(403, "CSRF validation failed")
    return {"username": os.getenv("ADMIN_USERNAME", "ADMIN"), "csrf_token": csrf_token(token)}


def throttle(request: Request):
    # The proxy supplies no caller-controlled forwarded IP. A shared proxy IP is conservative.
    ip = request.client.host if request.client else "unknown"
    identifier = hashlib.sha256(ip.encode()).hexdigest()
    moment, deadline = now(), now() + timedelta(minutes=15)
    with Session.begin() as db:
        insert = pg_insert if DATABASE_URL.startswith("postgresql") else sqlite_insert
        statement = insert(LoginThrottle).values(id=identifier, count=1, expires_at=deadline)
        upsert = statement.on_conflict_do_update(
            index_elements=[LoginThrottle.id],
            set_={
                "count": case((LoginThrottle.expires_at <= moment, 1), else_=LoginThrottle.count + 1),
                "expires_at": case(
                    (LoginThrottle.expires_at <= moment, deadline), else_=LoginThrottle.expires_at
                ),
            },
        ).returning(LoginThrottle.count)
        attempts = db.scalar(upsert)
    if attempts and attempts > 5:
        raise HTTPException(429, "Too many login attempts; try later", headers={"Retry-After": "900"})


def login(request: Request, username: str, password: str) -> str:
    require_ready()
    validate_origin(request)
    local_only = not production() and os.getenv("ADMIN_PASSWORD_HASH", "").startswith("scrypt:dev:")
    hosts, clients = {"localhost", "127.0.0.1", "::1"}, {"127.0.0.1", "::1"}
    if os.getenv("APP_ENV") == "test":
        hosts.add("testserver")
        clients.add("testclient")
    untrusted_host = request.url.hostname not in hosts or (
        request.client and request.client.host not in clients
    )
    if local_only and untrusted_host:
        raise HTTPException(403, "Development authentication is localhost only")
    throttle(request)
    valid = verify_password(password, os.getenv("ADMIN_PASSWORD_HASH", ""))
    if not valid or not hmac.compare_digest(username, os.getenv("ADMIN_USERNAME", "ADMIN")):
        raise HTTPException(401, "Invalid credentials")
    token = secrets.token_urlsafe(32)
    with Session.begin() as db:
        db.execute(delete(AdminSession).where(AdminSession.expires_at < now()))
        db.add(
            AdminSession(
                token_hash=token_digest(token),
                expires_at=now()
                + timedelta(seconds=number("ADMIN_SESSION_MAX_AGE_SECONDS", 28800, 300, 86400)),
            )
        )
    return token
