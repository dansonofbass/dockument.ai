import shutil
from pathlib import Path

src = Path("apps/web")
dst = Path(".cache/site-public")
if dst.exists():
    raise SystemExit("Deployment source already exists; preserve and inspect it")
shutil.copytree(
    src,
    dst,
    ignore=shutil.ignore_patterns(
        "node_modules", ".next", "out", ".git", "test-results", "playwright-report", "*.tsbuildinfo"
    ),
)
shutil.copytree(src / "out", dst / "out")
(dst / ".gitignore").write_text(
    "node_modules/\n.next/\nout/\n*.tsbuildinfo\ntest-results/\nplaywright-report/\n"
)
print("Prepared isolated public source and build")
