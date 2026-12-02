import hashlib
import json
from pathlib import Path

import pytest


def test_actual_original_pdf_mapping_and_hashes():
    """Real local corpus check; original contracts are intentionally absent in CI."""
    if not Path("data/raw/cuad/pdfs").exists():
        pytest.skip("Original licensed CUAD PDF corpus not acquired")
    manifest = json.loads(Path("data/manifests/cuad-alignment.json").read_text(encoding="utf-8"))
    assert manifest["matched"] == 510 and not manifest["missing"] and not manifest["ambiguous"]
    assert len({row["document"] for row in manifest["records"]}) == 510
    for row in manifest["records"]:
        path = Path(row["pdf"].replace("\\", "/"))
        assert hashlib.sha256(path.read_bytes()).hexdigest() == row["sha256"]
