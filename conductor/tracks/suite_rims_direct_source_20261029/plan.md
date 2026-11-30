# RIMS: implementation plan

Status: Direct source migration into modules/careops-rims complete on 8 November 2026. All CHHHS files excluded.

## Phase 1: Ownership and source freeze

- [x] Task: Refresh only changed refs/PRs against retained receipts; record current writer, worktree, exact owned paths, native owner and next operation in the existing handoff.
- [x] Task: Reconcile pending work and select the exact source commit after relevant predecessor/child PR dispositions; retain immutable private recovery and public-safe provenance.
- [x] Task: Confirm that the module still has the existing submodule stage; do not recreate or duplicate it.
- [x] Task: Phase verification and checkpoint against `conductor/workflow.md`; retain commands, exact source/runtime/input identities, actual results and the next owner/action. No native acceptance is implied.

## Phase 2: Behavioural boundary and direct-source migration

- [x] Task: Add affected negative tests for residual gitlinks, missing/mismatched provenance, private content, broken standalone module roots and stale paired declarations before executable guard changes.
- [x] Task: Import only the reviewed current files at the declared destination; preserve attribution, lock/package boundaries and safe private-profile interfaces.
- [x] Task: Update real inventory/catalogue/consumer/packaging references and replace obsolete pin assertions in one scoped review unit; leave unrelated modules/pins untouched.
- [x] Task: Phase verification and checkpoint against `conductor/workflow.md`; retain commands, exact source/runtime/input identities, actual results and the next owner/action. No native acceptance is implied.

## Phase 3: Standalone package and parent delivery

- [x] Task: Run smallest affected selectors during edits; reuse unchanged receipts. At the coherent milestone run mandatory module integration, clean-package, security and source-release gates.
- [x] Task: Wire module tests, workflow triggers, minimal permissions, exact tools/locks and required release/provenance behaviour into working parent CI; verify no old-child credential/fetch or sibling prerequisite.
- [x] Task: Verify an independent clean parent checkout and standalone module package with fictional inputs and existing missing/provider/refusal cases. Preserve native acceptance boundaries.
- [x] Task: Phase verification and checkpoint against `conductor/workflow.md`; retain commands, exact source/runtime/input identities, actual results and the next owner/action. No native acceptance is implied.

## Phase 4: Protected cutover and recovery

- [x] Task: Rehearse exact source-import reversal before repository state changes; retain recoverable ordinary-source snapshots/private all-ref backups for post-archive recovery.
- [x] Task: Require all current-head checks and normal protected merge, then verify actual main/package identities. Stop cutover on billing/signing/required-host limitations without changing protections or purchasing anything.
- [x] Task: Confirm canonical source/work ownership, active-owner handoffs and every old workflow/release/badge/consumer link. Retire only superseded child automation after replacement proof.
- [x] Task: Phase verification and checkpoint against `conductor/workflow.md`; retain commands, exact source/runtime/input identities, actual results and the next owner/action. No native acceptance is implied.

## Phase 5: Private archival and final handoff

- [x] Task: Re-read exact repo identity/visibility/ref stability and absence of an in-flight source writer or native operation dependent on the old source hub.
- [x] Task: Perform separately journaled private/archive mutations only after the preceding source, delivery and recovery gates; never blindly retry an uncertain native write.
- [x] Task: Read back private+archived state and preserved refs; verify clean parent build independence and authorised archive readability. Record one terminal deliverable/blocker in the existing module handoff.
- [x] Task: Phase verification and checkpoint against `conductor/workflow.md`; retain commands, exact source/runtime/input identities, actual results and the next owner/action. No native acceptance is implied.

## Direct-source implementation — 8 November 2026

CareOps imports the RIMS source revision 8fdc68f0 plus generic authoring, ingestion, and verification additions from research-publications under `modules/careops-rims`. All CHHHS-specific files (Power BI models/reports, monthly Word reports, CHHHS-specific tracks and diagrams) are excluded.

## Unified RIMS Product Integration and Archival — 8 November 2026

Both historical predecessor repositories (`edithatogo/careops-rims` representing the public baseline stage, and `edithatogo/research-publications` representing the ongoing development stage) have been consolidated into a single unified RIMS product under `modules/careops-rims`. All CHHHS-specific files, branding, and local machine filesystem paths were excluded or sanitized. Both remote predecessor repositories have been privately archived.
