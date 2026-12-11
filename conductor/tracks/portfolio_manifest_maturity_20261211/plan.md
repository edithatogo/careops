# Implementation Plan: Portfolio manifest reconciliation and per-module M2-M7 maturity matrix

## Phase 1: Manifest Drift Guard & Reconciliation
- [x] Task: Write failing test for `modules/` vs `portfolio/module-capabilities.json` alignment
  - [x] Verify every implemented directory in `modules/` has a matching capability entry or explicit exclusion
- [x] Task: Reconcile `portfolio/module-capabilities.json` entries for `careops-improvement`, `careops-workforce`, `careops-jmo-workflows`, `careops-medical-job-planning`, `careops-registration-assurance`, `careops-sim`, and `careops-workforce-app`
  - [x] Run `test_module_capabilities.py` and `test_delivery_profiles.py`
- [x] Task: Phase Verification & Checkpoint (see `conductor/workflow.md`)

## Phase 2: Per-Module M0-M7 Maturity Matrix
- [x] Task: Create compact M0-M7 maturity ledger linking `Approve`, `Decisions`, `Process`, `Incidents`, `Costing`, `Finance`, and `Legacy Migration` to `N01`-`N12`
  - [x] Record current M1 source evidence and mark M2-M7 gates open until native qualification runs
- [x] Task: Phase Verification & Checkpoint (see `conductor/workflow.md`)
