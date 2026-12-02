import json
import re
from pathlib import Path

from pypdf import PdfReader

root = Path(".")
pdfs = json.loads((root / "data/manifests/cuad-pdfs.json").read_text())["files"]


def key(value):
    return re.sub("[^a-z0-9]", "", value.lower().removesuffix(".pdf"))


by = {}
for row in pdfs:
    by.setdefault(key(row["filename"]), []).append(row)
records = []
missing = []
ambiguous = []
for split, file in [("train", "train_separate_questions.json"), ("test", "test.json")]:
    for doc in json.loads((root / "data/raw/cuad/annotations" / file).read_text())["data"]:
        options = by.get(key(doc["title"]), [])
        if (
            not options
            and doc["title"]
            == "HarpoonTherapeuticsInc_20200312_10-K_EX-10.18_12051356_EX-10.18_Development Agreement"
        ):
            options = by.get(key(doc["title"] + "_Option Agreement"), [])
        if len(options) != 1:
            (missing if not options else ambiguous).append(doc["title"])
            continue
        row = options[0]
        reader = PdfReader(row["path"])
        text = "\n".join(p.extract_text() or "" for p in reader.pages)
        annotation = doc["paragraphs"][0]["context"]
        a = set(re.findall("[a-z0-9]+", annotation.lower()))
        b = set(re.findall("[a-z0-9]+", text.lower()))
        records.append(
            {
                "document": doc["title"],
                "split": split,
                "pdf": row["path"],
                "sha256": row["sha256"],
                "pages": len(reader.pages),
                "annotation_vocabulary_coverage": len(a & b) / (len(a) or 1),
                "text_characters": len(text),
            }
        )
report = {
    "matched": len(records),
    "missing": missing,
    "ambiguous": ambiguous,
    "records": records,
    "alignment_method": "normalized exact filename plus measured text vocabulary coverage; not byte-identical text",
    "low_coverage": [r["document"] for r in records if r["annotation_vocabulary_coverage"] < 0.8],
}
(root / "data/manifests/cuad-alignment.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps({k: v for k, v in report.items() if k != "records"}, indent=2))
