"""Acquire official annotations only; never use held-out test labels during development."""

import csv
import hashlib
import io
import json
import re
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
API = "https://api.github.com/repos/The-Atticus-Project/cuad"


def download(url: str) -> bytes:
    with urllib.request.urlopen(url, timeout=90) as response:
        return response.read()


def safe_extract(data: bytes, target: Path):
    target = target.resolve()
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        if archive.testzip():
            raise ValueError("Corrupt ZIP")
        if sum(i.file_size for i in archive.infolist()) > 400_000_000:
            raise ValueError("Archive too large")
        for item in archive.infolist():
            name = item.filename.replace("\\", "/")
            dest = (target / name).resolve()
            if (
                not dest.is_relative_to(target)
                or ":" in name
                or (item.external_attr >> 16) & 0o170000 == 0o120000
            ):
                raise ValueError("Unsafe archive path")
        archive.extractall(target)


def acquire():
    # Deliberately pinned. Dataset upgrades require an explicit reviewed version change.
    commit = "67faa0e6023b04fcaae6cc09497ab00e5d63a2a2"
    base = f"https://raw.githubusercontent.com/The-Atticus-Project/cuad/{commit}/"
    manifests = ROOT / "data/manifests"
    manifests.mkdir(parents=True, exist_ok=True)
    registry_dir = ROOT / "packages/contracts"
    registry_dir.mkdir(parents=True, exist_ok=True)
    raw = ROOT / "data/raw/cuad"
    raw.mkdir(parents=True, exist_ok=True)
    records = []
    for name in ("category_descriptions.csv", "data.zip", "readme.md"):
        data = download(base + name)
        if (
            name == "data.zip"
            and hashlib.sha256(data).hexdigest()
            != "f8161d18bea4e9c05e78fa6dda61c19c846fb8087ea969c172753bc2f45b999a"
        ):
            raise ValueError("Official archive SHA-256 does not match pinned CUAD v1 artifact")
        (raw / name).write_bytes(data)
        records.append(
            {"file": name, "url": base + name, "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}
        )
        if name.endswith("zip"):
            safe_extract(data, raw / "annotations")
    rows = list(
        csv.DictReader(io.StringIO((raw / "category_descriptions.csv").read_text(encoding="utf-8-sig")))
    )
    print("Official CSV columns:", list(rows[0]))
    registry = []
    for row in rows:
        values = list(row.values())
        name = values[0].strip().removeprefix("Category: ")
        description = values[1].strip().removeprefix("Description: ")
        registry.append(
            {
                "id": re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_"),
                "name": name,
                "description": description,
                "instructions": "Return verbatim responsive source evidence",
                "output_type": "evidence_span",
                "multiple": True,
                "terms": name.lower().replace("-", " ").split(),
                "validation": ["nonempty evidence", "verified source offsets"],
                "schema_version": "1.0",
            }
        )
    if len(registry) != 41:
        raise ValueError(f"Unexpected category count: {len(registry)}")
    (registry_dir / "categories.json").write_text(
        json.dumps(registry, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (manifests / "cuad.json").write_text(
        json.dumps(
            {
                "dataset": "CUAD v1",
                "upstream_commit": commit,
                "files": records,
                "categories": len(registry),
                "annotations_license": "CC-BY-4.0",
                "underlying_documents": "No warranty from dataset authors; not redistributed",
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print("Files:", [str(p.relative_to(raw)) for p in raw.rglob("*.json")])


if __name__ == "__main__":
    acquire()
