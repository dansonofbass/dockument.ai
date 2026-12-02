# API

Interactive OpenAPI: http://127.0.0.1:8000/docs. API prefix: `/api/v1`. If `API_TOKEN` is set, every route requires `Authorization: Bearer …`. Bind localhost by default; there is no tenant or user authorization model.

| Route | Behavior |
| --- | --- |
| GET health / readiness / capabilities | Health, DB/model readiness and honest feature flags |
| POST documents | Multipart `file`, PDF signature, 20 MiB, 100 pages, checksum deduplication |
| GET documents | `q`, `offset`, bounded `limit` |
| GET / DELETE documents/{id} | Metadata/canonical state; delete unless worker active |
| GET documents/{id}/file / pages | Original PDF / parsed canonical pages |
| POST documents/{id}/process | `{ "provider": "baseline" or "ollama", "parser": "auto", "retry": false }` |
| GET jobs/{id} | Durable state, stage, attempts and failure detail |
| POST jobs/{id}/cancel | Revoke queued/running lease; computation may finish current model call |
| GET documents/{id}/extractions | All saved extraction runs with append-only review history |
| PATCH extractions/{id}/review | `status`: accepted/rejected/edited/missing, normalized_value and note |
| GET documents/{id}/exports/json / csv | Machine output and separately labeled human reviews |
| GET schemas / schemas/contracts | Versioned official CUAD registry with baseline/experimental Ollama support flags |
| GET evaluations / evaluations/{id} | Complete saved local reports and ID lookup; no expensive public run endpoint |

Errors use FastAPI `{ "detail": … }` responses. Invalid uploads return 422; missing entities 404; missing credentials 401; blocked origins 403; active deletion or concurrent uniqueness conflicts 409. Processing returns 202 with job state, not synchronous extraction.

```powershell
curl.exe -F "file=@apps/web/public/samples/contract.pdf" http://127.0.0.1:8000/api/v1/documents
```

```python
import httpx
with open('apps/web/public/samples/contract.pdf', 'rb') as file:
    result = httpx.post('http://127.0.0.1:8000/api/v1/documents', files={'file': file}).json()
job = httpx.post(f"http://127.0.0.1:8000/api/v1/documents/{result['id']}/process",
                 json={'provider': 'baseline', 'parser': 'pypdf'}).json()
```

```javascript
const data = new FormData(); data.append('file', fileInput.files[0]);
const doc = await fetch('http://127.0.0.1:8000/api/v1/documents', {method:'POST', body:data}).then(r=>r.json());
```

Machine types are in `apps/api/app/schemas.py`; frontend types are manually aligned in `apps/web/src/lib/types.ts`. Automatic OpenAPI type generation remains unfinished.
