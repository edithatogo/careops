# Tier 4 — Funding, studies and translation

## Goal and scope
Typed research-evidence links, ClinicalTrials.gov v2 exact-NCT ingestion and result-publication linking, and explicit ARC/NHMRC/MRFF grant-file import contracts.

## Contract
A grant-output or trial-publication relationship is not expenditure efficiency, guideline uptake or a clinical effect; currencies and award bases remain separate.

Consumes: previous tier contracts and evidence. Produces: versioned evidence products, not clinical or institutional approval.

## Source-level delivery
- `portfolio-scripts/research_observatory/translation.py`
- `portfolio-scripts/research_observatory/adapters.py`
- `portfolio-scripts/research_observatory/harvest.py`

## Must not
Depend on private RIMS fields; infer employer/author identity from names; publish credentials or private data; rewrite old Conductor histories; mark a source query a census; silently pass unavailable provider or scientific evidence.

## Operational acceptance remaining
Complete ANZCTR and funder-source imports, source-specific provenance, and authorised Dimensions/Overton/patent integrations. No licensed access or procurement is assumed.

## Evidence boundary
Synthetic checks demonstrate software behaviour only. An archived public-network replay is dated 12–13 November, not a new harvest. Independent review, source rights and runtime qualification are not implied.
