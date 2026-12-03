> V3: current runtime uses online providers, isolated BYOK and private administrator sessions. Any local language-model experiments below are historical. Current commands: [Quickstart](QUICKSTART.md), [Benchmarks](MULTI_MODEL_BENCHMARKING.md), [Status](PROJECT_STATUS.md).

# Engineering diagrams

## System and deployment

```mermaid
flowchart LR
  Browser[Next.js browser] --> API[FastAPI localhost]
  API --> DB[(SQLite native / PostgreSQL Compose)]
  API --> Files[UUID filesystem storage]
  DB --> Worker[Separate durable worker]
  Worker --> Files
  Worker --> Model[Local Ollama]
  Worker --> DB
  Public[Hosted sample frontend] --> Synthetic[Precomputed synthetic artifacts only]
```

## Pipeline and API flow

```mermaid
flowchart TD
  Upload[Bounded PDF upload] --> Validate[Signature / encryption / page checks]
  Validate --> Register[Checksum registration]
  Register --> Queue[202 and durable job]
  Queue --> Claim[Lease claim]
  Claim --> Inspect[Native page inspection]
  Inspect --> Native[pypdf]
  Inspect --> Layout[Optional Docling / Tesseract]
  Native --> Canonical[Canonical pages and offsets]
  Layout --> Canonical
  Canonical --> Chunk[Structure-aware chunks]
  Chunk --> Retrieve[BM25-like candidates]
  Retrieve --> Extract[Baseline or local model]
  Extract --> Verify[Pydantic and quote verification]
  Verify --> Persist[Immutable extraction rows]
  Persist --> Review[Append-only human reviews]
  Review --> Export[JSON / sanitized CSV]
```

## Job lifecycle

```mermaid
stateDiagram-v2
  [*] --> queued
  queued --> running: CAS claim / lease
  running --> completed: fenced transaction
  running --> queued: transient failure and backoff
  running --> failed: exhausted attempts / invalid input
  running --> queued: stale lease recovery
  queued --> cancelled: user cancellation
  running --> cancelled: revoke lease
  failed --> queued: explicit retry
  cancelled --> queued: explicit retry
```

## Database

```mermaid
erDiagram
  documents ||--o{ processing_jobs : queues
  documents ||--o{ extraction_results : contains
  processing_jobs ||--o{ extraction_results : generates
  extraction_results ||--o{ human_reviews : reviewed_by
  documents { string id PK
    string checksum UK
    json canonical }
  processing_jobs { string id PK
    string cache_key UK
    string lease
    string state }
  extraction_results { string id PK
    string category
    json payload }
  human_reviews { string id PK
    json payload
    datetime created_at }
```

## Provider and extraction sequence

```mermaid
sequenceDiagram
  participant W as Worker
  participant R as Retrieval
  participant P as InferenceProvider
  participant O as Local Ollama
  participant V as Evidence verifier
  W->>R: Category terms and canonical chunks
  R-->>W: Bounded candidates
  W->>P: Definition and untrusted source passages
  P->>O: JSON schema, no tools
  O-->>P: Quotes only
  P-->>W: Validated ModelAnswer
  W->>V: Quotes and original canonical pages
  V-->>W: Verified real spans or rejection
```

## Human review

```mermaid
flowchart LR
  Machine[Original machine result] --> Workspace[Evidence workspace]
  PDF[Original PDF page] --> Workspace
  Workspace --> Accept[Accept / reject / edit / missing]
  Accept --> History[Append review with timestamp]
  Machine --> Export[Machine and human fields exported separately]
  History --> Export
```

## Future scaling — not implemented

```mermaid
flowchart LR
  Gateway[Authenticated tenant gateway] --> API[API replicas]
  API --> Objects[Private object storage]
  API --> Jobs[(PostgreSQL jobs and tenant data)]
  Jobs --> Workers[Bounded worker pool]
  Workers --> Servers[Private inference pool]
  Workers --> Metrics[Measured resource and quality telemetry]
```
