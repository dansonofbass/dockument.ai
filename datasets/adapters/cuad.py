"""SQuAD-format CUAD adapter with stable document-level validation assignment."""

import hashlib
import json
from collections.abc import Iterator
from pathlib import Path
from typing import Protocol


class DatasetAdapter(Protocol):
    def records(self, path: Path) -> Iterator[dict]: ...


class CUADAdapter:
    def records(self, path: Path) -> Iterator[dict]:
        payload = json.loads(path.read_text(encoding="utf-8"))
        for document in payload["data"]:
            title = document["title"]
            paragraphs = document["paragraphs"]
            for paragraph in paragraphs:
                context = paragraph["context"]
                for qa in paragraph["qas"]:
                    for answer in qa["answers"]:
                        start = answer["answer_start"]
                        if context[start : start + len(answer["text"])] != answer["text"]:
                            raise ValueError(f"Invalid answer offset: {qa['id']}")
                    yield {"document": title, "context": context, **qa}


def development_split(document: str) -> str:
    return "validation" if int(hashlib.sha256(document.encode()).hexdigest()[:8], 16) % 5 == 0 else "train"


class FUNSDResearchAdapter:
    enabled = False

    def records(self, path: Path) -> Iterator[dict]:
        raise NotImplementedError("Phase 2 research-only adapter; verify license before acquisition")
