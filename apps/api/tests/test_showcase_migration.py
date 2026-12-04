"""Exercise the additive migration only against a new disposable database."""

import os
import sqlite3
import subprocess
import sys
from pathlib import Path


def test_additive_onboarding_migration_preserves_existing_engine_records(tmp_path):
    root = Path(__file__).resolve().parents[3]
    database = tmp_path / "showcase-migration-tests.db"
    env = {**os.environ, "DATABASE_URL": "sqlite:///" + database.as_posix(), "APP_ENV": "test"}

    def migrate(target):
        subprocess.run(
            [sys.executable, "-m", "alembic", "-c", "apps/api/alembic.ini", target[0], target[1]],
            cwd=root,
            env=env,
            check=True,
            capture_output=True,
        )

    migrate(("upgrade", "0004"))
    with sqlite3.connect(database) as db:
        db.execute(
            "INSERT INTO documents(id,filename,checksum,page_count,created_at) VALUES(?,?,?,?,?)",
            ("synthetic-migration-test", "synthetic.pdf", "a" * 64, 1, "2026-12-04 00:00:00"),
        )
        original_schema = db.execute("SELECT sql FROM sqlite_master WHERE name='documents'").fetchone()
    migrate(("upgrade", "head"))
    with sqlite3.connect(database) as db:
        assert db.execute("SELECT filename FROM documents").fetchall() == [("synthetic.pdf",)]
        assert (
            db.execute("SELECT sql FROM sqlite_master WHERE name='documents'").fetchone() == original_schema
        )
        assert db.execute("SELECT version_num FROM alembic_version").fetchone() == ("0005",)
        assert db.execute("SELECT COUNT(*) FROM early_access_requests").fetchone() == (0,)
    migrate(("downgrade", "0004"))
    with sqlite3.connect(database) as db:
        assert db.execute("SELECT filename FROM documents").fetchall() == [("synthetic.pdf",)]
    migrate(("upgrade", "head"))
