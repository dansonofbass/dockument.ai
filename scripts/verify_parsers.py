"""Real parser/OCR measurements, with actual geometry and source verification assertions."""

import json
from pathlib import Path

from app.extraction import verify
from app.parsing import parse

fixtures = {
    "native": Path("apps/web/public/samples/contract.pdf"),
    "scanned": Path("data/fixtures/synthetic/scanned-contract.pdf"),
    "mixed": Path("data/fixtures/synthetic/mixed-contract.pdf"),
}
rows = []
for name, path in fixtures.items():
    for strategy in ("pypdf", "docling", "auto"):
        doc = parse(path, name, path.name, strategy)
        evidence = verify(doc, "This Agreement shall be governed by the laws of the State of New York.")
        if strategy != "pypdf" or name == "native":
            assert evidence, (name, strategy, "missing real source quote")
            assert evidence[0].page == 1
        if doc.parser.startswith("docling"):
            assert all(p.width and p.height for p in doc.pages)
            assert any(b.bbox for p in doc.pages for b in p.blocks)
            assert all(
                0 <= b.start < b.end <= len(p.text) and p.text[b.start : b.end] == b.text
                for p in doc.pages
                for b in p.blocks
            )
        rows.append(
            {
                "fixture": name,
                "strategy": strategy,
                "parser": doc.parser,
                "pages": len(doc.pages),
                "characters": sum(len(p.text) for p in doc.pages),
                "seconds": doc.duration_seconds,
                "ocr_pages": [p.number for p in doc.pages if p.ocr],
                "source_quote_verified": bool(evidence),
                "blocks_with_geometry": sum(bool(b.bbox) for p in doc.pages for b in p.blocks),
                "warnings": doc.warnings,
            }
        )
        print(rows[-1], flush=True)
        if strategy == "docling":
            Path(f".cache/{name}-docling.json").write_text(doc.model_dump_json(), encoding="utf-8")
Path("reports/parser-comparison.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")
