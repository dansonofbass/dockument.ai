"""Date-span canonicalization study, not independently annotated normalized legal values."""

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "apps/api"))
from app.normalization import DATE_CATEGORIES, normalize_value
from app.registry import categories

source = ROOT / "data/raw/cuad/annotations/test.json"
report_path = ROOT / "reports/evaluations/runs/baseline-full-test-structure/summary.json"
run = json.loads(report_path.read_text(encoding="utf-8"))
assert run["complete"] and run["documents"] == 102
configuration = run["configuration"]
normalizer_hash = hashlib.sha256((ROOT / "apps/api/app/normalization.py").read_bytes()).hexdigest()
assert configuration["normalization"] == normalizer_hash
key = hashlib.sha256(json.dumps(configuration, sort_keys=True).encode()).hexdigest()[:20]
cache = ROOT / ".cache/evaluation-checkpoints" / key
lookup = {c["name"].casefold(): c for c in categories()}
metrics = {
    name: {
        "positive_questions": 0,
        "unambiguous_reference_questions": 0,
        "canonicalized_reference_exact_matches": 0,
        "predicted_questions": 0,
    }
    for name in sorted(DATE_CATEGORIES)
}
for document in json.loads(source.read_text(encoding="utf-8"))["data"]:
    context = document["paragraphs"][0]["context"]
    doc_key = hashlib.sha256(context.encode()).hexdigest()
    for paragraph in document["paragraphs"]:
        for qa in paragraph["qas"]:
            category = lookup[qa["question"].split('"')[1].casefold()]
            name = category["name"]
            if name not in DATE_CATEGORIES:
                continue
            saved = json.loads((cache / doc_key / (category["id"] + ".json")).read_text(encoding="utf-8"))
            predictions = {v["normalized_value"] for v in saved["result"]["values"]}
            counts = metrics[name]
            counts["predicted_questions"] += bool(predictions)
            gold = {normalize_value(name, answer["text"]) for answer in qa["answers"]}
            counts["positive_questions"] += bool(gold)
            if gold and all(re.fullmatch(r"\d{4}-\d{2}-\d{2}", value) for value in gold):
                counts["unambiguous_reference_questions"] += 1
                counts["canonicalized_reference_exact_matches"] += predictions == gold
report = {
    "scope": "102 official test contracts; three date categories; baseline outputs",
    "reference": "CUAD raw answer spans transformed with the same conservative date normalizer",
    "limitation": "No independently annotated normalized-value gold; eligible subset excludes ambiguous references. Not legal accuracy.",
    "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
    "normalization_sha256": normalizer_hash,
    "configuration_key": key,
    "categories": metrics,
}
(ROOT / "reports/normalization-evaluation.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps(report, indent=2))
