# Specification: careops-legacy-migration source admission and cutover helper contract

## Overview
Address the untracked `careops-legacy-migration` capability (`external-source-pending-admission`, `path: null`) referenced in `conductor/native-m365-roadmap.md` and `portfolio/module-capabilities.json` by qualifying its offline mapping/cutover helper contract before `N11` cutover.

## Functional Requirements
- Confirm whether an external source repository exists for admission or whether a minimal standalone mapping/cutover helper in `CareOps` suffices.
- Define versioned offline mapping, dry-run validation, and read-only reconciliation checks with positive/negative synthetic fixtures.
- Link verified offline outputs cleanly into `native_11_cutover_20260923` (`N11`).

## Acceptance criteria
- Explicit source disposition (`admitted` or `local-minimal-helper`) recorded in `portfolio/module-capabilities.json`.
- Offline mapping/reconciliation tests pass using synthetic data only.
- Zero live tenant exports, credentials, or operational migration runs in source control.

## Non-Duplication & Out of Scope
- Reuses `native_11_cutover_20260923` (`N11`) for live cutover execution and retirement gates.
- Out of scope: live practitioner data migration or legacy environment decommissioning.
