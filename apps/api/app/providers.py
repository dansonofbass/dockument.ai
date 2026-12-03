"""Legacy quote protocol for deterministic tests; production online adapters live in online.py."""

from typing import Protocol

from .schemas import ModelAnswer


class InferenceProvider(Protocol):
    def extract(self, category: dict, context: str) -> ModelAnswer: ...
