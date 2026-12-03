"""Document/category checkpoints; immutable configurations; held-out labels are scoring-only."""

import argparse
import csv
import hashlib
import json
import platform
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from app.extraction import extract
from app.parsing import page
from app.registry import categories
from app.schemas import CanonicalDocument, Extraction

from datasets.adapters.cuad import development_split
from evaluation.scripts.run import token_f1

COUNTS = {"smoke": 3, "development": 10, "extended": 25, "heldout": 50, "full-test": 102}


def atomic(path: Path, payload: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    temporary.replace(path)


def score(predicted: list[str], answers: list[str]) -> dict:
    if predicted and answers:
        p = sum(max(token_f1(x, y) for y in answers) for x in predicted) / len(predicted)
        r = sum(max(token_f1(x, y) for x in predicted) for y in answers) / len(answers)
        f1 = 2 * p * r / (p + r) if p + r else 0
    else:
        f1 = float(not predicted and not answers)
    return {
        "positive": bool(answers),
        "predicted_positive": bool(predicted),
        "token_f1": f1,
        "exact_match": float(set(predicted) == set(answers)),
    }


def aggregate(rows: list[dict]) -> dict:
    tp = sum(r["positive"] and r["predicted_positive"] for r in rows)
    fp = sum(not r["positive"] and r["predicted_positive"] for r in rows)
    fn = sum(r["positive"] and not r["predicted_positive"] for r in rows)
    precision, recall = tp / (tp + fp or 1), tp / (tp + fn or 1)
    positives = [r for r in rows if r["positive"]]
    raw = sum(r.get("raw_quotes", 0) for r in rows)
    accepted = sum(r.get("verified_quotes", 0) for r in rows)
    return {
        "precision": precision,
        "recall": recall,
        "f1": 2 * precision * recall / (precision + recall or 1),
        "false_positives": fp,
        "false_negatives": fn,
        "true_positives": tp,
        "exact_match": sum(r["exact_match"] for r in rows) / (len(rows) or 1),
        "positive_exact_match": sum(r["exact_match"] for r in positives) / (len(positives) or 1),
        "positive_token_f1": sum(r["token_f1"] for r in positives) / (len(positives) or 1),
        "evidence_verification_rate": accepted / raw if raw else None,
        "schema_failure_count": sum(bool(r.get("schema_invalid")) for r in rows),
        "validation_failure_count": sum(r.get("status") == "validation_failed" for r in rows),
        "evidence_failure_count": sum(
            bool(r.get("evidence_invalid")) and not r["predicted_positive"] for r in rows
        ),
        "evidence_rejection_count": sum(
            max(0, r.get("raw_quotes", 0) - r.get("verified_quotes", 0)) for r in rows
        ),
    }


class Recorder:
    def __init__(self, provider):
        self.provider = provider
        self.quotes: list[str] = []

    def extract(self, category, context):
        self.quotes = []
        result = self.provider.extract(category, context)
        self.quotes = result.quotes
        return result


def run(profile="smoke", provider_name="baseline", count=None, chunking="structure"):
    is_test = profile in {"heldout", "full-test"}
    source = (
        ROOT / "data/raw/cuad/annotations" / ("test.json" if is_test else "train_separate_questions.json")
    )
    data = json.loads(source.read_text(encoding="utf-8"))["data"]
    selected = data if is_test else [d for d in data if development_split(d["title"]) == "validation"]
    selected = selected[: count or COUNTS[profile]]
    if provider_name != "baseline":
        raise ValueError("Historical local inference is disabled; use online_benchmark.py")
    provider = None
    if provider and not provider.available():
        raise RuntimeError("Configured local model is unavailable")
    configuration = {
        "provider": provider_name,
        "model": provider.model if provider else "none",
        "model_digest": provider.digest() if provider else "none",
        "chunking": chunking,
        "schema": hashlib.sha256((ROOT / "packages/contracts/categories.json").read_bytes()).hexdigest(),
        "extraction": hashlib.sha256((ROOT / "apps/api/app/extraction.py").read_bytes()).hexdigest(),
        "prompt": hashlib.sha256((ROOT / "apps/api/app/providers.py").read_bytes()).hexdigest(),
        "retrieval": hashlib.sha256((ROOT / "apps/api/app/retrieval.py").read_bytes()).hexdigest(),
        "output_schema": hashlib.sha256((ROOT / "apps/api/app/schemas.py").read_bytes()).hexdigest(),
        "normalization": hashlib.sha256((ROOT / "apps/api/app/normalization.py").read_bytes()).hexdigest(),
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "scorer": "symmetric-span-v2",
    }
    key = hashlib.sha256(json.dumps(configuration, sort_keys=True).encode()).hexdigest()[:20]
    cache = ROOT / ".cache/evaluation-checkpoints" / key
    snapshot = cache / "source"
    snapshot.mkdir(parents=True, exist_ok=True)
    for name in ["extraction.py", "providers.py", "retrieval.py", "schemas.py", "normalization.py"]:
        (snapshot / name).write_bytes((ROOT / "apps/api/app" / name).read_bytes())
    destination = ROOT / "reports/evaluations/runs" / f"{provider_name}-{profile}-{chunking}"
    atomic(destination / "configuration.json", configuration)  # frozen before reading held-out answers
    rows, unverified_rows, latencies = [], [], []
    lookup = {c["name"].casefold(): c for c in categories()}
    for index, document in enumerate(selected):
        context = document["paragraphs"][0]["context"]
        doc_key = hashlib.sha256(context.encode()).hexdigest()
        canonical = CanonicalDocument(
            id=doc_key,
            filename=document["title"],
            checksum=doc_key,
            pages=[page(1, context)],
            parser="official-cuad-text",
            route_reason="Text evaluation; no PDF page claims",
        )
        outputs = {}
        for category in categories():
            checkpoint = cache / doc_key / (category["id"] + ".json")
            if checkpoint.exists():
                saved = json.loads(checkpoint.read_text(encoding="utf-8"))
            else:
                recorder = Recorder(provider) if provider else None
                started = time.perf_counter()
                result = extract(
                    canonical, recorder, category_ids={category["id"]}, structure=chunking == "structure"
                )[0]
                raw_quotes = recorder.quotes if recorder else [v.raw_value for v in result.values]
                saved = {
                    "result": result.model_dump(),
                    "raw_quotes": raw_quotes,
                    "seconds": time.perf_counter() - started,
                }
                atomic(checkpoint, saved)
            outputs[category["id"]] = saved
        # Gold labels are joined only after predictions are checkpointed.
        gold = {c["id"]: [] for c in categories()}
        for paragraph in document["paragraphs"]:
            if paragraph["context"] != context:
                raise ValueError("Unexpected multi-context CUAD record")
            for qa in paragraph["qas"]:
                category = lookup[qa["question"].split('"')[1].casefold()]
                gold[category["id"]].extend(a["text"] for a in qa["answers"])
        for category in categories():
            saved = outputs[category["id"]]
            result = Extraction.model_validate(saved["result"])
            prediction = [v.raw_value for v in result.values]
            base = {
                "document": document["title"],
                "category": category["name"],
                "status": result.status,
                "schema_invalid": (result.warning or "").startswith(
                    "Local model output failed JSON schema validation"
                ),
                "evidence_invalid": (result.warning or "").startswith("Rejected "),
                "raw_quotes": len(saved["raw_quotes"]),
                "verified_quotes": len(prediction),
                "seconds": saved["seconds"],
            }
            rows.append({**base, **score(prediction, gold[category["id"]])})
            unverified_rows.append({**base, **score(saved["raw_quotes"], gold[category["id"]])})
        latencies.append(sum(s["seconds"] for s in outputs.values()))
        report = {
            "id": f"{provider_name}-{profile}-{chunking}-{key}",
            "dataset": "CUAD v1",
            "split": "official held-out test subset" if is_test else "training-derived validation",
            "documents": index + 1,
            "requested_documents": len(selected),
            "questions": len(rows),
            "complete": index + 1 == len(selected),
            "configuration": configuration,
            "metric_schema": "presence-span-v2/validation-reasons-v1",
            "hardware": platform.platform(),
            "metrics": aggregate(rows),
            "unverified_ablation_metrics": aggregate(unverified_rows),
            "duration_seconds": sum(latencies),
            "categories": {
                c["name"]: aggregate([r for r in rows if r["category"] == c["name"]]) for c in categories()
            },
        }
        atomic(destination / "summary.json", report)
        with (destination / "categories.csv").open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        print(
            f"{provider_name}/{profile}: {index + 1}/{len(selected)} contracts, {len(rows)} questions; F1={report['metrics']['f1']:.4f}",
            flush=True,
        )
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--profile", choices=COUNTS, default="smoke")
    parser.add_argument("--provider", choices=["baseline"], default="baseline")
    parser.add_argument("--count", type=int)
    parser.add_argument("--chunking", choices=["fixed", "structure"], default="structure")
    args = parser.parse_args()
    run(args.profile, args.provider, args.count, args.chunking)
