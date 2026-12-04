"""Isolated public browser regression. Never loads real provider credentials or starts a worker."""

import os
import secrets
import subprocess
import sys
import time
import urllib.request
from contextlib import ExitStack
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
for key in (
    "GEMINI_API_KEY",
    "GROQ_API_KEY",
    "OPENROUTER_API_KEY",
    "API_TOKEN",
    "ADMIN_PASSWORD_HASH",
):
    os.environ[key] = ""
os.environ.update(
    {
        "DATABASE_URL": "sqlite:///./runtime/showcase-browser-tests-"
        + secrets.token_hex(6)
        + ".db",
        "APP_ENV": "test",
        "SHOWCASE_ONLY": "true",
        "ADMIN_ENABLED": "false",
        "APP_BASE_URL": "http://127.0.0.1:13000",
        "PLAYWRIGHT_BASE_URL": "http://127.0.0.1:13000",
        "BACKEND_INTERNAL_URL": "http://127.0.0.1:18000",
        "DEPLOYMENT_MODE": "local",
        "AUTH_SECRET": secrets.token_urlsafe(40),
        "PYTHONPATH": str(ROOT / "apps/api"),
    }
)
# Explicitly empty keys prevent canonical local env loading from filling them.
os.environ.pop("VERCEL", None)
subprocess.run(
    [sys.executable, "-m", "alembic", "-c", "apps/api/alembic.ini", "upgrade", "head"],
    check=True,
)
commands = [
    [
        sys.executable,
        "-m",
        "uvicorn",
        "app.main:app",
        "--host",
        "127.0.0.1",
        "--port",
        "18000",
    ],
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
log_stack = ExitStack()
logs = [
    log_stack.enter_context(
        (ROOT / "runtime" / ("showcase-browser-" + str(i) + ".log")).open("w")
    )
    for i in range(2)
]
processes = []
try:
    for command, log in zip(commands, logs, strict=True):
        processes.append(subprocess.Popen(command, stdout=log, stderr=log))
    for url in ["http://127.0.0.1:18000/api/v1/health", "http://127.0.0.1:13000"]:
        for _ in range(60):
            if any(process.poll() is not None for process in processes):
                raise RuntimeError("An owned showcase server exited; inspect runtime/showcase-browser logs")
            try:
                with urllib.request.urlopen(url, timeout=1) as response:
                    if response.status == 200:
                        break
            except OSError:
                time.sleep(0.5)
        else:
            raise RuntimeError("Showcase server did not become ready: " + url)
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
    log_stack.close()
