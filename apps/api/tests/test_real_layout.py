import os
from pathlib import Path

import pytest
from app.extraction import verify
from app.parsing import parse


@pytest.mark.skipif(os.getenv("RUN_LAYOUT") != "1", reason="Opt-in genuine local layout/OCR integration")
@pytest.mark.parametrize("name", ["scanned-contract.pdf", "mixed-contract.pdf"])
def test_real_scanned_and_mixed(name):
    document = parse(Path("data/fixtures/synthetic") / name, "synthetic", name, "auto")
    assert document.parser in {"docling+rapidocr-onnx", "docling+tesseract"}
    assert len(document.pages) == 2
    assert verify(document, "This Agreement shall be governed by the laws of the State of New York.")
    for p in document.pages:
        assert p.text.strip()
        assert all(p.text[b.start : b.end] == b.text for b in p.blocks)
        assert any(b.bbox and b.bbox_origin for b in p.blocks)


@pytest.mark.skipif(os.getenv("RUN_LAYOUT") != "1", reason="Opt-in genuine local table conversion")
def test_real_synthetic_table():
    path = Path("data/fixtures/synthetic/table-contract.pdf")
    document = parse(path, "synthetic-table", path.name, "docling")
    table = document.pages[0].tables[0]
    assert table["num_rows"] == 4 and table["num_cols"] == 3
    assert [c["text"] for c in table["table_cells"]] == [
        "Service",
        "Frequency",
        "Fee",
        "Research",
        "Monthly",
        "100",
        "Review",
        "Quarterly",
        "200",
        "Support",
        "Annual",
        "300",
    ]
