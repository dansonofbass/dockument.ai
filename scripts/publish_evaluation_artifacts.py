"""Publish aggregate reports only; no contracts, answers or prediction checkpoints."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
target = ROOT / "apps/web/public/reports"
target.mkdir(parents=True, exist_ok=True)
entries = []
for path in sorted((ROOT / "reports/evaluations/runs").glob("*/summary.json")):
    report = json.loads(path.read_text(encoding="utf-8"))
    if not report.get("complete"):
        continue
    name = path.parent.name + ".json"
    (target / name).write_text(json.dumps(report, indent=2), encoding="utf-8")
    entries.append(
        {
            "file": name,
            "label": f"{report['configuration']['provider']} · {report['split']} · {report['documents']} contracts",
        }
    )
(target / "index.json").write_text(json.dumps(entries, indent=2), encoding="utf-8")
print("Published aggregate reports:", len(entries))
