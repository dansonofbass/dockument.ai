# Deployment modes

Full native local execution and core Docker Compose are verified. Public demo: https://dockument-ai-contracts.elegantninja256.chatgpt.site . Public source: https://github.com/dansonofbass/dockument.ai . The demo contains synthetic precomputed samples and aggregate evaluation artifacts, with live uploads/review/API inference disabled by NEXT_PUBLIC_DEMO_ONLY=1.

`docker compose up --build` starts PostgreSQL 17.7, migrations, API, durable worker and static frontend. Ports 8000/3000 bind loopback; PostgreSQL has no default host port. Stop native services on those ports first. Named volumes persist files and the database. The development database password is not a production credential. The non-root image creates/chowns its files directory before mounting a fresh named volume.

Actual HTTP upload→41 baseline results→human review→JSON export passed in containers. Full native Docling/Tesseract/Qwen also passed; the optional layout stack is not included in the core image and full layout-enabled containers are unverified. On this Windows host the container can reach host Ollama through host.docker.internal; networking varies across platforms. Never expose Ollama to an untrusted network.

Sites publishing reuses apps/web/.openai/hosting.json project identity, builds with sample mode, pushes matching source, packages the static output and deploys a saved version. reports/site-publication.json records native returned status. A remote tool success is publication evidence, not independent browser route validation. Keep underlying CUAD contracts, weights, credentials, environment files and raw checkpoints out of both source and hosted artifacts.

For multi-user public operation, tenant authorization, storage isolation, TLS, proxy limits, malware/memory sandboxing, backup/restore and monitoring need a separate design. Current supported private processing is local single-user. See SECURITY.md and PHASE2_REUSE.md.
