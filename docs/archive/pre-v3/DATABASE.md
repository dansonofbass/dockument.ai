# Database and workers

`apps/api/app/db.py` defines document metadata/canonical JSON, durable processing jobs, immutable extraction result rows and append-only human review rows. Alembic manages schema revision 0001. PostgreSQL is the primary shared-worker path; SQLite is a convenient single-user development fallback. JSON stores nested canonical/evidence structures, so this is not a fully relational table per page/value/span design.

Jobs use compare-and-set claims, UUID lease fencing, heartbeat, bounded retry and cancellation. Result insertion and completed state commit in one transaction. A stale worker cannot commit after its token is revoked. File deletion and database deletion use controlled generated paths; tests exercise cleanup and cascade behavior.

## Actual verification

PostgreSQL 17.7 ran through Docker Desktop. Migrations upgraded successfully and Alembic reported no drift. The actual PostgreSQL + local model + Docling test suite passed 28 tests (four dependency deprecation warnings). Tests are destructive: use a separate `dockument_test` database, never a user's data database.

`scripts/verify_postgres_recovery.py` used a separate `dockument_recovery_test` database. A real child claimed a job then exited with code 7. Its lease was deliberately aged rather than waiting five minutes. Four concurrent claim attempts produced exactly one new lease, attempts=2; cancellation and fencing were checked. See `reports/postgres-recovery.json`.

`scripts/verify_compose.py` exercised actual HTTP upload, a separate container worker, 41 baseline result rows, human edit and JSON export with PostgreSQL. See `reports/docker-verification.json`. An initial named-volume ownership defect caused upload failure; the image now creates/chowns the files directory before switching to its non-root user.

## Trade-offs and growth

A database queue keeps deployment small and transactions simple. Redis/Celery add another service and are unnecessary before measured contention. PostgreSQL provides shared persistence but does not make local filesystem storage multi-host safe. Move to object storage, migrations for queryable nested entities, separate worker pools and tenant authorization only when needed. Recovery tests validate consistency, not exactly-once external side effects.
