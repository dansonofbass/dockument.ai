"""Production build with all inference credentials explicitly absent."""

import os
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parents[1]
env = dict(os.environ)
for key in (
    "GEMINI_API_KEY",
    "GROQ_API_KEY",
    "OPENROUTER_API_KEY",
    "API_TOKEN",
    "ADMIN_PASSWORD_HASH",
):
    env[key] = ""
subprocess.run(
    ["npm.cmd" if os.name == "nt" else "npm", "run", "build"],
    cwd=root / "apps/web",
    env=env,
    check=True,
)
