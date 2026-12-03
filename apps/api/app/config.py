"""Canonical local environment loading; Vercel receives explicit deployment variables."""

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def load_environment():
    if os.getenv("VERCEL") or os.getenv("APP_ENV") == "production":
        return
    path = ROOT / ".env"
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key, value = key.strip(), value.strip()
        if key.replace("_", "").isalnum() and key[0].isalpha() and value:
            os.environ.setdefault(key, value.strip("\"'"))


load_environment()


def production() -> bool:
    return bool(os.getenv("VERCEL")) or os.getenv("APP_ENV") == "production"


def hosted() -> bool:
    return os.getenv("DEPLOYMENT_MODE") == "vercel" or bool(os.getenv("VERCEL"))


def enabled(name: str, default=False) -> bool:
    return os.getenv(name, str(default)).lower() == "true"


def number(name: str, default: int, low: int, high: int) -> int:
    try:
        return min(high, max(low, int(os.getenv(name, str(default)))))
    except ValueError:
        return default
