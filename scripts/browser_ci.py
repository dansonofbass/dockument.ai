"""Bounded lifecycle for real HTTP browser journeys; no model credentials required."""

import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
os.environ["DATABASE_URL"] = "sqlite:///./runtime/browser-tests.db"
subprocess.run([sys.executable, "-m", "alembic", "-c", "apps/api/alembic.ini", "upgrade", "head"], check=True)
commands = [
    [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1"],
    [sys.executable, "-m", "app.workers"],
    ["node", "scripts/serve.mjs", "apps/web/out", "3000"],
]
processes = [subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for cmd in commands]
try:
    for url in ["http://127.0.0.1:8000/api/v1/health", "http://127.0.0.1:3000"]:
        for _ in range(60):
            try:
                with urllib.request.urlopen(url, timeout=1) as response:
                    if response.status == 200:
                        break
            except OSError:
                time.sleep(0.5)
        else:
            raise RuntimeError(f"Server did not become ready: {url}")
    subprocess.run(
        ["npx.cmd" if os.name == "nt" else "npx", "playwright", "test"], cwd=ROOT / "apps/web", check=True
    )
finally:
    for process in processes:
        process.terminate()
    for process in processes:
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
