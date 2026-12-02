"""Explicitly migrate checkpoints when ONLY deterministic value normalization changed.

No inference is invented: prompt, schema, retrieval, registry, data and model must match.
An AST equivalence guard rejects every extraction change other than the normalizer call.
"""

import ast
import copy
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "apps/api"))
from app.normalization import normalize_value
from app.providers import OllamaProvider
from app.registry import categories

from evaluation.scripts.resumable import atomic


def hash_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class RemoveNormalization(ast.NodeTransformer):
    def visit_ImportFrom(self, node):
        return None if node.module == "normalization" else node

    def visit_Call(self, node):
        self.generic_visit(node)
        if isinstance(node.func, ast.Name) and node.func.id == "normalize_value":
            assert len(node.args) == 2 and not node.keywords
            expected = ast.parse('category["name"]', mode="eval").body
            assert ast.dump(node.args[0]) == ast.dump(expected)
            assert isinstance(node.args[1], ast.Name) and node.args[1].id == "quote"
            return ast.Call(func=ast.Name(id="normalize", ctx=ast.Load()), args=[node.args[1]], keywords=[])
        return node


def reuse():
    report = json.loads(
        (ROOT / "reports/evaluations/runs/ollama-development-structure/summary.json").read_text()
    )
    assert report["complete"] and report["documents"] == 10, "Finish the actual ten-contract run first"
    old = report["configuration"]
    old_key = hashlib.sha256(json.dumps(old, sort_keys=True).encode()).hexdigest()[:20]
    snapshot = ROOT / ".cache/evaluation-source" / old_key
    code = ROOT / "apps/api/app"
    assert hash_file(snapshot / "extraction.py") == old["extraction"]
    for field, name in [("prompt", "providers.py"), ("retrieval", "retrieval.py")]:
        assert hash_file(code / name) == old[field], f"{field} changed; inference reuse forbidden"
    assert (snapshot / "schemas.py").read_bytes() == (code / "schemas.py").read_bytes(), "Schema changed"
    assert hash_file(ROOT / "packages/contracts/categories.json") == old["schema"]
    assert hash_file(ROOT / "data/raw/cuad/annotations/train_separate_questions.json") == old["source_sha256"]
    provider = OllamaProvider()
    assert provider.model == old["model"] and provider.digest() == old["model_digest"]
    old_ast = ast.parse((snapshot / "extraction.py").read_text())
    new_ast = RemoveNormalization().visit(ast.parse((code / "extraction.py").read_text()))
    assert ast.dump(old_ast) == ast.dump(new_ast), "Extraction logic changed; inference reuse forbidden"
    new = {
        **old,
        "extraction": hash_file(code / "extraction.py"),
        "output_schema": hash_file(code / "schemas.py"),
        "normalization": hash_file(code / "normalization.py"),
    }
    new_key = hashlib.sha256(json.dumps(new, sort_keys=True).encode()).hexdigest()[:20]
    registry = {c["id"]: c["name"] for c in categories()}
    previous = ROOT / ".cache/evaluation-checkpoints" / old_key
    destination = ROOT / ".cache/evaluation-checkpoints" / new_key
    count = 0
    for path in previous.glob("*/*.json"):
        saved = copy.deepcopy(json.loads(path.read_text(encoding="utf-8")))
        for value in saved["result"]["values"]:
            value["normalized_value"] = normalize_value(registry[path.stem], value["raw_value"])
        saved["reused_inference_from"] = old_key
        target = destination / path.parent.name / path.name
        if not target.exists():
            atomic(target, saved)
        count += 1
    proof = {
        "source_configuration": old_key,
        "target_configuration": new_key,
        "categories": count,
        "model_digest": old["model_digest"],
        "guards": [
            "same provider/prompt",
            "same output schema",
            "same retrieval",
            "same registry",
            "same source data",
            "same model digest",
            "extraction AST equal after removing only normalization call",
        ],
        "duration_note": "Original recorded category durations retained; no new model inference claimed",
    }
    atomic(ROOT / "reports/evaluation-reuse.json", proof)
    print(json.dumps(proof, indent=2))


if __name__ == "__main__":
    reuse()
