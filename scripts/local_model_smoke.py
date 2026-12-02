import json
import time
from pathlib import Path

from app.extraction import extract
from app.parsing import parse
from app.providers import OllamaProvider

provider = OllamaProvider()
t = time.perf_counter()
doc = parse(Path("apps/web/public/samples/contract.pdf"), "synthetic-services-model-v1", "contract.pdf")
results = extract(doc, provider=provider)
report = {
    "scope": "synthetic contract smoke; not CUAD evaluation",
    "model": provider.model,
    "digest": provider.digest(),
    "ollama_version": "0.40.19",
    "hardware": "Intel Core Ultra 5 135U CPU, 16 GB RAM; constrained available memory",
    "duration_seconds": time.perf_counter() - t,
    "category_count": len(results),
    "found": sum(r.status == "found" for r in results),
    "verification_failures": sum(r.status == "validation_failed" for r in results),
    "results": [r.model_dump() for r in results],
}
Path("reports/local-model-smoke.json").write_text(json.dumps(report, indent=2))
print(json.dumps({k: v for k, v in report.items() if k != "results"}, indent=2))
