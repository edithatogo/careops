# Implementation Plan: careops-legacy-migration source admission and cutover helper contract

## Phase 1: Source Disposition & Contract
- [ ] Task: Audit external source availability and record disposition for `careops-legacy-migration`
  - [ ] Confirm source repo/provenance or select minimal offline helper scope
- [ ] Task: Write failing positive/negative tests for offline legacy mapping and reconciliation checks
  - [ ] Cover missing required keys, unmapped field refusal, and read-only dry-run invariants
- [ ] Task: Phase Verification & Checkpoint (see `conductor/workflow.md`)

## Phase 2: Offline Helper & Capability Registration
- [ ] Task: Implement minimal offline mapping/reconciliation helper and synthetic fixtures
  - [ ] Verify all positive/negative tests pass
- [ ] Task: Reconcile `careops-legacy-migration` in `portfolio/module-capabilities.json` and link to `N11`
  - [ ] Run `validate_public_source.py` and `Test-Harness.ps1`
- [ ] Task: Phase Verification & Checkpoint (see `conductor/workflow.md`)
