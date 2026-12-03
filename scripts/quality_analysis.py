"""Private development error and retrieval analysis, using training-derived inputs only."""

import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "apps/api")]

from app.control_db import BenchmarkInput
from app.dataset_inputs import load_inputs
from app.db import Session
from app.extraction import verify
from app.quality_retrieval import rank
from app.registry import categories
from app.schemas import CanonicalDocument
from app.selections import ExtractionConfig, prompt

_GOLD_CACHE = {}
_CATEGORY_GOLD = {}


def locate(document, text):
    key = (document.checksum, text)
    if key not in _GOLD_CACHE:
        matches = []
        for page in document.pages:
            start = page.text.find(text)
            if start >= 0:
                matches = [SimpleNamespace(page=page.number, char_start=start, char_end=start + len(text))]
                break
        _GOLD_CACHE[key] = matches or verify(document, text)
    return _GOLD_CACHE[key]


def gold_spans(document, category, answers):
    annotated = _CATEGORY_GOLD.get((document.checksum, category), [])
    if len(annotated) == len(answers) and all(a["text"] == text for a, text in zip(annotated, answers)):
        return [
            [SimpleNamespace(page=1, char_start=a["start"], char_end=a["start"] + len(a["text"]))]
            for a in annotated
        ]
    return [locate(document, text) for text in answers]


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")


def coverage(spans, ranges):
    size = sum(e.char_end - e.char_start for e in spans)
    covered = 0
    for e in spans:
        intervals = sorted(
            (max(e.char_start, start), min(e.char_end, end))
            for page, start, end in ranges
            if page == e.page and start < e.char_end and end > e.char_start
        )
        last = e.char_start
        for start, end in intervals:
            covered += max(0, end - max(start, last))
            last = max(last, end)
    return covered / size if size else None


def improved_errors(run, records):
    """Audit every available improved checkpoint; keep each experiment's scope separate."""
    by_id = {r["id"]: r for r in records}
    studies = []
    for manifest_path in run.glob("**/quality-benchmarks/*/manifest.json"):
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        config = ExtractionConfig.model_validate(manifest["config"])
        cases, failures, questions, verified = [], [], 0, 0
        for checkpoint in manifest_path.parent.glob("checkpoints/*.json"):
            unit = json.loads(checkpoint.read_text(encoding="utf-8"))
            if unit.get("state") != "completed":
                failures.append(
                    {
                        "checkpoint": checkpoint.name,
                        "error": unit.get("error"),
                        "events": unit.get("events", []),
                    }
                )
                continue
            record = by_id.get(unit["document"])
            if record is None:
                continue
            doc = CanonicalDocument.model_validate(record["document"])
            if manifest["variant"] == "full_context":
                supplied = {b.id for p in doc.pages for b in p.blocks}
            else:
                _, supplied = prompt(doc, unit["categories"], config)
            ranges = [(p.number, b.start, b.end) for p in doc.pages for b in p.blocks if b.id in supplied]
            scores = {s["category"]: s for s in unit["scores"]}
            for result in unit["results"]:
                questions += 1
                gold = record["gold"].get(result["category"], [])
                row = scores[result["category"]]
                for value in result["values"]:
                    for e in value["evidence"]:
                        page = next(p for p in doc.pages if p.number == e["page"])
                        if page.text[e["char_start"] : e["char_end"]] != e["quote"]:
                            raise ValueError("Accepted improved evidence did not match canonical source")
                        verified += 1
                if row["exact_match"] == 1:
                    continue
                answer_coverage = [
                    coverage(s, ranges) for s in gold_spans(doc, result["category"], gold) if s
                ]
                predicted = [v["raw_value"] for v in result["values"]]
                classes = []
                if result["status"] == "validation_failed":
                    classes.append("schema_or_exact_anchor_validation_failure")
                if gold and not predicted:
                    classes.append(
                        "retrieval_failure"
                        if answer_coverage and max(answer_coverage) < 0.5
                        else "category_interpretation_or_source_selection_requires_review"
                    )
                if predicted and not gold:
                    classes.append("incorrect_category_interpretation_against_gold")
                if predicted and gold:
                    if row["token_f1"] >= 0.999:
                        classes.append("formatting_only_exact_mismatch")
                    else:
                        ratio = len(" ".join(predicted).split()) / max(1, len(" ".join(gold).split()))
                        classes.append(
                            "excessively_broad_evidence_spans"
                            if ratio > 1.5
                            else "incomplete_evidence_spans"
                            if ratio < 0.65
                            else "incorrect_source_selection_requires_review"
                        )
                    if len(predicted) > len(gold):
                        classes.append("multiple_clause_aggregation_requires_review")
                cases.append(
                    {
                        "document": record["id"],
                        "category": result["category"],
                        "score": row,
                        "context_gold_coverage": answer_coverage,
                        "failure_classes": classes,
                        "gold": gold,
                        "prediction": result,
                    }
                )
        studies.append(
            {
                "experiment": str(manifest_path.parent.relative_to(run)),
                "manifest": manifest,
                "completed_questions": questions,
                "exact_evidence_spans_rechecked": verified,
                "classification": "Exhaustive deterministic diagnostics; causal and semantic labels need human adjudication; each study has its own scope",
                "errors": cases,
                "provider_failures": failures,
            }
        )
    save(run / "improved-error-analysis.json", studies)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--run", type=Path, required=True)
    args = cli.parse_args()
    run = args.run.resolve()
    if (ROOT / "reports/private-contract-tests").resolve() not in run.parents:
        cli.error("Analysis must remain in the private report directory")
    archive = json.loads(
        (ROOT / "data/raw/cuad/annotations/train_separate_questions.json").read_text(encoding="utf-8")
    )
    names = {c["name"].casefold(): c["id"] for c in categories()}
    for item in archive["data"]:
        for paragraph in item["paragraphs"]:
            context = paragraph["context"]
            checksum = hashlib.sha256(context.encode()).hexdigest()
            for qa in paragraph["qas"]:
                category_id = names[qa["question"].split('"')[1].casefold()]
                for answer in qa["answers"]:
                    start, text = answer["answer_start"], answer["text"]
                    if context[start : start + len(text)] == text:
                        _CATEGORY_GOLD.setdefault((checksum, category_id), []).append(
                            {"text": text, "start": start}
                        )
                        _GOLD_CACHE.setdefault(
                            (checksum, text),
                            [SimpleNamespace(page=1, char_start=start, char_end=start + len(text))],
                        )
    historical = ROOT / "reports/private-contract-tests/20261203T115906Z/cuad-benchmarks"
    sources = (
        list(historical.glob("*-checkpoints.json"))
        + list(run.glob("*-original.json"))
        + list(run.glob("*-resumed.json"))
    )
    errors, counts, question_rows = [], Counter(), []
    # A resumed snapshot supersedes the older snapshot of the same run/tasks.
    latest = {}
    for source in sources:
        detail = json.loads(source.read_text(encoding="utf-8"))
        latest[detail["id"]] = detail
    for detail in latest.values():
        config = ExtractionConfig.model_validate(detail["configuration"]["extraction"])
        for task in detail["tasks"]:
            if task["state"] != "completed":
                errors.append(
                    {
                        "run": detail["id"],
                        "task": task["id"],
                        "failure_class": ["provider_failures"],
                        "state": task["state"],
                        "error": task["error"],
                    }
                )
                continue
            with Session() as db:
                record = db.get(BenchmarkInput, task["input_id"]).payload
            document = CanonicalDocument.model_validate(record["document"])
            results = task["result"]["results"]
            ids = [r["category"] for r in results]
            _, supplied = prompt(document, ids, config)
            ranges = [
                (p.number, b.start, b.end) for p in document.pages for b in p.blocks if b.id in supplied
            ]
            scores = {s["category"]: s for s in task["result"]["scores"]}
            for result in results:
                category = result["category"]
                row = scores[category]
                gold = record["gold"].get(category, [])
                spans = gold_spans(document, category, gold)
                answer_coverage = [coverage(s, ranges) for s in spans if s]
                facts = {
                    "run": detail["id"],
                    "model": task["model"],
                    "document": record["id"],
                    "category": category,
                    "score": row,
                    "gold_evidence_locatable": len(answer_coverage),
                    "gold_answers": len(gold),
                    "context_gold_coverage": answer_coverage,
                }
                question_rows.append(facts)
                if row["exact_match"] == 1:
                    continue
                classes = []
                predicted = [v["raw_value"] for v in result["values"]]
                if gold and not predicted:
                    classes += (
                        ["retrieval_failure", "missing_relevant_context"]
                        if answer_coverage and max(answer_coverage) < 0.5
                        else ["category_interpretation_or_source_selection_requires_review"]
                    )
                if predicted and not gold:
                    classes += ["incorrect_category_interpretation"]
                if predicted and gold:
                    p, g = " ".join(predicted).split(), " ".join(gold).split()
                    classes += (
                        ["excessively_broad_evidence_spans"]
                        if len(p) > 1.5 * len(g)
                        else ["incomplete_evidence_spans"]
                        if len(p) < 0.65 * len(g)
                        else ["incorrect_source_selection_requires_review"]
                    )
                    if len(predicted) > len(gold):
                        classes.append("multiple_clause_aggregation_requires_review")
                if any(v["normalized_value"] != " ".join(v["raw_value"].split()) for v in result["values"]):
                    classes.append("normalization_changed_value_requires_review")
                counts.update(classes)
                errors.append(
                    {
                        **facts,
                        "failure_class": classes,
                        "classification": "deterministic diagnostic; semantic attribution needs human adjudication",
                        "gold": gold,
                        "prediction": result,
                    }
                )
    save(
        run / "error-analysis.json",
        {
            "scope": "Every completed historical development question with imperfect exact match; no held-out inputs",
            "counts": dict(counts),
            "errors": errors,
            "questions": question_rows,
        },
    )
    records, dataset_hash = load_inputs("extended")
    improved_errors(run, records)
    registry = categories()
    methods = ["current", "full_context", "bm25", "expanded", "heading", "neighbors", "hybrid"]
    observations = []
    for record in records:
        doc = CanonicalDocument.model_validate(record["document"])
        for category in registry:
            gold = record["gold"].get(category["id"], [])
            spans = gold_spans(doc, category["id"], gold)
            locatable = [s for s in spans if s]
            if not locatable:
                continue
            for method in methods:
                ranked = rank(doc, category, method, 10)
                for k in [1, 3, 5, 10]:
                    ranges = [(c.page, c.start, c.start + len(c.text)) for c in ranked[:k]]
                    values = [coverage(s, ranges) or 0 for s in locatable]
                    observations.append(
                        {
                            "document": record["id"],
                            "category": category["id"],
                            "method": method,
                            "k": k,
                            "answer_hit": sum(v >= 0.5 for v in values) / len(values),
                            "strict_answer_recall": sum(v >= 1 for v in values) / len(values),
                            "any_answer_hit": float(any(v >= 0.5 for v in values)),
                            "mean_gold_character_coverage": sum(values) / len(values),
                            "gold_answers": len(gold),
                            "locatable_answers": len(locatable),
                        }
                    )
    aggregate = []
    for method in methods:
        for k in [1, 3, 5, 10]:
            rows = [r for r in observations if r["method"] == method and r["k"] == k]
            aggregate.append(
                {
                    "method": method,
                    "k": k,
                    "positive_questions": len(rows),
                    **{
                        metric: sum(r[metric] for r in rows) / len(rows) if rows else None
                        for metric in [
                            "answer_hit",
                            "strict_answer_recall",
                            "any_answer_hit",
                            "mean_gold_character_coverage",
                        ]
                    },
                }
            )
    save(
        run / "retrieval-evaluation.json",
        {
            "dataset_sha256": dataset_hash,
            "split": "first25 training-derived validation contracts; labels only for offline evaluation",
            "definition": "Macro positive-question recall: at least50% of a gold answer's characters covered; answer_hit averages answers, any_answer_hit requires one. Official training answer_start offsets used where valid. Full_context is the unbounded source-coverage reference (K does not limit it), not a claim it fits hosted/provider budgets.",
            "aggregates": aggregate,
            "observations": observations,
        },
    )
    print(
        json.dumps(
            {"error_class_counts": dict(counts), "retrieval_at5": [r for r in aggregate if r["k"] == 5]}
        )
    )


if __name__ == "__main__":
    main()
