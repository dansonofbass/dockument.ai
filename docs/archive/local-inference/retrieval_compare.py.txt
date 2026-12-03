"""Training-derived validation only; no held-out labels used to select retrieval policy."""

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from app.parsing import page
from app.registry import categories
from app.retrieval import chunks, retrieve
from app.schemas import CanonicalDocument
from app.semantic import SemanticIndex

from datasets.adapters.cuad import development_split

documents = json.loads(
    (ROOT / "data/raw/cuad/annotations/train_separate_questions.json").read_text(encoding="utf-8")
)["data"]
selected = [d for d in documents if development_split(d["title"]) == "validation"][:3]
registry = {c["name"].casefold(): c for c in categories()}
rows = []
for structure in [False, True]:
    for doc in selected:
        text = doc["paragraphs"][0]["context"]
        canonical = CanonicalDocument(
            id=doc["title"],
            filename=doc["title"],
            checksum="evaluation",
            pages=[page(1, text)],
            parser="official text",
            route_reason="retrieval evaluation",
        )
        candidates = chunks(canonical, structure=structure)
        started = time.perf_counter()
        index = SemanticIndex(candidates)
        index_seconds = time.perf_counter() - started
        gold = {c["id"]: [] for c in categories()}
        for paragraph in doc["paragraphs"]:
            for qa in paragraph["qas"]:
                category = registry[qa["question"].split('"')[1].casefold()]
                gold[category["id"]].extend(qa["answers"])
        for category in categories():
            answers = gold[category["id"]]
            if not answers:
                continue
            query = category["name"] + " " + " ".join(category["terms"])
            for mode in ["keyword", "semantic", "hybrid"]:
                started = time.perf_counter()
                ranked = (
                    retrieve(candidates, query)
                    if mode == "keyword"
                    else index.search(query, hybrid=mode == "hybrid")
                )
                covered = sum(
                    any(
                        c.start <= a["answer_start"]
                        and c.start + len(c.text) >= a["answer_start"] + len(a["text"])
                        for c in ranked
                    )
                    for a in answers
                )
                relevant = [
                    any(
                        c.start < a["answer_start"] + len(a["text"])
                        and c.start + len(c.text) > a["answer_start"]
                        for a in answers
                    )
                    for c in ranked
                ]
                rows.append(
                    {
                        "document": doc["title"],
                        "chunking": "structure" if structure else "fixed",
                        "retrieval": mode,
                        "recall_at_3": covered / len(answers),
                        "precision_at_3": sum(relevant) / (len(ranked) or 1),
                        "mrr": next((1 / (i + 1) for i, v in enumerate(relevant) if v), 0),
                        "search_seconds": time.perf_counter() - started,
                        "embedding_index_seconds": index_seconds,
                    }
                )
        print("Retrieval comparison", structure, doc["title"], flush=True)
report = {
    "split": "training-derived validation",
    "contracts": len(selected),
    "scope": "positive-category answer-span coverage; custom retrieval metrics",
    "embedding": "all-MiniLM-L6-v2 int8 AVX2 ONNX; mean pool and L2 normalize; 256-token embedding window",
    "summary": {},
}
for structure in ["fixed", "structure"]:
    for mode in ["keyword", "semantic", "hybrid"]:
        subset = [r for r in rows if r["chunking"] == structure and r["retrieval"] == mode]
        report["summary"][structure + "-" + mode] = {
            k: sum(r[k] for r in subset) / len(subset)
            for k in ["recall_at_3", "precision_at_3", "mrr", "search_seconds"]
        }
(ROOT / "reports/retrieval-comparison.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps(report, indent=2))
