import io
import json
import urllib.request
import zipfile

release = json.load(
    urllib.request.urlopen("https://api.github.com/repos/ollama/ollama/releases/tags/v0.40.19")
)
asset = next(a for a in release["assets"] if a["name"] == "ollama-windows-amd64.zip")


class Remote(io.RawIOBase):
    def __init__(self):
        self.pos = 0
        self.size = asset["size"]
        self.url = asset["browser_download_url"]

    def seekable(self):
        return True

    def seek(self, offset, whence=0):
        self.pos = offset if whence == 0 else self.pos + offset if whence == 1 else self.size + offset
        return self.pos

    def tell(self):
        return self.pos

    def read(self, n=-1):
        n = min(n if n >= 0 else self.size - self.pos, self.size - self.pos)
        if not n:
            return b""
        req = urllib.request.Request(self.url, headers={"Range": f"bytes={self.pos}-{self.pos + n - 1}"})
        with urllib.request.urlopen(req, timeout=45) as response:
            if response.status != 206:
                raise RuntimeError(f"Server does not support bounded Range retrieval: {response.status}")
            self.url = response.url
            data = response.read(n + 1)
        if len(data) != n:
            raise RuntimeError(f"Unexpected range bytes {len(data)}, expected {n}")
        self.pos += n
        return data


if __name__ == "__main__":
    with zipfile.ZipFile(Remote()) as z:
        print(
            [
                (i.filename, i.file_size, i.compress_size)
                for i in z.infolist()
                if i.filename == "ollama.exe"
                or (i.filename.startswith("lib/ollama/") and i.filename.count("/") == 2)
            ],
            flush=True,
        )
