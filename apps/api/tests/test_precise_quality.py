import json

import httpx
import pytest
from app.online import OnlineProvider
from app.parsing import page
from app.precise_selection import resolve, schema
from app.quality_retrieval import rank, select_blocks
from app.schemas import CanonicalDocument


def document(text):
    return CanonicalDocument(
        id="synthetic",
        filename="synthetic.pdf",
        checksum=text,
        pages=[page(1, text)],
        parser="synthetic",
        route_reason="test",
    )


def test_exact_fragments_preserve_full_answer_and_page_offsets():
    doc = document("Agreement between Alpha\nCorporation and Beta Ltd.\nUnrelated footer")
    blocks = doc.pages[0].blocks
    result = resolve(
        doc,
        ["parties"],
        {b.id for b in blocks},
        {
            "selections": [
                {
                    "category": "parties",
                    "state": "found",
                    "answers": [
                        {
                            "segments": [
                                {"source_id": blocks[0].id, "quote": "Alpha"},
                                {"source_id": blocks[1].id, "quote": "Corporation"},
                            ]
                        }
                    ],
                }
            ]
        },
        "synthetic",
        [{"id": "parties", "name": "Parties"}],
    )[0]
    assert result.values[0].raw_value == "Alpha\nCorporation"
    for evidence in result.values[0].evidence:
        assert doc.pages[0].text[evidence.char_start : evidence.char_end] == evidence.quote


@pytest.mark.parametrize("quote,supplied", [("invented", True), ("California", False), ("law", True)])
def test_invalid_or_ambiguous_anchors_reject_entire_answer(quote, supplied):
    doc = document("law California law")
    block = doc.pages[0].blocks[0]
    result = resolve(
        doc,
        ["governing_law"],
        {block.id} if supplied else set(),
        {
            "selections": [
                {
                    "category": "governing_law",
                    "state": "found",
                    "answers": [{"segments": [{"source_id": block.id, "quote": quote}]}],
                }
            ]
        },
        "synthetic",
        [{"id": "governing_law", "name": "Governing Law"}],
    )[0]
    assert result.status == "validation_failed"
    assert not result.values


def test_balanced_retrieval_can_reach_late_operating_clause():
    doc = document(
        "Unrelated background.\n" * 200
        + "GOVERNING LAW\nThis Agreement is governed by the laws of California."
    )
    category = {
        "id": "governing_law",
        "name": "Governing Law",
        "description": "The law governing the agreement",
        "terms": ["law"],
    }
    ranked = rank(doc, category, "hybrid", 3)
    assert any("California" in c.text for c in ranked)
    selected = select_blocks(doc, [category], 1200)
    assert any("California" in b.text for _, b in selected)
    assert sum(len(b.text) for _, b in selected) <= 1200


def test_retrieval_cache_is_bound_to_content_not_untrusted_checksum():
    category = {
        "id": "governing_law",
        "name": "Governing Law",
        "description": "Governing law",
        "terms": ["law"],
    }
    first = document("Governing law: California")
    second = document("Governing law: New York")
    second.checksum = first.checksum
    rank(first, category)
    assert "New York" in rank(second, category)[0].text


def test_nested_gemini_schema_uses_json_mode_with_application_validation():
    def respond(request):
        payload = json.loads(request.content)
        assert payload["generationConfig"]["responseMimeType"] == "application/json"
        assert "responseJsonSchema" not in payload["generationConfig"]
        return httpx.Response(
            200,
            json={
                "candidates": [
                    {
                        "content": {
                            "parts": [
                                {
                                    "text": '{"selections": [{"category":"governing_law","state":"not_found","answers":[]}]}'
                                }
                            ]
                        }
                    }
                ],
                "usageMetadata": {"totalTokenCount": 10},
            },
        )

    client = OnlineProvider("gemini", "test-only-key", transport=httpx.MockTransport(respond))
    try:
        result = client.generate("gemini-3.1-flash-lite", "synthetic", schema(["governing_law"]))
        assert result.structured_output_mode == "json_app_validated"
        assert result.requests == 1
        assert (
            resolve(
                document("Synthetic"),
                ["governing_law"],
                set(),
                result.output,
                "synthetic",
                [{"id": "governing_law", "name": "Governing Law"}],
            )[0].status
            == "not_found"
        )
    finally:
        client.close()


def test_private_completed_checkpoint_cannot_be_reused_for_another_model(tmp_path):
    import hashlib
    from types import SimpleNamespace

    from app.selections import ExtractionConfig, prompt

    from scripts.private_contract_experiment import execute

    doc = document("Synthetic title")
    definitions = [
        {
            "id": "document_name",
            "name": "Document Name",
            "description": "The contract title",
            "terms": ["title"],
        }
    ]
    config = ExtractionConfig()
    text, _ = prompt(doc, ["document_name"], config, definitions)
    saved = {
        "success": True,
        "config": config.model_dump(),
        "prompt_sha256": hashlib.sha256(text.encode()).hexdigest(),
        "attempts": [{"success": True, "requested_model": "original-model"}],
    }
    checkpoint = tmp_path / "checkpoint.json"
    checkpoint.write_text(json.dumps(saved), encoding="utf-8")
    client = SimpleNamespace(provider="groq")
    assert execute(client, "original-model", {}, doc, definitions, config, checkpoint)["cached"]
    with pytest.raises(ValueError, match="different model"):
        execute(client, "another-model", {}, doc, definitions, config, checkpoint)
    assert json.loads(checkpoint.read_text(encoding="utf-8")) == saved


def test_unprocessed_document_metrics_do_not_inherit_another_documents_usage():
    from scripts.private_contract_experiment import measured_metrics

    first = measured_metrics(
        "groq",
        "model",
        [{"status": "found"}],
        [{"attempts": [{"success": True, "requests": 1, "usage": {"total_tokens": 123}, "seconds": 1.5}]}],
    )
    second = measured_metrics("groq", "model", [{"status": "not_processed"}], [])
    assert first["total_tokens_reported"] == 123
    assert second["processed_categories"] == 0
    assert second["successful_requests"] == 0
    assert second["total_tokens_reported"] == 0
    assert second["cost_reported"] is None


def test_output_admission_limit_is_retried_with_lower_budget_not_sleep(monkeypatch):
    monkeypatch.setenv("AI_MAX_RETRIES", "1")
    seen = []

    def respond(request):
        body = json.loads(request.content)
        seen.append(body["max_tokens"])
        if len(seen) == 1:
            return httpx.Response(
                429,
                json={
                    "error": {
                        "message": "Request too large on output tokens per minute (OTPM): Limit 1000, Requested 1686. Expected output tokens exceed the enforced limit."
                    }
                },
            )
        return httpx.Response(
            200,
            json={
                "model": "qwen/qwen3.8-27b",
                "choices": [{"message": {"content": '{"selections":[]}'}, "finish_reason": "stop"}],
                "usage": {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15},
            },
        )

    client = OnlineProvider("groq", "test-only-key", transport=httpx.MockTransport(respond))
    try:
        result = client.generate("qwen/qwen3.8-27b", "synthetic", {"type": "object"}, 2048, structured=False)
        assert seen == [2048, 1000]
        assert result.requests == 2
        assert result.successful_requests == 1 and result.failed_requests == 1
        assert result.requested_output_tokens == 2048 and result.effective_output_tokens == 1000
        assert [r["status"] for r in result.request_outcomes] == [429, 200]
        assert result.adjustments == [{"reason": "provider_output_token_limit", "from": 2048, "to": 1000}]
    finally:
        client.close()


def test_output_admission_error_returns_actionable_cap_without_automatic_retry(monkeypatch):
    from app.online import ProviderError

    monkeypatch.setenv("AI_MAX_RETRIES", "0")
    client = OnlineProvider(
        "groq",
        "test-only-key",
        transport=httpx.MockTransport(
            lambda request: httpx.Response(
                429,
                json={
                    "error": {
                        "message": "Request too large on output tokens per minute (OTPM): Limit 1000, Requested 1686"
                    }
                },
            )
        ),
    )
    try:
        with pytest.raises(ProviderError) as caught:
            client.generate("qwen/qwen3.8-27b", "synthetic", {"type": "object"}, 2048, structured=False)
        assert caught.value.code == "provider_output_token_limit"
        assert caught.value.suggested_output_tokens == 1000
        assert caught.value.requests == 1 and caught.value.failed_requests == 1
    finally:
        client.close()


def test_retrieval_evaluation_uses_category_specific_annotation_offsets(monkeypatch):
    from scripts import quality_analysis

    doc = document("Alpha then Alpha")
    monkeypatch.setattr(
        quality_analysis,
        "_CATEGORY_GOLD",
        {
            (doc.checksum, "category_a"): [{"text": "Alpha", "start": 0}],
            (doc.checksum, "category_b"): [{"text": "Alpha", "start": 11}],
        },
    )
    first = quality_analysis.gold_spans(doc, "category_a", ["Alpha"])[0][0]
    second = quality_analysis.gold_spans(doc, "category_b", ["Alpha"])[0][0]
    assert first.char_start == 0
    assert second.char_start == 11
    assert quality_analysis.coverage([second], [(1, 0, 5)]) == 0
