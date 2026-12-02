# Deployment

Native Windows development is the verified execution path. Docker Compose defines PostgreSQL, migrations, API, worker and static frontend. Docker daemon was unavailable, so container build and production-like PostgreSQL execution are unverified. The bundled password is development-only and the database has no host port. Host Ollama is reached through host.docker.internal; do not broaden Ollama binding beyond a trusted container network. Public sample hosting must contain synthetic artifacts only, with live upload disabled.

## Implementation

`docker-compose.yml`

## Reproduce and verify

Start Docker Desktop, run docker compose config then docker compose up --build. Verify readiness, process the synthetic sample, restart the worker during a job and test recovery.

## Trade-off and next decision

Read the related ADR and `docs/PROJECT_STATUS.md` before changing supported behavior. Adapter existence is separate from verified runtime compatibility. Changes to parsing, schema, prompts or extraction require cache-version changes and a new saved evaluation run.
