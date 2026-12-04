"""Disposable PostgreSQL regression; never reads canonical application secrets."""

import os
import secrets
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def docker(*args):
    return subprocess.check_output(["docker", *args], text=True).strip()


name = "dockument-showcase-tests-" + secrets.token_hex(6)
password = secrets.token_urlsafe(32)
container = docker(
    "run",
    "--rm",
    "-d",
    "--pull=never",
    "--name",
    name,
    "-p",
    "127.0.0.1::5432",
    "-e",
    "POSTGRES_PASSWORD=" + password,
    "-e",
    "POSTGRES_DB=dockument_showcase_test",
    "postgres:17.7-alpine",
)
try:
    for _ in range(60):
        if (
            subprocess.run(
                [
                    "docker",
                    "exec",
                    container,
                    "pg_isready",
                    "-U",
                    "postgres",
                    "-d",
                    "dockument_showcase_test",
                ],
                check=False,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            ).returncode
            == 0
        ):
            break
        time.sleep(0.5)
    else:
        raise RuntimeError("Disposable PostgreSQL did not become ready")
    port = docker("port", container, "5432/tcp").rsplit(":", 1)[-1]
    env = {
        **os.environ,
        "DATABASE_URL": f"postgresql+psycopg://postgres:{password}@127.0.0.1:{port}/dockument_showcase_test",
        "APP_ENV": "test",
        "DEPLOYMENT_MODE": "local",
    }
    env.pop("VERCEL", None)
    for key in (
        "GEMINI_API_KEY",
        "GROQ_API_KEY",
        "OPENROUTER_API_KEY",
        "API_TOKEN",
        "ADMIN_PASSWORD_HASH",
    ):
        env[key] = ""
    subprocess.run(
        [
            sys.executable,
            "-m",
            "alembic",
            "-c",
            "apps/api/alembic.ini",
            "upgrade",
            "head",
        ],
        cwd=ROOT,
        env=env,
        check=True,
    )
    subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "apps/api/tests",
            "-q",
            "-p",
            "no:cacheprovider",
            "--basetemp",
            str(ROOT / "runtime" / ("postgres-showcase-tests-" + secrets.token_hex(6))),
        ],
        cwd=ROOT,
        env=env,
        check=True,
    )
    print(
        "Disposable PostgreSQL regression completed; no application database was accessed."
    )
finally:
    subprocess.run(["docker", "stop", container], check=True, stdout=subprocess.DEVNULL)
