import hashlib
import json
import zipfile
from pathlib import Path

from inspect_ollama_cpu import Remote, asset, release

root = Path(".cache/ollama/cpu")
root.mkdir(parents=True, exist_ok=True)
manifest = []
with zipfile.ZipFile(Remote()) as z:
    for i in z.infolist():
        n = i.filename
        selected = n in ["ollama.exe", "LICENSE"] or (
            n.startswith("lib/ollama/")
            and n.count("/") == 2
            and not n.endswith("/")
            and (not n.startswith("lib/ollama/ggml-cpu-") or any(s in n for s in ["alderlake", "x64"]))
        )
        if not selected:
            continue
        target = (root / n).resolve()
        if not target.is_relative_to(root.resolve()):
            raise ValueError("Unsafe path")
        data = z.read(n)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        manifest.append({"file": n, "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)})
        print(n, len(data), flush=True)
(root / "manifest.json").write_text(
    json.dumps(
        {
            "version": release["tag_name"],
            "source": asset["browser_download_url"],
            "integrity": "TLS source and ZIP per-file CRC; full archive digest not checked",
            "files": manifest,
        },
        indent=2,
    )
)
