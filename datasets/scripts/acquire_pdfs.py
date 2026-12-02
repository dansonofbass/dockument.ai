import concurrent.futures
import hashlib
import json
import urllib.parse
import urllib.request
from pathlib import Path

root = Path("data/raw/cuad/pdfs")
root.mkdir(parents=True, exist_ok=True)
manifest_path = Path("data/manifests/cuad-pdfs.json")
if manifest_path.exists():
    revision = json.loads(manifest_path.read_text(encoding="utf-8"))["revision"]
else:
    meta = json.load(urllib.request.urlopen("https://huggingface.co/api/datasets/theatticusproject/cuad"))
    revision = meta["sha"]
rows = json.load(
    urllib.request.urlopen(
        f"https://huggingface.co/api/datasets/theatticusproject/cuad/tree/{revision}/CUAD_v1?recursive=true&limit=1000"
    )
)
rows = [r for r in rows if "/full_contract_pdf/" in r["path"] and r["path"].lower().endswith(".pdf")]


def acquire(row):
    relative = row["path"].split("/full_contract_pdf/", 1)[1]
    path = (root / relative).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError("Unsafe dataset path")
    path.parent.mkdir(parents=True, exist_ok=True)
    url = f"https://huggingface.co/datasets/theatticusproject/cuad/resolve/{revision}/" + urllib.parse.quote(
        row["path"]
    )
    if not path.exists() or path.stat().st_size != row["size"]:
        data = urllib.request.urlopen(url, timeout=60).read()
        temp = path.with_suffix(".tmp")
        temp.write_bytes(data)
        temp.replace(path)
    data = path.read_bytes()
    if len(data) != row["size"] or not data.startswith(b"%PDF-"):
        raise ValueError("PDF integrity failure")
    git_oid = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
    expected = row.get("lfs", {}).get("oid")
    if expected:
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError(f"LFS digest mismatch: {path.name}")
    elif git_oid != row["oid"]:
        raise ValueError(f"Official Git blob hash mismatch: {path.name}")
    return {
        "path": path.relative_to(Path.cwd()).as_posix() if path.is_relative_to(Path.cwd()) else str(path),
        "filename": path.name,
        "url": url,
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "upstream_git_blob": row["oid"],
    }


with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    records = list(pool.map(acquire, rows))
Path("data/manifests/cuad-pdfs.json").write_text(
    json.dumps(
        {
            "source": "official theatticusproject Hugging Face dataset",
            "revision": revision,
            "pdf_count": len(records),
            "redistribution": "Original contracts not committed; underlying rights remain separate",
            "files": records,
        },
        indent=2,
    ),
    encoding="utf-8",
)
print("Verified original PDFs", len(records), flush=True)
