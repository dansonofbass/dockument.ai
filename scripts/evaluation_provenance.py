"""Bridge exact local source-byte hashes to Git's LF-normalized source objects."""

import hashlib
import json
import subprocess
from pathlib import Path

git = ["git", "-c", "safe.directory=" + Path.cwd().resolve().as_posix() + ""]
commit = subprocess.check_output([*git, "rev-parse", "HEAD"], text=True).strip()
records = []
for name in ["extraction.py", "providers.py", "retrieval.py", "schemas.py", "normalization.py"]:
    path = "apps/api/app/" + name
    local = Path(path).read_bytes()
    committed = subprocess.check_output([*git, "show", commit + ":" + path])
    assert local.replace(b"\r\n", b"\n") == committed, "Behavioral source differs from selected Git commit"
    records.append(
        {
            "path": path,
            "local_sha256": hashlib.sha256(local).hexdigest(),
            "git_lf_sha256": hashlib.sha256(committed).hexdigest(),
            "local_newlines": "CRLF" if b"\r\n" in local else "LF",
        }
    )
path = "packages/contracts/categories.json"
local = Path(path).read_bytes()
committed = subprocess.check_output([*git, "show", commit + ":" + path])
assert local.replace(b"\r\n", b"\n") == committed
records.append(
    {
        "path": path,
        "local_sha256": hashlib.sha256(local).hexdigest(),
        "git_lf_sha256": hashlib.sha256(committed).hexdigest(),
        "local_newlines": "CRLF" if b"\r\n" in local else "LF",
    }
)
report = {
    "pipeline_source_commit": commit,
    "files": records,
    "note": "Checkpoints hash exact local bytes. CRLF/LF changes conservatively invalidate caches; Git stores LF. Recreate the recorded newline form to reproduce exact local configuration hashes. No semantic source difference was detected.",
}
Path("reports/evaluation-source-provenance.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print("Verified evaluation pipeline sources match Git commit modulo line endings:", commit)
