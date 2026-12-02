import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from evaluation.scripts.resumable import aggregate, atomic, score


def test_presence_metrics_do_not_hide_false_positives():
    rows = [score(["New York"], ["New York"]), score(["wrong"], []), score([], ["missing"])]
    result = aggregate(rows)
    assert result["precision"] == 0.5 and result["recall"] == 0.5
    assert result["false_positives"] == 1 and result["false_negatives"] == 1


def test_checkpoint_replaces_complete_json(tmp_path):
    import json

    path = tmp_path / "nested" / "category.json"
    atomic(path, {"complete": False})
    atomic(path, {"complete": True, "quotes": ["synthetic"]})
    assert json.loads(path.read_text())["complete"]
    assert not path.with_suffix(".tmp").exists()


def test_schema_errors_are_separate_from_evidence_rejection():
    schema = {**score([], ["gold"]), "status": "validation_failed", "schema_invalid": True}
    evidence = {
        **score([], ["gold"]),
        "status": "validation_failed",
        "evidence_invalid": True,
        "raw_quotes": 2,
        "verified_quotes": 0,
    }
    result = aggregate([schema, evidence])
    assert result["schema_failure_count"] == 1
    assert result["validation_failure_count"] == 2
    assert result["evidence_failure_count"] == 1
    assert result["evidence_rejection_count"] == 2


def test_resume_reuses_categories_and_schema_change_invalidates(tmp_path, monkeypatch):
    """Checkpoint orchestration test; deliberately no model or real CUAD claims."""
    import json
    import shutil

    from evaluation.scripts import resumable

    original_root = resumable.ROOT
    for relative in [
        "packages/contracts/categories.json",
        *[
            "apps/api/app/" + name
            for name in ["extraction.py", "providers.py", "retrieval.py", "schemas.py", "normalization.py"]
        ],
    ]:
        target = tmp_path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(original_root / relative, target)
    source = tmp_path / "data/raw/cuad/annotations/train_separate_questions.json"
    source.parent.mkdir(parents=True)
    source.write_text(
        json.dumps(
            {
                "data": [
                    {
                        "title": "synthetic",
                        "paragraphs": [
                            {
                                "context": "This agreement is governed by New York law.",
                                "qas": [
                                    {"question": 'Find "Governing Law"', "answers": [{"text": "New York"}]}
                                ],
                            }
                        ],
                    }
                ]
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(resumable, "ROOT", tmp_path)
    monkeypatch.setattr(resumable, "development_split", lambda title: "validation")
    original_extract = resumable.extract
    calls = []

    def counted(*args, **kwargs):
        calls.append(1)
        return original_extract(*args, **kwargs)

    monkeypatch.setattr(resumable, "extract", counted)
    first = resumable.run(count=1)
    assert first["complete"] and len(calls) == 41
    assert resumable.run(count=1)["metrics"] == first["metrics"]
    assert len(calls) == 41
    schema = tmp_path / "apps/api/app/schemas.py"
    schema.write_text(schema.read_text() + "\n# changed output contract\n", encoding="utf-8")
    resumable.run(count=1)
    assert len(calls) == 82
