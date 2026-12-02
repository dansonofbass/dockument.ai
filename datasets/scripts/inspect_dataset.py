"""Dataset-level integrity and leakage report without consuming held-out answer labels."""

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from datasets.adapters.cuad import development_split


def inspect():
    base = ROOT / "data/raw/cuad/annotations"
    train = json.loads((base / "train_separate_questions.json").read_text(encoding="utf-8"))["data"]
    test = json.loads((base / "test.json").read_text(encoding="utf-8"))["data"]
    train_names = [d["title"] for d in train]
    test_names = [d["title"] for d in test]
    if set(train_names) & set(test_names):
        raise ValueError("Official document split leakage")
    train_hashes = [hashlib.sha256(d["paragraphs"][0]["context"].encode()).hexdigest() for d in train]
    test_hashes = [hashlib.sha256(d["paragraphs"][0]["context"].encode()).hexdigest() for d in test]
    if set(train_hashes) & set(test_hashes):
        raise ValueError("Cross-split identical document content")
    content_splits = {}
    for record, digest in zip(train, train_hashes, strict=True):
        content_splits.setdefault(digest, set()).add(development_split(record["title"]))
    if any(len(splits) > 1 for splits in content_splits.values()):
        raise ValueError("Duplicate training content crosses development/validation split")
    malformed = []
    total = 0
    for doc in train:
        for paragraph in doc["paragraphs"]:
            for qa in paragraph["qas"]:
                total += 1
                for answer in qa["answers"]:
                    start = answer["answer_start"]
                    if paragraph["context"][start : start + len(answer["text"])] != answer["text"]:
                        malformed.append(qa["id"])
    report = {
        "dataset": "CUAD v1",
        "train_documents": len(train),
        "test_documents": len(test),
        "training_questions_separate_spans": total,
        "duplicate_train_titles": len(train_names) - len(set(train_names)),
        "duplicate_test_titles": len(test_names) - len(set(test_names)),
        "duplicate_train_content": len(train_hashes) - len(set(train_hashes)),
        "duplicate_test_content": len(test_hashes) - len(set(test_hashes)),
        "cross_split_titles": 0,
        "train_validation_duplicate_crossing": 0,
        "cross_split_content": 0,
        "malformed_training_answers": malformed,
        "pdf_mapping": "not acquired; all original PDF mappings remain unfinished",
        "held_out_labels": "not validated or used; only titles and document context hashes inspected",
    }
    (ROOT / "data/manifests/integrity.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    inspect()
