import hashlib
import json
import urllib.request
from pathlib import Path

repo = "sentence-transformers/all-MiniLM-L6-v2"
api = json.load(urllib.request.urlopen("https://huggingface.co/api/models/" + repo))
revision = api["sha"]
assert api.get("cardData", {}).get("license") == "apache-2.0"
folder = Path(".cache/embedding")
folder.mkdir(parents=True, exist_ok=True)
records = []
for name in ["tokenizer.json", "onnx/model_quint8_avx2.onnx"]:
    url = f"https://huggingface.co/{repo}/resolve/{revision}/{name}"
    target = folder / Path(name).name
    if not target.exists():
        target.write_bytes(urllib.request.urlopen(url, timeout=90).read())
    records.append(
        {
            "url": url,
            "file": target.name,
            "bytes": target.stat().st_size,
            "sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
        }
    )
Path("data/manifests/embedding-model.json").write_text(
    json.dumps(
        {"repository": repo, "revision": revision, "license": "Apache-2.0", "files": records}, indent=2
    ),
    encoding="utf-8",
)
print(records)
