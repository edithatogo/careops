# Specification: RIMS boundary consolidation and cross-module reconciliation

## Overview
Reconcile `careops-rims` from `pinned-source-pending-reconciliation` toward `integrated-source`, eliminate the ownership split between `modules/careops-rims/` and `portfolio/rims/` (alongside `portfolio/rims-field-aliases.json`, `portfolio/rims-review-lists.schema.json`, and `portfolio/typed-definitions/rims-*.definition.json`), prune overlapping root handover files (`AGY_HANDOVER.md`, `CODEX_HANDOVER.md`, `START_HERE.md`), and define optional read-only links to `clinical-hub-core`/`careops-decisions` (research governance committee items) and `careops-workforce` (affiliation lookups).

## Functional Requirements
- Produce an explicit ownership map separating module-internal schemas/scripts (`modules/careops-rims/`) from cross-module contracts (`portfolio/`).
- Consolidate module-internal definitions and prune duplicate root handover files once verified against `PUBLIC_SOURCE_FILES.json`.
- Define a minimal, optional, read-only cross-module link contract for research governance committee items (`clinical-hub-core`/`careops-decisions`) and researcher/clinician affiliation lookups (`careops-workforce`).
- Reconcile `portfolio/module-capabilities.json` state for `careops-rims` once `suite_rims_direct_source_20261029` gates are satisfied.

## Non-Functional Requirements
- Preserve existing module authority, runtime locks, licences, and provenance.
- Keep all fixtures synthetic and organisation-neutral; no live tenant data, credentials, or operational exports.

## Acceptance criteria
- Clear ownership map documented with zero broken references in `portfolio-scripts/` checks.
- Duplicate root handover files pruned and `PUBLIC_SOURCE_FILES.json` updated cleanly.
- `portfolio/module-capabilities.json` state reconciled when direct-source gates pass.
- `portfolio-scripts/validate_public_source.py` and `harness/Test-Harness.ps1` pass.

## Non-Duplication & Out of Scope
- Reuses `suite_rims_direct_source_20261029` for predecessor archival and existing RIMS utilisation/flow/medallion tracks for native reporting.
- Out of scope: live tenant writes, API credential changes, or native Power Platform deployment.
