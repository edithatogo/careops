# Specification: Clinical Hub and Decisions boundary refinement and committee-packet intake contract

## Overview
Clarify the ownership and naming boundary between `modules/clinical-hub-core` (`displayName: "Committees"`, forum/agenda/minutes/packet workspace) and `modules/careops-decisions` (decision/delegation/action register), reconcile `portfolio/careops-committees-sharepoint.v1.json`, define one lightweight versioned read-only committee-packet / agenda-item intake contract for upstream producers (`careops-ppg`, `careops-incidents`, `careops-improvement`, `portfolio/clinical-registry/`), and resolve the OpenGrep TypeScript parser gap on `modules/clinical-hub-core/scripts/f06_agenda_document.ts`.

## Functional Requirements
- Document the exact ownership split between `clinical-hub-core` and `careops-decisions` and reconcile `portfolio/careops-committees-sharepoint.v1.json` and `portfolio/module-capabilities.json`.
- Define one minimal, versioned, read-only committee-packet / agenda-item intake schema with synthetic fixtures for `careops-ppg`, `careops-incidents`, `careops-improvement`, and `portfolio/clinical-registry/`.
- Add positive and negative schema validation tests for the intake contract.
- Assess and resolve the OpenGrep TypeScript parser gap on `modules/clinical-hub-core/scripts/f06_agenda_document.ts`.

## Non-Functional Requirements
- Preserve standalone optionality of both `clinical-hub-core` and `careops-decisions`.
- Keep all fixtures synthetic; no live tenant mutations, operational records, or email sends.

## Acceptance criteria
- Explicit ownership boundary documented and reflected in `portfolio/module-capabilities.json`.
- One schema-validated committee-packet intake contract with passing positive/negative synthetic tests.
- `f06_agenda_document.ts` parser gap assessed/resolved.
- Existing `clinical-hub-core` and portfolio boundary tests pass.

## Non-Duplication & Out of Scope
- Reuses `modules/clinical-hub-core/conductor/h2-native-implementation.md` for native H2 execution, concurrency, and configuration (`H2-U01-05`, `H2-R01-04`, `H1-G01-03`).
- Reuses `decisions_clinical_hub_reporting_20261111` for Power BI reporting.
- Out of scope: live tenant mutations or email sends.
