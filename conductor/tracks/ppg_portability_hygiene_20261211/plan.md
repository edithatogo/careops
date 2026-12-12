# Implementation Plan: PPG portability boundary, lockfile consolidation and capability metadata

## Phase 1: Capability Metadata & Portability Triage
- [x] Task: Reconcile `portfolio/module-capabilities.json` for `ppg-standards` and `ppg-accreditation`
  - [x] Verify existing source paths under `modules/careops-ppg/` against `policy_accreditation_20261111`
  - [x] Update capability metadata and run portfolio capability checks
- [x] Task: Classify every `check_portable_content.py` finding into parameterize vs move to `careops-deployments`
  - [x] Run `check_portable_content.py` and record the exact disposition for each flagged file (`cProfile` showed `git show` per-file overhead; switched to `git cat-file --batch`, cutting 3,925-file scan to ~5.5s)
- [x] Task: Phase Verification & Checkpoint (see `conductor/workflow.md`)

## Phase 2: Public/Deployment Separation & Test Fixtures
- [x] Task: Parameterize or extract organisation-specific scripts and test bindings
  - [x] Allow synthetic test SharePoint hosts (`fictional`, `other`, `different`, `elsewhere`, `tenant`) and email-prefixed URLs in `check_portable_content.py` (0 non-example SharePoint hits remaining)
  - [x] Replace non-example SharePoint URLs and legacy publication and archive fixture identities. Require an explicit publication destination.
  - [x] Externalise deployment-specific origins, source profiles, aliases and operational records. Preserve the original 221 flagged files in the deployment evidence and retain reusable contracts and planning tasks in source.
  - [x] Verify the tracked portable-content check returns zero findings.
- [x] Task: Phase Verification & Checkpoint (see `conductor/workflow.md`)

## Phase 3: Lockfile Consolidation, Atlas integration & TS Parser Gaps
- [x] Task: Consolidate redundant PPG lockfiles and repair Atlas integration
  - [x] Remove the duplicate bronze lock and retain the identical version and wheel hashes in the geography lock. All 31 active locks passed OSV.
  - [x] Run the exact pinned Atlas source on Python 3.15.1 with the locked security fork and its compatible import. All 39 checks passed on local ARM64 Linux.
- [x] Task: Inspect and resolve the 3 OpenGrep TypeScript parser gaps (`ppg_cloud_package.ts`, `case-intake.ts`, `full-review.ts`)
  - [x] Retain the protected-main parser fix and reconcile the two affected Office Script hashes with the checked-in source. The clean package and both Node lanes passed on local ARM64 Linux.
- [x] Task: Phase Verification & Checkpoint (see `conductor/workflow.md`)


## Phase 4: Local runner qualification and protected release

- [x] Route the public package build, Atlas, portable content and both Node lanes to one-job local Linux runners scoped by run and attempt.
- [x] Prepare matching local routing for the required privacy check on the selected same-repository pull request.
- [x] Exercise the unprivileged local runner pre-job guard with valid and denied events. Exercise the unpacked package, Node 22 and Node 26, and the assembler rebuild on local ARM64 Linux.
- [x] Clear the 221 portability findings against the tracked index.
- [x] Reconcile the exact privacy and source-security reviews against the current release diff.
- [x] Observe the required GitHub checks on the scoped local runners and complete protected integration.
