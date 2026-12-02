import shutil
from pathlib import Path

src = Path("apps/web")
dst = Path(".cache/site-public")
shutil.copytree(
    src,
    dst,
    dirs_exist_ok=True,
    ignore=shutil.ignore_patterns(
        "node_modules", ".next", "out", ".git", "test-results", "playwright-report", "*.tsbuildinfo", ".env", ".env.*", "*.log"
    ),
)
shutil.copytree(src / "out", dst / "out", dirs_exist_ok=True)
print("Updated isolated source and matching sample-mode build")
