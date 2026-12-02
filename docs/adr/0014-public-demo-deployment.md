# ADR 0014: Static synthetic precomputed sample only

Status: accepted for the initial implementation; unverified integrations remain conditional.

## Context and problem

Public inference would exceed resource and privacy boundaries.

## Options considered

Static synthetic precomputed sample only; Unrestricted live model endpoint.

## Decision and rationale

Static synthetic precomputed sample only. No public document processing or model-serving cost.

## Advantages

No public document processing or model-serving cost.

## Disadvantages

Precomputed mode must stay clearly labeled.

## Cost implications

No mandatory paid service is introduced. Local hardware, storage and electricity still have costs.

## Performance implications

Do not assume a speedup without measurement. See the saved smoke run and current limitations; unsupported comparisons have no reported numbers.

## Security implications

Keep processing bound to localhost, treat document text as untrusted and preserve the explicit single-user boundary. No automatic remote fallback.

## Revisit when

A real acceptance test fails, measured quality is insufficient, resource usage exceeds host capacity or multi-user deployment is required. Update this record with measured evidence rather than replacing limitations with claims.

## Implementation

`apps/web/src/components/sample.tsx`. See `docs/PROJECT_STATUS.md` for verified behavior and `docs/TESTING.md` for reproduction.

## Verified publication

Sites version 4 returned succeeded. External Edge received landing 200 with the actual GitHub link and no upload inputs on the hosted documents page. Local packaged five-route checks made zero private API calls. Native upload/review is a separate local capability. Source commit and archive provenance are in reports/site-publication.json.
