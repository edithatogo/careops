# Implementation Plan: careops-interests declarations, management plans and committee recusal links

## Phase 1: Contract & Restricted List Design
- [ ] Task: Confirm minimal data model extending `careops-decisions` meeting interests with declaration and management-plan lifecycle
  - [ ] Parameterize executive reviewer role label cleanly
- [ ] Task: Write failing positive/negative tests for declaration, management plan, and recusal schemas
  - [ ] Cover expired review, missing mitigation plan when conflict declared, and restricted-access defaults
- [ ] Task: Phase Verification & Checkpoint (see `conductor/workflow.md`)

## Phase 2: Offline Contract & Recusal Link Adapter
- [ ] Task: Implement schema, restricted SharePoint List manifest, and synthetic fixtures
  - [ ] Verify all schema and recusal tests pass
- [ ] Task: Update `portfolio/module-capabilities.json` and run `validate_public_source.py` + `Test-Harness.ps1`
- [ ] Task: Phase Verification & Checkpoint (see `conductor/workflow.md`)
