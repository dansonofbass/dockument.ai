"""Verify actual packaged public routes, accessibility and absence of private API calls."""

import os
import subprocess
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
process = subprocess.Popen(["node", "scripts/serve.mjs", "apps/web/out", "3000"])
try:
    for _ in range(60):
        try:
            with urllib.request.urlopen("http://127.0.0.1:3000", timeout=1) as response:
                if response.status == 200:
                    break
        except OSError:
            time.sleep(0.5)
    else:
        raise RuntimeError("Public static build did not become ready")
    subprocess.run(
        ["npx.cmd" if os.name == "nt" else "npx", "playwright", "test", "public", "accessibility"],
        cwd=ROOT / "apps/web",
        env={**os.environ, "PUBLIC_SAMPLE_TEST": "1"},
        check=True,
    )
finally:
    process.terminate()
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        process.kill()
