"""Audit generated, duplicate and distinct verified quote denominators from local checkpoints."""

import hashlib
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)
from datasets.adapters.cuad import development_split

source = json.loads(Path("data/raw/cuad/annotations/train_separate_questions.json").read_text())["data"]
docs = [d for d in source if development_split(d["title"]) == "validation"]
out = {}
for profile, n in [("smoke", 3), ("development", 10)]:
    r = json.loads(
        (Path("reports/evaluations/runs") / ("ollama-" + profile + "-structure") / "summary.json").read_text()
    )
    key = hashlib.sha256(json.dumps(r["configuration"], sort_keys=True).encode()).hexdigest()[:20]
    raw = unique = accepted = 0
    for d in docs[:n]:
        folder = (
            Path(".cache/evaluation-checkpoints")
            / key
            / hashlib.sha256(d["paragraphs"][0]["context"].encode()).hexdigest()
        )
        for p in folder.glob("*.json"):
            x = json.loads(p.read_text())
            raw += len(x["raw_quotes"])
            unique += len(set(x["raw_quotes"]))
            accepted += len(x["result"]["values"])
    out[profile] = {
        "contracts": n,
        "generated_quotes": raw,
        "distinct_quotes": unique,
        "duplicate_quotes": raw - unique,
        "accepted_distinct_values": accepted,
        "unsupported_distinct_quotes": unique - accepted,
        "distinct_quote_source_verification_rate": accepted / unique,
        "generated_quote_acceptance_after_deduplication": accepted / raw,
    }
report = {
    "profiles": out,
    "legacy_metric_note": "evidence_verification_rate is accepted deduplicated values / generated quotes; evidence_rejection_count includes duplicate discards. Use distinct_quote_source_verification_rate for source verification of unique quotes.",
}
Path("reports/evidence-accounting.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps(report, indent=2))
