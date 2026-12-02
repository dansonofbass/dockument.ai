import subprocess
from pathlib import Path

import pytest
from app.parsing import parse_isolated


def test_parser_timeout_is_explicit(monkeypatch):
    def stalled(*args, **kwargs):
        raise subprocess.TimeoutExpired("synthetic parser", 120)

    monkeypatch.setattr(subprocess, "run", stalled)
    with pytest.raises(RuntimeError, match="120-second"):
        parse_isolated(Path("synthetic.pdf"), "synthetic", "synthetic.pdf")
