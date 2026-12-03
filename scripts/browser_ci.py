"""Bounded lifecycle for real HTTP browser journeys; no model credentials required."""

import os
import secrets
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
os.environ["DATABASE_URL"] = (
    "sqlite:///./runtime/browser-tests-" + secrets.token_hex(6) + ".db"
)
os.environ["APP_ENV"] = "test"
os.environ["ADMIN_ENABLED"] = "true"
os.environ["APP_BASE_URL"] = "http://127.0.0.1:13000"
os.environ["PLAYWRIGHT_BASE_URL"] = "http://127.0.0.1:13000"
os.environ["BACKEND_INTERNAL_URL"] = "http://127.0.0.1:18000"
os.environ["DEPLOYMENT_MODE"] = "local"
os.environ["ADMIN_USERNAME"] = "ADMIN"
os.environ["AUTH_SECRET"] = secrets.token_urlsafe(40)
os.environ["E2E_ADMIN_PASSWORD"] = secrets.token_urlsafe(24)
sys.path.insert(0, str(ROOT / "apps/api"))
from app.auth import password_hash

os.environ["ADMIN_PASSWORD_HASH"] = password_hash(
    os.environ["E2E_ADMIN_PASSWORD"], development=True
)
subprocess.run(
    [sys.executable, "-m", "alembic", "-c", "apps/api/alembic.ini", "upgrade", "head"],
    check=True,
)
commands = [
    [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "18000"],
    [sys.executable, "-m", "app.workers"],
    [
        "node",
        "apps/web/node_modules/next/dist/bin/next",
        "start",
        "apps/web",
        "--hostname",
        "127.0.0.1",
        "--port",
        "13000",
    ],
]
processes = [
    subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for cmd in commands
]
try:
    for url in ["http://127.0.0.1:18000/api/v1/health", "http://127.0.0.1:13000"]:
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
        ["npx.cmd" if os.name == "nt" else "npx", "playwright", "test"],
        cwd=ROOT / "apps/web",
        check=True,
    )
finally:
    for process in processes:
        process.terminate()
    for process in processes:
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
