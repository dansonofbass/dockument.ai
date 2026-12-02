# Phase 2 reuse contract — forms remain disabled

No form or invoice extraction is enabled by this document. FUNSD has not been downloaded or redistributed. Its current rights need a separate review before research acquisition, and production examples should use synthetic or commercially permitted forms.

| Existing component | Reuse for forms | Required addition |
| --- | --- | --- |
| `main.py`, `storage.py` | Bounded upload, generated IDs, filesystem protocol, deletion | Document-type selection and per-user authorization before shared use |
| `parsing.py` | Native/scan routing, local Docling/Tesseract, real page sizes and block boxes | Preserve field relationships and ensure coordinate conversion tests |
| `schemas.py` | Versioned canonical pages, blocks, tables and optional geometry | Versioned form result schema: key, value, relation, evidence IDs |
| `workers.py`, `db.py` | Durable jobs, fenced commits, retries, cancellation, append-only reviews | Type-specific processor dispatch and configuration hash |
| `datasets/adapters/cuad.py` | DatasetAdapter protocol and disabled FUNSD scaffold | License-cleared research acquisition, isolation and adapter tests |
| `evaluation/scripts/resumable.py` | Per-category checkpoints, frozen configurations and resumable reports | Entity/relationship metrics, geometric IoU and form-specific splits |
| `pdf-viewer.tsx`, `review.tsx` | Canvas page viewer, evidence geometry, review controls and export | Key/value overlays and relationship navigation with keyboard access |

Phase 2 must be reviewed after the Phase 1 acceptance ledger is complete. Do not mix FUNSD research scores with CUAD contract metrics. Invoice line items, taxes and arithmetic validation require a separate typed domain, not reused contract categories.
