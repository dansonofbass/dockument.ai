import json
import time
from pathlib import Path

import httpx

client = httpx.Client(base_url="http://127.0.0.1:8000/api/v1", trust_env=False, timeout=15)
with Path("apps/web/public/samples/contract.pdf").open("rb") as f:
    response = client.post("/documents", files={"file": ("synthetic.pdf", f, "application/pdf")})
    response.raise_for_status()
    doc = response.json()
job = client.post(
    "/documents/" + doc["id"] + "/process", json={"provider": "baseline", "parser": "pypdf"}
).json()
for _ in range(90):
    status = client.get("/jobs/" + job["id"]).json()
    if status["state"] in ["completed", "failed"]:
        break
    time.sleep(1)
assert status["state"] == "completed", status
results = client.get("/documents/" + doc["id"] + "/extractions").json()
results = [r for r in results if r["job_id"] == job["id"]]
assert len(results) == 41
law = next(r for r in results if r["category"] == "governing_law")
review = client.patch(
    "/extractions/" + law["id"] + "/review",
    json={"status": "edited", "normalized_value": "New York", "note": "Docker/PostgreSQL real flow"},
)
review.raise_for_status()
export = client.get("/documents/" + doc["id"] + "/exports/json")
export.raise_for_status()
report = {
    "database": "PostgreSQL 17.7 in Docker",
    "frontend_status": httpx.get("http://127.0.0.1:3000").status_code,
    "readiness": client.get("/readiness").json(),
    "job_state": status["state"],
    "results": len(results),
    "review_status": review.json()["reviews"][-1]["status"],
    "json_export_status": export.status_code,
    "document_id": doc["id"],
}
Path("reports/docker-verification.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps(report, indent=2))
