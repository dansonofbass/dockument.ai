import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
REGISTRY = ROOT / "packages/contracts/categories.json"
if not REGISTRY.exists():
    REGISTRY = Path(__file__).parent / "assets/categories.json"


def categories() -> list[dict]:
    return json.loads(REGISTRY.read_text(encoding="utf-8"))
