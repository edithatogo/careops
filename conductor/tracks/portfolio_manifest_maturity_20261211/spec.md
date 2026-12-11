# Specification: Portfolio manifest reconciliation and per-module M2-M7 maturity matrix

## Overview
Reconcile `portfolio/module-capabilities.json` against actual on-disk `modules/` directories (`careops-improvement`, `careops-workforce`, `careops-jmo-workflows`, `careops-medical-job-planning`, `careops-registration-assurance`, `careops-sim`, `careops-workforce-app`) and add a single lightweight per-module M0-M7 maturity tracking ledger for `careops-approve`, `careops-decisions`, `careops-process`, `careops-incidents`, `careops-costing`, `careops-finance`, and `careops-legacy-migration` as required by `conductor/native-m365-roadmap.md`.

## Functional Requirements
- Add a regression test verifying every non-planned module directory in `modules/` is accurately reflected in `portfolio/module-capabilities.json`.
- Update `portfolio/module-capabilities.json` paths and states for on-disk modules whose source already exists in `main`.
- Add a concise M0-M7 maturity matrix referencing existing `N01`-`N12` and `suite_*` evidence without duplicating module feature plans.

## Acceptance criteria
- Zero untracked `modules/*` capability drift in `portfolio/module-capabilities.json`.
- `test_module_capabilities.py`, `test_delivery_profiles.py`, and `validate_public_source.py` pass.
- Per-module M0-M7 gate status is explicit and distinguishes M1 source checks from M2-M7 native qualification.

## Non-Duplication & Out of Scope
- Reuses `suite_*_migration_20261018` for source composition and `native_01`..`native_12` for native platform delivery.
- Out of scope: creating duplicate feature tracks or claiming live M2-M7 tenant completion.
