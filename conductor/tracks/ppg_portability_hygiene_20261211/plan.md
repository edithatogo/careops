# Implementation Plan: PPG portability boundary, lockfile consolidation and capability metadata

## Phase 1: Capability Metadata & Portability Triage
- [x] Task: Reconcile `portfolio/module-capabilities.json` for `ppg-standards` and `ppg-accreditation`
  - [x] Verify existing source paths under `modules/careops-ppg/` against `policy_accreditation_20261111`
  - [x] Update capability metadata and run portfolio capability checks
- [x] Task: Classify every `check_portable_content.py` finding into parameterize vs move to `careops-deployments`
  - [x] Run `check_portable_content.py` and record the exact disposition for each flagged file (`cProfile` showed `git show` per-file overhead; switched to `git cat-file --batch`, cutting 3,925-file scan to ~5.5s)
- [x] Task: Phase Verification & Checkpoint (see `conductor/workflow.md`)

## Phase 2: Public/Deployment Separation & Test Fixtures
- [ ] Task: Parameterize or extract organisation-specific scripts and test bindings
  - [x] Allow synthetic test SharePoint hosts (`fictional`, `other`, `different`, `elsewhere`, `tenant`) and email-prefixed URLs in `check_portable_content.py` (0 non-example SharePoint hits remaining)
  - [ ] Parameterize or move remaining `organisation-specific content` scripts/URLs (`ppg_bronze_qld.py`, `ppg_qh_*.py`, `source-urls.mjs`, historical docs) out of public `careops`
  - [ ] Verify `modules/careops-ppg/scripts/check_portable_content.py` passes with 0 findings
- [ ] Task: Phase Verification & Checkpoint (see `conductor/workflow.md`)

## Phase 3: Lockfile Consolidation, Atlas integration & TS Parser Gaps
- [ ] Task: Consolidate redundant PPG lockfiles and repair Atlas integration
  - [ ] Merge or remove redundant lockfiles while keeping hash-pinned OSV-clean pins
  - [ ] Verify `Atlas pinned-source integration (Python 3.15.1)` passes (currently blocked upstream: `global-medicines-atlas` imports `orjson`, whose latest PyPI release `3.13.0` carries unpatched `CVE-2026-111182` / `PYSEC-2026-4403`)
- [x] Task: Inspect and resolve the 3 OpenGrep TypeScript parser gaps (`ppg_cloud_package.ts`, `case-intake.ts`, `full-review.ts`)
  - [x] Fix syntax/constructs causing parser gaps and verify with unit tests (replaced `/<!--PPG_VALUE:...-->/g` with `new RegExp(...)`; verified 0 OpenGrep TS errors and `stripTypeScriptTypes` syntax OK)
- [ ] Task: Phase Verification & Checkpoint (see `conductor/workflow.md`)
