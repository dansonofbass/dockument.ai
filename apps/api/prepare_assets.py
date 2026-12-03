"""Bundle only redistributable category metadata and the original synthetic fixture."""

import shutil
from pathlib import Path

root = Path(__file__).resolve().parents[2]
assets = Path(__file__).parent / "app/assets"
assets.mkdir(exist_ok=True)
for source, destination in [
    (root / "packages/contracts/categories.json", assets / "categories.json"),
    (root / "packages/contracts/free-tier-models.json", assets / "free-tier-models.json"),
    (root / "packages/contracts/synthetic-gold.json", assets / "synthetic-gold.json"),
    (root / "apps/web/public/samples/contract.json", assets / "synthetic.json"),
]:
    shutil.copyfile(source, destination)
print("Prepared redistributable metadata and synthetic fixture only")
