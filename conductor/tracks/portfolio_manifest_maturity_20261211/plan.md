# Implementation Plan: Portfolio manifest reconciliation and per-module M2-M7 maturity matrix

## Phase 1: Manifest Drift Guard & Reconciliation
- [ ] Task: Write failing test for `modules/` vs `portfolio/module-capabilities.json` alignment
  - [ ] Verify every implemented directory in `modules/` has a matching capability entry or explicit exclusion
- [ ] Task: Reconcile `portfolio/module-capabilities.json` entries for `careops-improvement`, `careops-workforce`, `careops-jmo-workflows`, `careops-medical-job-planning`, `careops-registration-assurance`, `careops-sim`, and `careops-workforce-app`
  - [ ] Run `test_module_capabilities.py` and `test_delivery_profiles.py`
- [ ] Task: Phase Verification & Checkpoint (see `conductor/workflow.md`)

## Phase 2: Per-Module M0-M7 Maturity Matrix
- [ ] Task: Create compact M0-M7 maturity ledger linking `Approve`, `Decisions`, `Process`, `Incidents`, `Costing`, `Finance`, and `Legacy Migration` to `N01`-`N12`
  - [ ] Record current M1 source evidence and mark M2-M7 gates open until native qualification runs
- [ ] Task: Phase Verification & Checkpoint (see `conductor/workflow.md`)
