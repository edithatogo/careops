# Implementation Plan: RIMS boundary consolidation and cross-module reconciliation

## Phase 1: Boundary Audit & Ownership Map
- [ ] Task: Inventory `modules/careops-rims/` vs `portfolio/rims/` and cross-references
  - [ ] List all RIMS schemas, contracts, scripts, and typed definitions across both locations
  - [ ] Document the canonical ownership boundary (module-internal vs cross-module portfolio contract)
- [ ] Task: Write failing/regression boundary test for RIMS ownership and references
  - [ ] Add a focused check verifying no orphaned or conflicting RIMS contract paths
- [ ] Task: Phase Verification & Checkpoint (see `conductor/workflow.md`)

## Phase 2: Source Consolidation & Handover Pruning
- [ ] Task: Consolidate module-internal files and prune overlapping root handover files
  - [ ] Move or align module-internal artifacts per the Phase 1 ownership map without breaking callers
  - [ ] Remove redundant root handover files (`AGY_HANDOVER.md`, `CODEX_HANDOVER.md`, `START_HERE.md`)
  - [ ] Update `PUBLIC_SOURCE_FILES.json` and run `portfolio-scripts/validate_public_source.py`
- [ ] Task: Phase Verification & Checkpoint (see `conductor/workflow.md`)

## Phase 3: Optional Cross-Module Links & Capability Metadata
- [ ] Task: Define minimal read-only contract for committee and workforce links
  - [ ] Write positive/negative synthetic contract tests first
  - [ ] Add minimal read-only link contract for `clinical-hub-core`/`careops-decisions` and `careops-workforce`
- [ ] Task: Reconcile `portfolio/module-capabilities.json` state once `suite_rims_direct_source_20261029` gates are met
  - [ ] Verify `harness/Test-Harness.ps1` and `portfolio-scripts/validate_public_source.py` pass
- [ ] Task: Phase Verification & Checkpoint (see `conductor/workflow.md`)
