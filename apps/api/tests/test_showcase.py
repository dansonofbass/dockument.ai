from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta

import pytest
from app.control_db import EarlyAccessRequest, EarlyAccessThrottle
from app.db import DATABASE_URL, Base, Session, engine, now
from app.main import app
from fastapi.testclient import TestClient
from sqlalchemy import func, select

ORIGIN = {"origin": "http://127.0.0.1:3000"}
BODY = {
    "full_name": "Synthetic Tester",
    "email": "synthetic@example.test",
    "organization": "Example Organization",
    "role": "Engineer",
    "use_case": "Evaluate sample contract review locally",
    "deployment": "Evaluation and research",
    "purpose": "Join early access",
    "message": "Synthetic test only",
    "consent": True,
    "website": "",
}


@pytest.fixture(autouse=True)
def showcase(monkeypatch, preserved_engine_mode):
    monkeypatch.setenv("SHOWCASE_ONLY", "true")
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("APP_BASE_URL", "http://127.0.0.1:3000")
    monkeypatch.setenv("AUTH_SECRET", "synthetic-test-secret-with-sufficient-variety-12345")
    monkeypatch.delenv("VERCEL", raising=False)
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield
    Base.metadata.drop_all(engine)


@pytest.mark.parametrize(
    "method,path",
    [
        ("post", "/api/v1/public/extract"),
        ("post", "/api/v1/public/parse"),
        ("post", "/api/v1/public/providers/test"),
        ("get", "/api/v1/public/policy"),
        ("post", "/api/v1/documents"),
        ("post", "/api/v1/documents/sample/process"),
        ("get", "/api/v1/jobs/sample"),
        ("get", "/api/v1/admin/settings"),
        ("post", "/api/v1/auth/login"),
        ("get", "/docs"),
        ("get", "/openapi.json"),
        ("get", "/api/v1/early-access"),
        ("delete", "/api/v1/early-access"),
    ],
)
def test_no_public_engine_or_contact_reads(method, path):
    response = getattr(TestClient(app), method)(path)
    assert response.status_code in {405, 410}


def test_production_cannot_enable_engine(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("SHOWCASE_ONLY", "false")
    monkeypatch.setenv("LEGACY_LOCAL_OPEN", "true")
    monkeypatch.setenv("API_TOKEN", "synthetic-engine-token")
    client = TestClient(app)
    assert client.post("/api/v1/public/extract").status_code == 410
    assert (
        client.get(
            "/api/v1/admin/settings", headers={"authorization": "Bearer synthetic-engine-token"}
        ).status_code
        == 410
    )
    assert client.get("/api/v1/health").status_code == 200


def test_submission_and_duplicate_are_private_and_immutable():
    client = TestClient(app)
    first = client.post(
        "/api/v1/early-access", json={**BODY, "email": "SYNTHETIC@EXAMPLE.TEST"}, headers=ORIGIN
    )
    duplicate = client.post(
        "/api/v1/early-access", json={**BODY, "full_name": "Different Name"}, headers=ORIGIN
    )
    assert first.status_code == duplicate.status_code == 202
    assert first.json() == duplicate.json()
    assert first.headers["cache-control"] == "no-store"
    assert BODY["email"] not in first.text
    with Session() as db:
        record = db.scalar(select(EarlyAccessRequest))
        assert record.email == BODY["email"]
        assert record.payload["full_name"] == BODY["full_name"]
        assert record.consent_version == "2026-12-04"
        assert "website" not in record.payload
        assert db.scalar(select(func.count()).select_from(EarlyAccessRequest)) == 1


@pytest.mark.parametrize(
    "changes",
    [
        {"email": "bad"},
        {"email": "a..b@example.test"},
        {"consent": False},
        {"consent": "true"},
        {"consent": 1},
        {"full_name": " "},
        {"role": "x"},
        {"use_case": "short"},
        {"deployment": "invalid"},
        {"purpose": "invalid"},
        {"website": "spam.example"},
        {"unexpected": "field"},
        {"message": "x" * 2001},
        {"email": "x" * 65 + "@example.test"},
    ],
)
def test_invalid_submission(changes):
    response = TestClient(app).post("/api/v1/early-access", json={**BODY, **changes}, headers=ORIGIN)
    assert response.status_code == 422
    with Session() as db:
        assert db.scalar(select(func.count()).select_from(EarlyAccessRequest)) == 0


@pytest.mark.parametrize("origin", [None, "https://untrusted.example"])
def test_origin_rejected(origin):
    response = TestClient(app).post(
        "/api/v1/early-access", json=BODY, headers={"origin": origin} if origin else {}
    )
    assert response.status_code == 403


def test_streaming_bounds_without_content_length():
    def body():
        yield b'{"message":"'
        yield b"x" * 17000
        yield b'"}'

    assert (
        TestClient(app)
        .post("/api/v1/early-access", content=body(), headers={**ORIGIN, "content-type": "application/json"})
        .status_code
        == 413
    )


def test_durable_limit_expiry_and_forwarded_ip_cannot_bypass():
    client = TestClient(app)
    for index in range(3):
        assert (
            client.post(
                "/api/v1/early-access", json=BODY, headers={**ORIGIN, "x-forwarded-for": str(index)}
            ).status_code
            == 202
        )
    response = client.post("/api/v1/early-access", json=BODY, headers=ORIGIN)
    assert response.status_code == 429
    assert response.headers["retry-after"] == "900"
    with Session.begin() as db:
        for counter in db.scalars(select(EarlyAccessThrottle)):
            counter.expires_at = now() - timedelta(seconds=1)
    assert client.post("/api/v1/early-access", json=BODY, headers=ORIGIN).status_code == 202


def test_concurrent_duplicates_keep_one_record():
    def submit(_):
        return TestClient(app).post("/api/v1/early-access", json=BODY, headers=ORIGIN).status_code

    with ThreadPoolExecutor(max_workers=2) as executor:
        assert list(executor.map(submit, range(2))) == [202, 202]
    with Session() as db:
        assert db.scalar(select(func.count()).select_from(EarlyAccessRequest)) == 1


def test_production_registration_requires_durable_storage_and_secret(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("APP_BASE_URL", "https://dockument.ai")
    monkeypatch.setenv("AUTH_SECRET", "weak")
    assert (
        TestClient(app)
        .post("/api/v1/early-access", json=BODY, headers={"origin": "https://dockument.ai"})
        .status_code
        == 503
    )


def test_storage_failure_does_not_report_success(monkeypatch):
    from app import early_access
    from sqlalchemy.exc import OperationalError

    def fail(*_):
        raise OperationalError("synthetic private database details", {}, None)

    monkeypatch.setattr(early_access, "rate_limit", fail)
    response = TestClient(app).post("/api/v1/early-access", json=BODY, headers=ORIGIN)
    assert response.status_code == 503
    assert "private database" not in response.text


def test_production_onboarding_requires_postgres_even_with_strong_secrets(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("APP_BASE_URL", "https://dockument.ai")
    response = TestClient(app).post(
        "/api/v1/early-access", json=BODY, headers={"origin": "https://dockument.ai"}
    )
    assert response.status_code == (202 if DATABASE_URL.startswith("postgresql") else 503)
