# Implementation Plan: careops-interests declarations, management plans and committee recusal links

## Phase 1: Contract & Restricted List Design
- [x] Task: Confirm minimal data model extending `careops-decisions` meeting interests with declaration and management-plan lifecycle
  - [x] Parameterize executive reviewer role label cleanly
- [x] Task: Write failing positive/negative tests for declaration, management plan, and recusal schemas
  - [x] Cover expired review, missing mitigation plan when conflict declared, and restricted-access defaults
- [x] Task: Phase Verification & Checkpoint (see `conductor/workflow.md`)

## Phase 2: Offline Contract & Recusal Link Adapter
- [x] Task: Implement schema, restricted SharePoint List manifest, and synthetic fixtures
  - [x] Verify all schema and recusal tests pass
- [x] Task: Update `portfolio/module-capabilities.json` and run `validate_public_source.py` + `Test-Harness.ps1`
- [x] Task: Phase Verification & Checkpoint (see `conductor/workflow.md`)
