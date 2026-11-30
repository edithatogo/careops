# Tier 5 — Population and service need alignment

## Goal and scope
Aggregate-only, comparability-checked research/health-need compositions; explicit geography, population, time, topic crosswalk and denominator reconciliation.

## Contract
Missing categories are not zero need. Low publication share is not automatically an investment opportunity. Patient-level fields are rejected.

Consumes: previous tier contracts and evidence. Produces: versioned evidence products, not clinical or institutional approval.

## Source-level delivery
- `portfolio-scripts/research_observatory/needs.py`

## Must not
Depend on private RIMS fields; infer employer/author identity from names; publish credentials or private data; rewrite old Conductor histories; mark a source query a census; silently pass unavailable provider or scientific evidence.

## Operational acceptance remaining
Obtain approved public/deidentified AIHW/ABS/Queensland need measures, validate category mappings, assess research feasibility and equity with stakeholders; no empirical CHHHS prioritisation has been calculated.

## Evidence boundary
Synthetic checks demonstrate software behaviour only. An archived public-network replay is dated 12–13 November, not a new harvest. Independent review, source rights and runtime qualification are not implied.
