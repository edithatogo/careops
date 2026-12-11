# Implementation Plan: careops-legacy-migration source admission and cutover helper contract

## Phase 1: Source Disposition & Contract
- [x] Task: Audit external source availability and record disposition for `careops-legacy-migration`
  - [x] Confirm source repo/provenance or select minimal offline helper scope
- [x] Task: Write failing positive/negative tests for offline legacy mapping and reconciliation checks
  - [x] Cover missing required keys, unmapped field refusal, and read-only dry-run invariants
- [x] Task: Phase Verification & Checkpoint (see `conductor/workflow.md`)

## Phase 2: Offline Helper & Capability Registration
- [x] Task: Implement minimal offline mapping/reconciliation helper and synthetic fixtures
  - [x] Verify all positive/negative tests pass
- [x] Task: Reconcile `careops-legacy-migration` in `portfolio/module-capabilities.json` and link to `N11`
  - [x] Run `validate_public_source.py` and `Test-Harness.ps1`
- [x] Task: Phase Verification & Checkpoint (see `conductor/workflow.md`)
