# ADR 0004: Next.js App Router static export

Status: accepted for the initial implementation; unverified integrations remain conditional.

## Context and problem

The public sample should be static-hostable while local UI calls FastAPI.

## Options considered

Next.js App Router static export; SPA-only Vite / SSR deployment.

## Decision and rationale

Next.js App Router static export. One frontend for local and sample modes.

## Advantages

One frontend for local and sample modes.

## Disadvantages

Dynamic document route uses query id to permit static export.

## Cost implications

No mandatory paid service is introduced. Local hardware, storage and electricity still have costs.

## Performance implications

Do not assume a speedup without measurement. See the saved smoke run and current limitations; unsupported comparisons have no reported numbers.

## Security implications

Keep processing bound to localhost, treat document text as untrusted and preserve the explicit single-user boundary. No automatic remote fallback.

## Revisit when

A real acceptance test fails, measured quality is insufficient, resource usage exceeds host capacity or multi-user deployment is required. Update this record with measured evidence rather than replacing limitations with claims.

## Implementation

`apps/web/next.config.ts`. See `docs/PROJECT_STATUS.md` for verified behavior and `docs/TESTING.md` for reproduction.
