# Specification: PPG portability boundary, lockfile consolidation and capability metadata

## Overview
Fix the public-vs-deployment boundary leaks flagged by `modules/careops-ppg/scripts/check_portable_content.py` (30+ files with organisation-specific content such as `ppg_bronze_qld.py`, `ppg_qh_collection_inventory.py`, `ppg_qh_directive_metadata.py`, `tools/external-catalogue/source-urls.mjs`, and non-example SharePoint test bindings), consolidate/trim the 6 PPG lockfiles (`requirements-atlas.lock`, `requirements-bronze*.lock`, `requirements-external-catalogue*.lock`, `requirements-xlsb.lock`), repair `Atlas pinned-source integration (Python 3.15.1)`, address the 3 OpenGrep TypeScript parser gaps (`ppg_cloud_package.ts`, `case-intake.ts`, `full-review.ts`), and reconcile `ppg-standards`/`ppg-accreditation` metadata drift in `portfolio/module-capabilities.json` against `modules/careops-ppg/conductor/tracks/policy_accreditation_20261111/`.

## Functional Requirements
- Reconcile `portfolio/module-capabilities.json` for `ppg-standards` and `ppg-accreditation` to reflect actual implemented source state.
- Classify every `check_portable_content.py` finding into parameterize (organisation-neutral) vs extract to `careops-deployments`.
- Replace non-example SharePoint bindings in PPG tests with synthetic example bindings.
- Consolidate redundant PPG lockfiles and keep all remaining locks OSV-clean.
- Repair `Atlas pinned-source integration (Python 3.15.1)` and resolve the 3 OpenGrep TypeScript parser gaps.

## Non-Functional Requirements
- Preserve existing PPGWorkbench runtime behaviour and offline qualification guarantees.
- Keep all fixtures synthetic; no operational policy text or live tenant bindings in Git.

## Acceptance criteria
- `modules/careops-ppg/scripts/check_portable_content.py` passes with 0 findings.
- Lockfile count reduced, OSV-clean, and `Atlas pinned-source integration (Python 3.15.1)` passes.
- `portfolio/module-capabilities.json` matches actual `ppg-standards`/`ppg-accreditation` source state.
- The 3 TypeScript OpenGrep parser gaps are resolved or explicitly mitigated.

## Non-Duplication & Out of Scope
- Reuses `modules/careops-ppg/conductor/tracks/policy_accreditation_20261111/` for standards/accreditation feature work.
- Out of scope: live tenant writes or operational policy text in Git.
