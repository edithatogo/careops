# Tier 1 — Consolidate external evidence

## Goal and scope
Versioned provider observations, strict identifier normalisation, exact-key conflict quarantine, cursor/count receipts and read-only bounded request routes.

## Contract
One source record is an assertion, not a publication or institutional verdict. Person/organisation/trial entities are not counted as articles.

Consumes: public provider responses, explicit source selectors and access configuration. Produces: versioned evidence products, not clinical or institutional approval.

## Source-level delivery
- `portfolio-scripts/research_observatory/model.py`
- `portfolio-scripts/research_observatory/adapters.py`
- `portfolio-scripts/research_observatory/transport.py`
- `portfolio-scripts/research_observatory/harvest.py`
- `portfolio-scripts/research_observatory/reconcile.py`

## Must not
Depend on private RIMS fields; infer employer/author identity from names; publish credentials or private data; rewrite old Conductor histories; mark a source query a census; silently pass unavailable provider or scientific evidence.

## Operational acceptance remaining
Qualify actual provider credentials/rates/rights, run complete paginated cohort discovery, independently assess affiliation and historical naming, and implement incremental restart/ETag state.

## Evidence boundary
Synthetic checks demonstrate software behaviour only. An archived public-network replay is dated 12–13 November, not a new harvest. Independent review, source rights and runtime qualification are not implied.
