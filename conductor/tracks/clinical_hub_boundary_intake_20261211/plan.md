# Implementation Plan: Clinical Hub and Decisions boundary refinement and committee-packet intake contract

## Phase 1: Boundary & Naming Reconciliation
- [x] Task: Document exact `clinical-hub-core` vs `careops-decisions` ownership split
  - [x] Clarify forum/agenda/minutes/packet ownership vs decision/delegation/action register ownership
  - [x] Reconcile `portfolio/careops-committees-sharepoint.v1.json` ownership and `portfolio/module-capabilities.json` descriptions
- [ ] Task: Phase Verification & Checkpoint (see `conductor/workflow.md`)

## Phase 2: Committee-Packet Intake Contract
- [x] Task: Write failing positive and negative schema tests for committee-packet intake
  - [x] Cover valid and invalid payloads from `careops-ppg`, `careops-incidents`, `careops-improvement`, and `portfolio/clinical-registry/`
- [x] Task: Add minimal versioned read-only committee-packet intake schema and synthetic fixtures
  - [x] Implement schema and fixtures and verify all positive/negative tests pass
- [ ] Task: Phase Verification & Checkpoint (see `conductor/workflow.md`)

## Phase 3: Parser Gap & Regression Verification
- [x] Task: Assess and resolve the OpenGrep TypeScript parser gap on `modules/clinical-hub-core/scripts/f06_agenda_document.ts`
  - [x] Fix or simplify the construct causing the parser gap without changing behaviour (replaced regex literal `/<!--F06_VALUE:...-->/g` with `new RegExp(...)`; verified 0 OpenGrep TS errors and `stripTypeScriptTypes` syntax OK)
- [x] Task: Run `clinical-hub-core` and portfolio boundary checks
  - [x] Verify existing tests and `portfolio-scripts/validate_public_source.py` pass
- [x] Task: Phase Verification & Checkpoint (see `conductor/workflow.md`)
