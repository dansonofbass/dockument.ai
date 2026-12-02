"""Small supplemental source scan. Not a substitute for a dedicated secret scanner."""

import re
import subprocess
from pathlib import Path

PATTERNS = [
    r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----",
    r"gh[pousr]_[A-Za-z0-9]{30,}",
    r"AKIA[0-9A-Z]{16}",
    r"sk-proj-[A-Za-z0-9_-]{30,}",
]
files = subprocess.check_output(
    ["git", "ls-files", "--cached", "--others", "--exclude-standard"], text=True
).splitlines()
failures = []
for name in files:
    path = Path(name)
    if not path.is_file() or path.suffix.lower() in {".png", ".webp", ".pdf", ".ttf", ".ico"}:
        continue
    text = path.read_text(encoding="utf-8", errors="ignore")
    if any(re.search(pattern, text) for pattern in PATTERNS):
        failures.append(name)
if failures:
    raise SystemExit("Potential secrets in: " + ", ".join(failures))
print(f"Supplemental secret scan passed: {len(files)} source paths inspected")
