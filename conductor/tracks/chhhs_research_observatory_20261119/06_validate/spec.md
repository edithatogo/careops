# Tier 6 — Validation, reconciliation and release

## Goal and scope
Separate cohort decisions, exact artifact hashes, structural release receipts, safe additive installation, regression tests and an exact-parent-runtime CI workflow.

## Contract
Local compatibility tests, authored review, source release and operational acceptance are different states. No archive without exact-scope evidence.

Consumes: previous tier contracts and evidence. Produces: versioned evidence products, not clinical or institutional approval.

## Source-level delivery
- `portfolio-scripts/research_observatory/cohort.py`
- `portfolio-scripts/research_observatory/release.py`
- `portfolio-scripts/research_observatory/integration.py`

## Must not
Depend on private RIMS fields; infer employer/author identity from names; publish credentials or private data; rewrite old Conductor histories; mark a source query a census; silently pass unavailable provider or scientific evidence.

## Operational acceptance remaining
Run parent Python 3.15.1, exact-head CI, privacy/security and inventory gates, independent science review, source rights, cohort validation and native execution. Resolve PR #319 conflicts on its owner branch; do not auto-merge.

## Evidence boundary
Synthetic checks demonstrate software behaviour only. An archived public-network replay is dated 12–13 November, not a new harvest. Independent review, source rights and runtime qualification are not implied.
