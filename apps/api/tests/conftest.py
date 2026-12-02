"""Never run destructive test fixtures against the application database."""

import os

url = os.getenv("DATABASE_URL", "sqlite:///./runtime/tests.db")
if "test" not in url.rsplit("/", 1)[-1].lower():
    raise RuntimeError("Tests require a disposable DATABASE_URL whose database filename/name contains 'test'")
os.environ["DATABASE_URL"] = url
