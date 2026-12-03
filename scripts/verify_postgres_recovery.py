"""Actual child-process crash, durable PostgreSQL lease recovery and bounded concurrent claims."""

import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

from app.db import Document, Job, Session, now
from app.workers import claim

assert os.environ.get("DATABASE_URL", "").endswith("_test"), "Use isolated PostgreSQL test DB"
identifier = str(uuid4())
job_id = str(uuid4())
with Session.begin() as db:
    db.add(Document(id=identifier, filename="synthetic-crash.pdf", checksum=identifier, page_count=1))
    db.flush()
    db.add(
        Job(
            id=job_id, document_id=identifier, cache_key=identifier, config={}, state="queued", stage="queued"
        )
    )
process = subprocess.run(
    [sys.executable, "-c", "from app.workers import claim; import os; assert claim(); os._exit(7)"],
    check=False,
)
assert process.returncode == 7
with Session.begin() as db:
    job = db.get(Job, job_id)
    old_token = job.lease
    assert job.state == "running" and old_token
    job.lease_until = now() - timedelta(seconds=1)  # explicit deterministic clock aging after a real crash
with ThreadPoolExecutor(max_workers=4) as pool:
    results = list(pool.map(lambda _: claim(), range(4)))
winners = [r for r in results if r]
assert len(winners) == 1 and winners[0][1] != old_token
with Session.begin() as db:
    job = db.get(Job, job_id)
    assert job.attempts == 2
    job.state = "cancelled"
    job.lease = None
report = {
    "engine": "real PostgreSQL",
    "crashed_child_exit": process.returncode,
    "concurrent_claimers": 4,
    "successful_recovery_claims": len(winners),
    "old_lease_replaced": True,
    "lease_expiry": "deterministically aged in test after real child crash; not five minutes elapsed",
}
Path("reports/postgres-recovery.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps(report, indent=2))
