import os

import pytest
from app.providers import OllamaProvider
from app.registry import categories


@pytest.mark.skipif(os.getenv("RUN_LOCAL_MODEL") != "1", reason="Opt-in genuine local model integration")
def test_real_ollama():
    provider = OllamaProvider()
    assert provider.available(), "Install and pull the configured local model"
    result = provider.extract(
        next(c for c in categories() if c["name"] == "Governing Law"),
        "This Agreement is governed by New York law.",
    )
    assert result.quotes
    assert all(q in "This Agreement is governed by New York law." for q in result.quotes)
