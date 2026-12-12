# Implementation Plan: RIMS boundary consolidation and cross-module reconciliation

## Phase 1: Boundary Audit & Ownership Map
- [x] Task: Inventory `modules/careops-rims/` vs `portfolio/rims/` and cross-references
  - [x] List all RIMS schemas, contracts, scripts, and typed definitions across both locations
  - [x] Document the canonical ownership boundary (module-internal vs cross-module portfolio contract)
- [x] Task: Write failing/regression boundary test for RIMS ownership and references
  - [x] Add a focused check verifying no orphaned or conflicting RIMS contract paths
- [x] Task: Phase Verification & Checkpoint (see `conductor/workflow.md`)

## Phase 2: Source Consolidation & Handover Pruning
- [x] Task: Consolidate module-internal files and prune overlapping root handover files
  - [x] Move or align module-internal artifacts per the Phase 1 ownership map without breaking callers
  - [x] Remove redundant root handover files (`AGY_HANDOVER.md`, `CODEX_HANDOVER.md`, `START_HERE.md`)
  - [x] Update `PUBLIC_SOURCE_FILES.json` and run `portfolio-scripts/validate_public_source.py`
- [x] Task: Phase Verification & Checkpoint (see `conductor/workflow.md`)

## Phase 3: Optional Cross-Module Links & Capability Metadata
- [x] Task: Define minimal read-only contract for committee and workforce links
  - [x] Write positive/negative synthetic contract tests first
  - [x] Add minimal read-only link contract for `clinical-hub-core`/`careops-decisions` and `careops-workforce`
- [x] Task: Reconcile `portfolio/module-capabilities.json` state once `suite_rims_direct_source_20261029` gates are met (verified `edithatogo/careops-rims` private & archived; `careops-rims` promoted to `integrated-source`)
  - [x] Verify `harness/Test-Harness.ps1` and `portfolio-scripts/validate_public_source.py` pass
- [x] Task: Phase Verification & Checkpoint (see `conductor/workflow.md`)
