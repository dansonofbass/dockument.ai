# Security and privacy

The verified threat boundary is a trusted single user on localhost. Uploads have a PDF magic check, 20 MiB size limit, 100-page limit, encrypted-file rejection and generated UUID paths. Origins are restricted and a configured API_TOKEN protects all API routes. Model output cannot execute tools. CSV formula prefixes are escaped. This does not provide tenant isolation or robust hostile-PDF sandboxing. Parsing now runs in a child process with a 120-second deadline. Hard memory isolation is not implemented; decompression bombs remain a risk. Shared or internet deployment of the API is unsupported.

## Implementation

`apps/api/app/main.py`

## Reproduce and verify

Run auth/origin, archive traversal, invalid upload, hallucinated evidence, cancellation and CSV tests. Never expose an unprotected Ollama port.

## Trade-off and next decision

Read the related ADR and `docs/PROJECT_STATUS.md` before changing supported behavior. Adapter existence is separate from verified runtime compatibility. Changes to parsing, schema, prompts or extraction require cache-version changes and a new saved evaluation run.
