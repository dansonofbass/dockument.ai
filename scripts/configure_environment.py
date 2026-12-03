"""Initialize canonical placeholders or hash an interactively entered owner password. Never prints secrets."""

import argparse
import getpass
import secrets
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "apps/api"))
from app.auth import password_hash

parser = argparse.ArgumentParser()
parser.add_argument(
    "--password",
    action="store_true",
    help="Prompt securely and store a new password hash/auth secret in the ignored root .env",
)
parser.add_argument(
    "--development",
    action="store_true",
    help="Mark a localhost-only development hash; rejected in production",
)
args = parser.parse_args()
path = ROOT / ".env"
if not path.exists():
    path.write_text((ROOT / ".env.example").read_text(encoding="utf-8"), encoding="utf-8")
if args.password:
    password = getpass.getpass("Owner password (hidden): ")
    hashed = password_hash(password, development=args.development)
    content = path.read_text(encoding="utf-8")
    values = {"ADMIN_PASSWORD_HASH": hashed, "AUTH_SECRET": secrets.token_urlsafe(48)}
    lines = []
    for line in content.splitlines():
        name = line.split("=", 1)[0]
        if name in values:
            line = name + "=" + values.pop(name)
        lines.append(line)
    lines.extend(key + "=" + value for key, value in values.items())
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("ADMIN_PASSWORD_HASH: configured; AUTH_SECRET: configured. No provider credentials changed.")
else:
    import os

    from app.config import load_environment

    load_environment()
    for name in [
        "GEMINI_API_KEY",
        "GROQ_API_KEY",
        "OPENROUTER_API_KEY",
        "ADMIN_PASSWORD_HASH",
        "AUTH_SECRET",
        "DATABASE_URL",
    ]:
        print(name + ": " + ("configured" if os.getenv(name) else "not configured"))
