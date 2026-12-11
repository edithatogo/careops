# Implementation Plan: PPG portability boundary, lockfile consolidation and capability metadata

## Phase 1: Capability Metadata & Portability Triage
- [ ] Task: Reconcile `portfolio/module-capabilities.json` for `ppg-standards` and `ppg-accreditation`
  - [ ] Verify existing source paths under `modules/careops-ppg/` against `policy_accreditation_20261111`
  - [ ] Update capability metadata and run portfolio capability checks
- [ ] Task: Classify every `check_portable_content.py` finding into parameterize vs move to `careops-deployments`
  - [ ] Run `check_portable_content.py` and record the exact disposition for each flagged file
- [ ] Task: Phase Verification & Checkpoint (see `conductor/workflow.md`)

## Phase 2: Public/Deployment Separation & Test Fixtures
- [ ] Task: Parameterize or extract organisation-specific scripts and test bindings
  - [ ] Update PPG test fixtures to use synthetic example SharePoint bindings
  - [ ] Parameterize or move organisation-specific scripts/URLs out of public `careops`
  - [ ] Verify `modules/careops-ppg/scripts/check_portable_content.py` passes with 0 findings
- [ ] Task: Phase Verification & Checkpoint (see `conductor/workflow.md`)

## Phase 3: Lockfile Consolidation, Atlas integration & TS Parser Gaps
- [ ] Task: Consolidate redundant PPG lockfiles and repair Atlas integration
  - [ ] Merge or remove redundant lockfiles while keeping hash-pinned OSV-clean pins
  - [ ] Verify `Atlas pinned-source integration (Python 3.15.1)` passes
- [ ] Task: Inspect and resolve the 3 OpenGrep TypeScript parser gaps (`ppg_cloud_package.ts`, `case-intake.ts`, `full-review.ts`)
  - [ ] Fix syntax/constructs causing parser gaps and verify with unit tests
- [ ] Task: Phase Verification & Checkpoint (see `conductor/workflow.md`)
