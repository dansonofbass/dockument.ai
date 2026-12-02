# ADR 0005: pypdf plus optional Docling

Status: accepted for the initial implementation; unverified integrations remain conditional.

## Context and problem

Native PDFs and scans have different cost and failure profiles.

## Options considered

pypdf plus optional Docling; OCR every file / single parser.

## Decision and rationale

pypdf plus optional Docling. Fast native path and replaceable layout adapter.

## Advantages

Fast native path and replaceable layout adapter.

## Disadvantages

Layout route and model licenses remain unverified.

## Cost implications

No mandatory paid service is introduced. Local hardware, storage and electricity still have costs.

## Performance implications

Do not assume a speedup without measurement. See the saved smoke run and current limitations; unsupported comparisons have no reported numbers.

## Security implications

Keep processing bound to localhost, treat document text as untrusted and preserve the explicit single-user boundary. No automatic remote fallback.

## Revisit when

A real acceptance test fails, measured quality is insufficient, resource usage exceeds host capacity or multi-user deployment is required. Update this record with measured evidence rather than replacing limitations with claims.

## Implementation

`apps/api/app/parsing.py`. See `docs/PROJECT_STATUS.md` for verified behavior and `docs/TESTING.md` for reproduction.
