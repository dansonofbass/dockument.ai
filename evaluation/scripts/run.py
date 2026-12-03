"""Reproducible custom validation metrics; never claims official CUAD scorer equivalence."""

import argparse
import csv
import hashlib
import json
import platform
import re
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from app.extraction import extract
from app.parsing import page
from app.registry import categories
from app.schemas import CanonicalDocument

from datasets.adapters.cuad import development_split


def token_f1(prediction: str, reference: str) -> float:
    p = re.findall(r"\w+", prediction.lower())
    g = re.findall(r"\w+", reference.lower())
    if not p or not g:
        return float(p == g)
    common = sum((Counter(p) & Counter(g)).values())
    return 2 * common / (len(p) + len(g))


def run(profile: str, count: int, provider_name: str = "baseline"):
    started = time.perf_counter()
    if provider_name != "baseline":
        raise ValueError("Historical local inference is disabled; use online_benchmark.py")
    provider = None
    if provider and not provider.available():
        raise RuntimeError("Requested local model is unavailable")
    path = ROOT / "data/raw/cuad/annotations/train_separate_questions.json"
    data = json.loads(path.read_text(encoding="utf-8"))["data"]
    # This archive repeats each context in separate question paragraphs. Group by document.
    selected = [d for d in data if development_split(d["title"]) == "validation"][:count]
    category_lookup = {c["name"].casefold(): c["id"] for c in categories()}
    canonical_names = {c["name"].casefold(): c["name"] for c in categories()}
    rows, predictions = [], []
    coverage = defaultdict(lambda: {"questions": 0, "positive": 0, "spans": 0})
    for document in data:
        for paragraph in document["paragraphs"]:
            for qa in paragraph["qas"]:
                name = canonical_names[qa["question"].split('"')[1].casefold()]
                coverage[name]["questions"] += 1
                coverage[name]["positive"] += bool(qa["answers"])
                coverage[name]["spans"] += len(qa["answers"])
    for document in selected:
        context = document["paragraphs"][0]["context"]
        canonical = CanonicalDocument(
            id=document["title"],
            filename=document["title"],
            checksum=hashlib.sha256(context.encode()).hexdigest(),
            pages=[page(1, context)],
            parser="official-cuad-text",
            route_reason="evaluation annotations text; no PDF page claims",
        )
        print(f"Evaluating {document['title']} using {provider_name}", flush=True)
        found = {r.category: r for r in extract(canonical, provider=provider)}
        grouped: dict[str, list[str]] = defaultdict(list)
        for paragraph in document["paragraphs"]:
            if paragraph["context"] != context:
                raise ValueError("Unexpected multiple contexts")
            for qa in paragraph["qas"]:
                name = canonical_names[qa["question"].split('"')[1].casefold()]
                for answer in qa["answers"]:
                    if (
                        context[answer["answer_start"] : answer["answer_start"] + len(answer["text"])]
                        != answer["text"]
                    ):
                        raise ValueError("Malformed annotation offset")
                    grouped[name].append(answer["text"])
                grouped.setdefault(name, [])
        for name, answers in grouped.items():
            result = found[category_lookup[name.casefold()]]
            predicted = [v.raw_value for v in result.values]
            # Multi-span matching uses symmetric best match rather than pretending one span covers all answers.
            if predicted and answers:
                precision = sum(max(token_f1(p, g) for g in answers) for p in predicted) / len(predicted)
                recall = sum(max(token_f1(p, g) for p in predicted) for g in answers) / len(answers)
                score = 2 * precision * recall / (precision + recall) if precision + recall else 0
            else:
                score = float(not predicted and not answers)
            row = {
                "document": document["title"],
                "category": name,
                "positive": bool(answers),
                "predicted_positive": bool(predicted),
                "token_f1": score,
                "exact_match": float(set(predicted) == set(answers)),
                "supported": result.status != "unsupported",
            }
            rows.append(row)
            predictions.append({**row, "prediction": predicted, "references": answers})
    by_category = {}
    for name in canonical_names.values():
        subset = [r for r in rows if r["category"] == name]
        by_category[name] = {
            "count": len(subset),
            "token_f1": sum(r["token_f1"] for r in subset) / (len(subset) or 1),
            "exact_match": sum(r["exact_match"] for r in subset) / (len(subset) or 1),
        }
    tp = sum(r["positive"] and r["predicted_positive"] for r in rows)
    fp = sum(not r["positive"] and r["predicted_positive"] for r in rows)
    fn = sum(r["positive"] and not r["predicted_positive"] for r in rows)
    positives = [r for r in rows if r["positive"]]
    p, rec = tp / (tp + fp or 1), tp / (tp + fn or 1)
    report = {
        "id": f"{provider_name}-{profile}-v1",
        "dataset": "CUAD v1",
        "split": "training-derived validation subset",
        "documents": len(selected),
        "questions": len(rows),
        "metrics": {
            "presence_precision": p,
            "presence_recall": rec,
            "presence_f1": 2 * p * rec / (p + rec or 1),
            "positive_span_token_f1": sum(r["token_f1"] for r in positives) / (len(positives) or 1),
            "positive_exact_match": sum(r["exact_match"] for r in positives) / (len(positives) or 1),
        },
        "categories": by_category,
        "configuration": {
            "provider": provider_name,
            "model": provider.model if provider else "none",
            "model_digest": provider.digest() if provider else "none",
            "parser": "official text",
            "profile": profile,
            "split_rule": "sha256(title)[:8] modulo 5 == 0",
            "hardware": platform.platform(),
            "source_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "scoring": "custom symmetric multi-span token F1; not official scorer",
        },
        "duration_seconds": time.perf_counter() - started,
    }
    folder = ROOT / "reports/evaluations"
    if provider:
        folder = folder / "runs" / f"{provider_name}-{profile}"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "latest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    (folder / "predictions.json").write_text(json.dumps(predictions, indent=2), encoding="utf-8")
    (folder / "latest.md").write_text(
        f"# {provider_name} evaluation\n\n{report['split']}: {len(selected)} documents, {len(rows)} category questions.\n\n```json\n{json.dumps(report['metrics'], indent=2)}\n```\n\nUnsupported baseline categories count as empty predictions. Positive-only span metrics avoid inflated negative-label accuracy. No official test labels were used.\n",
        encoding="utf-8",
    )
    with (folder / "latest.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    (ROOT / "data/manifests/coverage-training.json").write_text(
        json.dumps(dict(coverage), indent=2), encoding="utf-8"
    )
    public = ROOT / "apps/web/public/reports"
    public.mkdir(parents=True, exist_ok=True)
    if not provider:
        (public / "latest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    # Raw CUAD evidence stays local; no public prediction snippets.
    print(json.dumps({"documents": len(selected), "questions": len(rows), **report["metrics"]}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--profile", choices=["smoke", "development"], default="smoke")
    parser.add_argument("--count", type=int)
    parser.add_argument("--provider", choices=["baseline"], default="baseline")
    args = parser.parse_args()
    run(args.profile, args.count or (3 if args.profile == "smoke" else 30), args.provider)
