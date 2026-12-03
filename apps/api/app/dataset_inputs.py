"""Local CUAD access and a distributable synthetic canonical fixture. No hosted bulk download."""

import hashlib
import json
from pathlib import Path

from .config import hosted
from .parsing import page
from .registry import ROOT, categories
from .schemas import CanonicalDocument

PROFILES = {"synthetic": 1, "smoke": 3, "development": 10, "extended": 25, "heldout": 50, "full-test": 102}


def available_profiles():
    local = (ROOT / "data/raw/cuad/annotations/test.json").exists() and not hosted()
    return [
        {
            "id": key,
            "contracts": size,
            "available": key == "synthetic" or local,
            "split": "official held-out test"
            if key in {"heldout", "full-test"}
            else ("synthetic" if key == "synthetic" else "training-derived validation"),
        }
        for key, size in PROFILES.items()
    ]


def load_inputs(profile: str):
    if profile == "synthetic":
        location = ROOT / "apps/web/public/samples/contract.json"
        if not location.exists():
            location = Path(__file__).parent / "assets/synthetic.json"
        raw = json.loads(location.read_text(encoding="utf-8"))
        text = "\n".join(p["text"] for p in raw["pages"])
        document = CanonicalDocument(
            id="synthetic-contract",
            filename="synthetic-contract.pdf",
            checksum=hashlib.sha256(text.encode()).hexdigest(),
            pages=[page(p["number"], p["text"]) for p in raw["pages"]],
            parser="synthetic-canonical",
            route_reason="Original distributable synthetic fixture",
        )
        gold: dict[str, list[str]] = {c["id"]: [] for c in categories()}
        annotations_path = ROOT / "packages/contracts/synthetic-gold.json"
        if not annotations_path.exists():
            annotations_path = Path(__file__).parent / "assets/synthetic-gold.json"
        annotations = json.loads(annotations_path.read_text(encoding="utf-8"))
        gold.update(annotations["positive_categories"])
        source_hash = hashlib.sha256((text + json.dumps(gold, sort_keys=True)).encode()).hexdigest()
        return [{"id": document.id, "document": document.model_dump(), "gold": gold}], source_hash
    if hosted():
        raise ValueError(
            "Full CUAD inputs are not deployed. Run the online CLI locally and import aggregate results."
        )
    if profile not in PROFILES:
        raise ValueError("Unknown dataset profile")
    test = profile in {"heldout", "full-test"}
    path = ROOT / "data/raw/cuad/annotations" / ("test.json" if test else "train_separate_questions.json")
    if not path.exists():
        raise ValueError("Acquire authorized CUAD annotations locally first")
    archive = json.loads(path.read_text(encoding="utf-8"))["data"]
    selected = (
        archive
        if test
        else [d for d in archive if int(hashlib.sha256(d["title"].encode()).hexdigest(), 16) % 5 == 0]
    )
    # Match the existing adapter's exact validation rule; do not invent a new split.
    if not test:
        from datasets.adapters.cuad import development_split

        selected = [d for d in archive if development_split(d["title"]) == "validation"]
    lookup = {c["name"].casefold(): c["id"] for c in categories()}
    records = []
    for item in selected[: PROFILES[profile]]:
        context = item["paragraphs"][0]["context"]
        identifier = hashlib.sha256(context.encode()).hexdigest()
        document = CanonicalDocument(
            id=identifier,
            filename=item["title"],
            checksum=identifier,
            pages=[page(1, context)],
            parser="official-cuad-text",
            route_reason="Official text benchmark, not original PDF page geometry",
        )
        gold = {c["id"]: [] for c in categories()}
        for paragraph in item["paragraphs"]:
            if paragraph["context"] != context:
                raise ValueError("Unexpected multi-context record")
            for qa in paragraph["qas"]:
                gold[lookup[qa["question"].split('"')[1].casefold()]].extend(a["text"] for a in qa["answers"])
        records.append({"id": identifier, "document": document.model_dump(), "gold": gold})
    return records, hashlib.sha256(path.read_bytes()).hexdigest()
