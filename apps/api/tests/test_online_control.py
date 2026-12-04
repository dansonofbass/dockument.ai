import secrets
from datetime import timedelta

import httpx
import pytest
from app import auth, benchmarks
from app.control_db import AdminSession
from app.db import Base, Session, engine, now
from app.main import app
from app.online import OnlineProvider, ProviderError, credential
from app.parsing import page
from app.schemas import CanonicalDocument
from app.selections import ExtractionConfig, prompt, resolve
from fastapi.testclient import TestClient


@pytest.fixture(autouse=True)
def control_environment(monkeypatch):
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("APP_BASE_URL", "http://localhost:3000")
    monkeypatch.setenv("ADMIN_ENABLED", "true")
    monkeypatch.setenv("AUTH_SECRET", secrets.token_urlsafe(40))
    password = secrets.token_urlsafe(24)
    monkeypatch.setenv("ADMIN_PASSWORD_HASH", auth.password_hash(password, development=True))
    monkeypatch.setenv("ADMIN_USERNAME", "ADMIN")
    monkeypatch.delenv("LEGACY_LOCAL_OPEN", raising=False)
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield password
    Base.metadata.drop_all(engine)


def login(client, password):
    response = client.post(
        "/api/v1/auth/login",
        json={"username": "ADMIN", "password": password},
        headers={"Origin": "http://localhost:3000"},
    )
    assert response.status_code == 200, response.text
    assert "HttpOnly" in response.headers["set-cookie"]
    assert "SameSite=strict" in response.headers["set-cookie"]
    return {"Origin": "http://localhost:3000", "X-CSRF-Token": response.json()["csrf_token"]}


def test_sessions_csrf_expiry_logout_and_private_routes(control_environment):
    with TestClient(app) as client:
        assert client.get("/api/v1/admin/overview").status_code == 401
        headers = login(client, control_environment)
        assert client.get("/api/v1/auth/session").status_code == 200
        assert client.get("/api/v1/admin/settings").status_code == 200
        assert client.post("/api/v1/auth/logout").status_code == 403
        assert client.post("/api/v1/auth/logout", headers=headers).status_code == 200
        assert client.get("/api/v1/admin/overview").status_code == 401
        login(client, control_environment)
        with Session.begin() as db:
            record = db.get(AdminSession, auth.token_digest(client.cookies.get(auth.COOKIE)))
            record.expires_at = now() - timedelta(seconds=1)
        assert client.get("/api/v1/auth/session").status_code == 401


def test_throttle_secret_validation_and_origin():
    with TestClient(app) as client:
        secret = secrets.token_urlsafe(24)
        response = client.post(
            "/api/v1/public/providers/test", json={"provider": "invalid", "api_key": secret}
        )
        assert secret not in response.text
        assert response.status_code == 422
        for _ in range(5):
            assert (
                client.post(
                    "/api/v1/auth/login",
                    json={"username": "ADMIN", "password": secret},
                    headers={"Origin": "http://localhost:3000"},
                ).status_code
                == 401
            )
        assert (
            client.post(
                "/api/v1/auth/login",
                json={"username": "ADMIN", "password": secret},
                headers={"Origin": "http://localhost:3000"},
            ).status_code
            == 429
        )
        assert (
            client.post(
                "/api/v1/public/providers/test",
                json={"provider": "groq", "api_key": secret},
                headers={"Origin": "https://attacker.invalid"},
            ).status_code
            == 403
        )


def test_public_credential_never_falls_back(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", secrets.token_urlsafe(32))
    with pytest.raises(ProviderError, match="missing or invalid"):
        credential("groq", "public", None)
    with pytest.raises(ProviderError):
        credential("groq", "untrusted")


def test_provider_allowlist_auth_redaction_and_generation_usage():
    key = secrets.token_urlsafe(32)
    seen = []

    def respond(request):
        seen.append(request)
        assert request.url.host == "api.groq.com"
        assert request.headers["authorization"] == "Bearer " + key
        return httpx.Response(
            200,
            json={
                "model": "resolved-version",
                "choices": [{"message": {"content": '{"selections":[]}'}}],
                "usage": {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15},
            },
        )

    client = OnlineProvider("groq", key, httpx.MockTransport(respond))
    result = client.generate("requested", "bounded", {})
    assert result.requests == 1 and result.usage["total_tokens"] == 15
    assert result.resolved_model == "resolved-version" and len(seen) == 1
    client.close()
    client = OnlineProvider("groq", key, httpx.MockTransport(lambda _: httpx.Response(401, text=key)))
    with pytest.raises(ProviderError) as error:
        client.generate("requested", "bounded", {})
    assert key not in str(error.value) and error.value.requests == 1
    client.close()


def test_durable_baseline_checkpoints_terminal_fencing():
    config = benchmarks.BenchmarkCreate(
        models=[{"provider": "baseline", "model": "deterministic-v1"}], categories=["governing_law"]
    )
    run = benchmarks.create(config)
    assert run["state"] == "draft"
    benchmarks.control(run["id"], "start")
    completed = benchmarks.step(run["id"])
    assert completed["state"] == "completed"
    assert completed["progress"]["completed_tasks"] == 1
    assert completed["progress"]["generation_requests"] == 0
    assert completed["metrics"]["baseline:deterministic-v1"]["questions"] == 1
    with pytest.raises(ValueError, match="immutable"):
        benchmarks.control(run["id"], "resume")


def test_production_fails_closed(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    assert auth.readiness()[0] is False
    with TestClient(app) as client:
        assert client.get("/api/v1/admin/overview").status_code == 410


@pytest.mark.parametrize("provider", ["gemini", "groq", "openrouter"])
def test_each_online_protocol_and_native_usage(provider):
    key = secrets.token_urlsafe(32)

    def respond(request):
        if provider == "gemini":
            assert request.headers["x-goog-api-key"] == key
            assert key not in str(request.url)
            return httpx.Response(
                200,
                json={
                    "modelVersion": "exact-version",
                    "candidates": [{"content": {"parts": [{"text": '{"selections":[]}'}]}}],
                    "usageMetadata": {"promptTokenCount": 3, "candidatesTokenCount": 2, "totalTokenCount": 5},
                },
            )
        assert request.headers["authorization"] == "Bearer " + key
        return httpx.Response(
            200,
            json={
                "model": "exact-version",
                "provider": "reported-upstream",
                "choices": [{"message": {"content": '{"selections":[]}'}}],
                "usage": {"prompt_tokens": 3, "completion_tokens": 2, "total_tokens": 5},
            },
        )

    client = OnlineProvider(provider, key, httpx.MockTransport(respond))
    result = client.generate("requested-id", "untrusted source", {})
    assert result.resolved_model == "exact-version" and result.usage["total_tokens"] == 5
    assert result.output == {"selections": []} and result.cost is None
    client.close()


def test_unknown_pricing_and_routing_alias_are_blocked():
    client = OnlineProvider("openrouter", secrets.token_urlsafe(32))
    with pytest.raises(ProviderError, match="model pricing unknown"):
        client.enforce_model(
            "exact", [{"id": "exact", "free_status": "requires_review", "modalities": ["text"]}]
        )
    with pytest.raises(ProviderError, match="exact model required"):
        client.enforce_model("openrouter/free", [])
    client.close()


def test_canonical_source_ids_preserve_repeated_quote_page_and_reject_hallucinations():
    text = "This Agreement shall be governed by the laws of New York."
    document = CanonicalDocument(
        id="synthetic",
        filename="synthetic.pdf",
        checksum="synthetic",
        pages=[page(1, text), page(2, text)],
        parser="test",
        route_reason="synthetic only",
    )
    _, disclosed = prompt(document, ["governing_law"], ExtractionConfig(strategy="grouped"))
    block = document.pages[1].blocks[0]
    results = resolve(
        document,
        ["governing_law"],
        disclosed,
        {"selections": [{"category": "governing_law", "state": "found", "source_ids": [block.id]}]},
        "test",
    )
    assert results[0].values[0].evidence[0].page == 2
    rejected = resolve(
        document,
        ["governing_law"],
        disclosed,
        {"selections": [{"category": "governing_law", "state": "found", "source_ids": ["invented"]}]},
        "test",
    )
    assert rejected[0].status == "validation_failed" and not rejected[0].values


def test_budget_pauses_before_generation_and_commits_state(monkeypatch):
    class Catalog:
        def __init__(self, *_):
            pass

        def discover(self):
            return []

        def enforce_model(self, *_):
            return {}

        def close(self):
            pass

        def generate(self, *_):
            raise AssertionError("Budget must prevent transmission")

    monkeypatch.setattr(benchmarks, "OnlineProvider", Catalog)
    monkeypatch.setenv("GROQ_API_KEY", secrets.token_urlsafe(32))
    run = benchmarks.create(
        benchmarks.BenchmarkCreate(
            models=[{"provider": "groq", "model": "exact"}],
            categories=["governing_law"],
            consent=True,
            max_requests=1,
        )
    )
    benchmarks.control(run["id"], "start")
    state = benchmarks.step(run["id"])
    assert state["state"] == "paused"
    assert state["progress"]["generation_requests"] == 0
    assert state["tasks"][0]["attempts"] == 0


def test_documented_free_model_requires_account_ack_and_unknown_review_is_exact():
    client = OnlineProvider("groq", secrets.token_urlsafe(32))
    models = [
        {"id": "qwen/qwen3.8-27b", "modalities": ["text"]},
        {"id": "unknown-text", "modalities": ["text"]},
    ]
    with pytest.raises(ProviderError, match="account eligibility acknowledgement required"):
        client.enforce_model(models[0]["id"], models)
    chosen = client.enforce_model(models[0]["id"], models, [], True)
    assert chosen["officially_free"] and chosen["verified_on"] and chosen["pricing_url"]
    with pytest.raises(ProviderError, match="model pricing unknown"):
        client.enforce_model("unknown-text", models, [], True)
    reviewed = client.enforce_model("unknown-text", models, ["groq:unknown-text"], True)
    assert reviewed["administrator_reviewed"] and not reviewed["officially_free"]
    client.close()


def test_paid_model_cannot_be_overridden_by_account_ack_or_owner_review():
    client = OnlineProvider("openrouter", secrets.token_urlsafe(32))
    with pytest.raises(ProviderError, match="paid model blocked"):
        client.enforce_model(
            "vendor/paid",
            [
                {
                    "id": "vendor/paid",
                    "modalities": ["text"],
                    "pricing": {"prompt": "0.001", "completion": "0.002"},
                }
            ],
            ["openrouter:vendor/paid"],
            True,
        )
    client.close()


def test_gemini_wire_schema_avoids_grammar_explosion_but_application_limits_remain():
    from app.online import gemini_wire_schema
    from app.selections import SelectionBatch
    from pydantic import ValidationError

    schema = SelectionBatch.model_json_schema()
    wire = gemini_wire_schema(schema)
    assert "maxItems" in str(schema) and "maxItems" not in str(wire)
    with pytest.raises(ValidationError):
        SelectionBatch.model_validate(
            {
                "selections": [
                    {"category": "governing_law", "state": "found", "source_ids": [str(i) for i in range(9)]}
                ]
            }
        )


def test_daily_quota_is_sanitized_and_does_not_retry(monkeypatch):
    monkeypatch.setenv("AI_MAX_RETRIES", "2")
    calls = []

    def reply(request):
        calls.append(request)
        return httpx.Response(
            429, json={"error": {"message": "daily quota exhausted"}}, headers={"Retry-After": "3600"}
        )

    client = OnlineProvider("groq", secrets.token_urlsafe(32), httpx.MockTransport(reply))
    with pytest.raises(ProviderError) as error:
        client.generate("requested", "bounded", {})
    assert error.value.code == "quota_exhausted" and len(calls) == 1 and error.value.requests == 1
    client.close()


def test_hosted_owner_document_run_review_export_and_durable_source(control_environment):
    import io

    from reportlab.pdfgen.canvas import Canvas

    stream = io.BytesIO()
    canvas = Canvas(stream)
    canvas.drawString(50, 700, "This Agreement shall be governed by the laws of New York.")
    canvas.save()
    with TestClient(app) as client:
        assert (
            client.post(
                "/api/v1/admin/documents/parse",
                files={"file": ("synthetic.pdf", stream.getvalue(), "application/pdf")},
            ).status_code
            == 401
        )
        headers = login(client, control_environment)
        parsed = client.post(
            "/api/v1/admin/documents/parse",
            headers=headers,
            files={"file": ("synthetic.pdf", stream.getvalue(), "application/pdf")},
        )
        assert parsed.status_code == 200, parsed.text
        document = parsed.json()
        assert client.get("/api/v1/admin/documents/" + document["id"] + "/file").content.startswith(b"%PDF")
        created = client.post(
            "/api/v1/admin/benchmarks",
            headers=headers,
            json={
                "profile": "private",
                "document_id": document["id"],
                "categories": ["governing_law"],
                "models": [{"provider": "baseline", "model": "deterministic-v1"}],
            },
        )
        assert created.status_code == 200, created.text
        identifier = created.json()["id"]
        assert (
            client.post("/api/v1/admin/benchmarks/" + identifier + "/start", headers=headers).status_code
            == 200
        )
        assert (
            client.post("/api/v1/admin/benchmarks/" + identifier + "/step", headers=headers).json()["state"]
            == "completed"
        )
        before = client.get("/api/v1/admin/document-runs/" + identifier).json()
        assert "f1" not in before["metrics"]["baseline:deterministic-v1"]
        review = client.post(
            "/api/v1/admin/document-runs/" + identifier + "/reviews",
            headers=headers,
            json={
                "model_key": "baseline:deterministic-v1",
                "category": "governing_law",
                "review": {
                    "status": "edited",
                    "normalized_value": "=formula",
                    "note": "synthetic regression",
                },
            },
        )
        assert review.status_code == 200
        after = client.get("/api/v1/admin/document-runs/" + identifier).json()
        assert before["models"] == after["models"] and len(after["reviews"]) == 1
        exported = client.get("/api/v1/admin/document-runs/" + identifier + "/export/csv")
        assert "'=formula" in exported.text


def test_no_completed_benchmark_rows_have_unavailable_metrics():
    from app.scoring import summarize

    metrics = summarize([])
    assert metrics["questions"] == 0 and metrics["f1"] is None and metrics["precision"] is None

def test_provider_error_retains_safe_failed_request_measurements():
    from app.control_api import provider_error
    from fastapi import HTTPException

    error = ProviderError('quota_exhausted', 60)
    error.requests = 1
    error.usage = {'input_tokens': 12, 'output_tokens': 3, 'total_tokens': 15}
    error.seconds = 1.5
    error._diagnostic = 'private upstream diagnostic'
    error.raw_output = 'private provider output'
    with pytest.raises(HTTPException) as caught:
        provider_error(error)
    detail = caught.value.detail
    assert detail['generation_requests'] == 1
    assert detail['usage']['total_tokens'] == 15
    assert detail['seconds'] == 1.5
    assert 'private' not in str(detail)
    assert caught.value.headers['Retry-After'] == '60'
