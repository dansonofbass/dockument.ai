"""Never run destructive test fixtures against the application database."""

import os

import pytest

url = os.getenv("DATABASE_URL", "sqlite:///./runtime/tests.db")
if "test" not in url.rsplit("/", 1)[-1].lower():
    raise RuntimeError("Tests require a disposable DATABASE_URL whose database filename/name contains 'test'")
os.environ["DATABASE_URL"] = url


@pytest.fixture(autouse=True)
def preserved_engine_mode(monkeypatch):
    """Existing engine regression tests explicitly opt into nonpublic local mode.

    Showcase tests override this fixture's setting in their own module fixture.
    Production never permits the opt-out.
    """
    monkeypatch.setenv("SHOWCASE_ONLY", "false")
