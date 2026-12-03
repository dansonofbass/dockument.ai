import io
from datetime import timedelta
from uuid import uuid4

import pytest
from app.db import Base, Document, Job, Result, Session, engine, now
from app.main import app, csv_safe
from app.workers import claim, run_once
from fastapi.testclient import TestClient
from reportlab.pdfgen.canvas import Canvas


@pytest.fixture(autouse=True)
def clean(monkeypatch, tmp_path):
    monkeypatch.delenv("API_TOKEN", raising=False)
    monkeypatch.setenv("LEGACY_LOCAL_OPEN", "true")
    monkeypatch.setenv("STORAGE_ROOT", str(tmp_path / "files"))
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield
    Base.metadata.drop_all(engine)


def pdf(text="This Agreement shall be governed by the laws of New York."):
    s = io.BytesIO()
    c = Canvas(s, invariant=1)
    c.drawString(40, 700, text)
    c.save()
    return s.getvalue()


def upload(client):
    response = client.post(
        "/api/v1/documents", files={"file": ("../../private.pdf", pdf(), "application/pdf")}
    )
    assert response.status_code == 201, response.text
    return response.json()["id"]


def test_complete_flow():
    with TestClient(app) as c:
        identifier = upload(c)
        assert upload(c) == identifier
        payload = {"provider": "baseline", "parser": "pypdf"}
        job = c.post(f"/api/v1/documents/{identifier}/process", json=payload).json()
        assert c.post(f"/api/v1/documents/{identifier}/process", json=payload).json()["id"] == job["id"]
        assert run_once()
        assert c.get("/api/v1/jobs/" + job["id"]).json()["state"] == "completed"
        results = c.get(f"/api/v1/documents/{identifier}/extractions").json()
        assert len(results) == 41
        law = next(r for r in results if r["category"] == "governing_law")
        assert law["source_verified"]
        review = c.patch(
            "/api/v1/extractions/" + law["id"] + "/review",
            json={"status": "edited", "normalized_value": '=HYPERLINK("bad")', "note": "Reviewed"},
        )
        assert review.status_code == 201
        assert review.json()["values"] == law["values"]
        assert len(review.json()["reviews"]) == 1
        exported = c.get(f"/api/v1/documents/{identifier}/exports/json").json()
        assert len(exported["results"]) == 41
        assert "'=HYPERLINK" in c.get(f"/api/v1/documents/{identifier}/exports/csv").text
        assert c.get(f"/api/v1/documents/{identifier}/file").content.startswith(b"%PDF")
        assert c.delete("/api/v1/documents/" + identifier).status_code == 204
        assert c.get("/api/v1/documents/" + identifier).status_code == 404
        with Session() as db:
            assert db.query(Result).count() == 0


def test_cancel_and_claim_fencing():
    with TestClient(app) as c:
        identifier = upload(c)
        job = c.post(f"/api/v1/documents/{identifier}/process", json={"provider": "baseline"}).json()
        first = claim()
        assert first and not claim()
        assert c.delete("/api/v1/documents/" + identifier).status_code == 409
        assert c.post("/api/v1/jobs/" + job["id"] + "/cancel").json()["state"] == "cancelled"
        assert not run_once()


def test_stale_recovery():
    with Session.begin() as db:
        identifier = str(uuid4())
        db.add(Document(id=identifier, filename="x.pdf", checksum="unique", page_count=1))
        db.flush()
        db.add(
            Job(
                id=str(uuid4()),
                document_id=identifier,
                cache_key="stale",
                config={},
                state="running",
                stage="parsing",
                attempts=1,
                lease="old",
                lease_until=now() - timedelta(minutes=1),
            )
        )
    assert claim()


def test_concurrent_claims_only_one_winner():
    from concurrent.futures import ThreadPoolExecutor

    with TestClient(app) as client:
        identifier = upload(client)
        client.post(f"/api/v1/documents/{identifier}/process", json={"provider": "baseline"})
        with ThreadPoolExecutor(max_workers=4) as pool:
            claims = list(pool.map(lambda _: claim(), range(4)))
        assert sum(value is not None for value in claims) == 1


def test_failure_attempt_limit(monkeypatch):
    def fail_parser(*args, **kwargs):
        raise RuntimeError("parser dependency unavailable")

    monkeypatch.setattr("app.workers.parse_isolated", fail_parser)
    with TestClient(app) as client:
        identifier = upload(client)
        job = client.post(f"/api/v1/documents/{identifier}/process", json={"provider": "baseline"}).json()
        for _ in range(3):
            assert run_once()
            with Session.begin() as db:
                db.get(Job, job["id"]).available_at = now() - timedelta(seconds=1)
        status = client.get("/api/v1/jobs/" + job["id"]).json()
        assert status["state"] == "failed" and status["attempts"] == 3
        assert not run_once()


def test_auth_origin_and_csv(monkeypatch):
    with TestClient(app) as c:
        monkeypatch.setenv("API_TOKEN", "test-secret")
        assert c.get("/api/v1/documents").status_code == 401
        assert c.get("/api/v1/documents", headers={"Authorization": "Bearer test-secret"}).status_code == 200
        assert c.get("/api/v1/documents", headers={"Origin": "https://hostile.example"}).status_code == 403
    assert csv_safe("  =1+2").startswith("'")


def test_invalid_upload_and_missing_model(monkeypatch):
    with TestClient(app) as c:
        assert (
            c.post(
                "/api/v1/documents", files={"file": ("fake.pdf", b"not a pdf", "application/pdf")}
            ).status_code
            == 422
        )
        identifier = upload(c)
        monkeypatch.delenv("GEMINI_API_KEY", raising=False)
        response = c.post(
            f"/api/v1/documents/{identifier}/process",
            json={"provider": "gemini", "model": "example-model", "consent": True},
        )
        assert response.status_code == 422
        assert "api key" in response.json()["detail"]
