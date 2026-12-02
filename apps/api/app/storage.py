import os
from pathlib import Path
from typing import Protocol
from uuid import UUID


class Storage(Protocol):
    def path(self, identifier: str) -> Path: ...
    def put(self, identifier: str, data: bytes) -> None: ...
    def delete(self, identifier: str) -> None: ...


class LocalStorage:
    def __init__(self):
        self.root = Path(os.getenv("STORAGE_ROOT", "runtime/files")).resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def path(self, identifier: str) -> Path:
        return self.root / f"{UUID(identifier)}.pdf"

    def put(self, identifier: str, data: bytes):
        path = self.path(identifier)
        temporary = path.with_suffix(".tmp")
        with temporary.open("xb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        temporary.replace(path)

    def delete(self, identifier: str):
        self.path(identifier).unlink(missing_ok=True)
