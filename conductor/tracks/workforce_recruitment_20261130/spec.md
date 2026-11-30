# Workforce recruitment — MoSCoW requirements

Proposed initial standalone standard-M365 pilot baseline, pending business-owner confirmation and native acceptance. A Must is an acceptance criterion, not evidence of implementation. This is the source-tree companion to the full [28-requirement issue record](https://github.com/edithatogo/careops/issues/372#issuecomment-7273001626). No operational data or actual contractual terms are included.

| ID | Priority | Requirement | Minimum acceptance evidence |
| --- | --- | --- | --- |
| M01 | Must | Optional, independently usable Lists, library and standard Microsoft 365 route | Selected standalone install; no premium/AI/sibling dependency; disabled until selected |
| M02 | Must | Concurrent recruitment administration, personal and role-appropriate views, grid/form and service/term filtering | Two authorised users work without shared filter interference; no editable departmental copies |
| M03 | Must | Stable candidate identity and distinct applications/engagements, multiple appointments and years | Unique indexed keys, referential integrity, duplicate/replay/ambiguity holds |
| M04 | Must | Lifecycle, commencement dates, documents, tasks, reviewed owners and deadlines | Active/closed cases distinguished; checklist edition replay idempotent; no inferred completion |
| M05 | Must | Dynamic service/term establishment and allocation reporting; reviewed denominator; integer FTE thousandths | Invalid denominators and ambiguous overlaps held; approved/funded/reviewed distinct; unknown not zero |
| M06 | Must | Searchable complete multiline historical notes with source provenance | Every note reconciled as imported, held or excluded; duplicates held; no invented author/date |
| M07 | Must | Full versioned/effective offer clauses, controlled draft inputs and human review | Long Unicode/multiline text survives actual approved template; stale editions held; no automatic commitment |
| M08 | Must | Outstanding-document and onboarding work queues with reviewed scope and deadlines | Unique task/local-day key; no duplicate/stale follow-up; incomplete reads hold; human action only |
| M09 | Must | Switchable flows: Off by default; Observe without business writes; Publish limited to accepted scope | Mode, pause, stale version, and partial-write recovery tested |
| M10 | Must | Reviewed legacy migration and reversible authority cutover | Private mapping, stable IDs, typed validation, imported + held + excluded reconciliation, receiving comparison, restore |
| M11 | Must | Actual least-privilege access, restricted evidence, retention and privacy | Direct access denial, version/audit, scope and permission withdrawal; no reliance on filtered views |
| M12 | Must | Preserve existing approval, registration, employment, credentialing and allocation authorities | No inferred delegate/readiness, protected-table CRUD, automated adverse decision or offer issue |
| M13 | Must | Reliable bounded processing, complete snapshots, ETag/version checks and owned exceptions | Replay, drift, stale, partial and duplicate cases hold; no destructive retry or silent deletion |
| M14 | Must | No external email or issuance without exact human send approval | No send action in initial flow; email-capable paths Off |
| M15 | Must | Protected organisation-neutral source admission and separately authorised deployment | Exact runtime, rights, inventory, fresh privacy/secrets gate, required checks/review; native acceptance separate |
| S01 | Should | Operational workbench, personal views and Teams/SharePoint navigation | Coordinator and department workflows with accessible Lists fallback |
| S02 | Should | Restricted aggregate pipeline, elapsed-day/coverage and workforce metrics | Reconciled counts, basis, scope, time, missingness and optional Power Query receiver |
| S03 | Should | Internal follow-up/escalation schedule and versioned checklist templates | Manual fictional flow first; approved cadence/owner/deadline; stale or incomplete runs held |
| S04 | Should | Document archive, draft comparison, approval and acceptance references | Actual approved template and final readback; private audit; manual authorised issue |
| S05 | Should | Operator recovery, migration receipts and repeatable synthetic acceptance | Partial import/replay, restore, permissions, rollback and owned exceptions |
| C01 | Could | Model-driven navigation and read-only scoped Dataverse projections with separate editable local work | Authoring/licensing, one-way projection and effective access withdrawal qualified |
| C02 | Could | Isolated Dataverse staging and command-mediated cohort cutover | Active alternate key, source/target reconciliation, revision/ETag and command receipts; one writer |
| C03 | Could | Existing Approve, Process and Workforce BI adapters | Owner-accepted revision/delegate, observation/lifecycle and aggregate feed contracts; minimal payload |
| C04 | Could | Premium Word automation or custom canvas experience | Explicit benefit/licence/approval, working standard fallback |
| W01 | Won't (initial pilot) | Unrestricted bidirectional sync or last-write-wins | No competing authoritative writers |
| W02 | Won't | Automatic offer issue, email or authority decision | Existing human-controlled decisions retained |
| W03 | Won't | Real employee records, original documents, clause text, managed exports or deployment bindings in Git | Exact reviewed source-only inventory; no operational attachments |
| W04 | Won't (initial pilot) | Replace existing Workforce BI, enterprise HR/credentialing or managed command infrastructure | Independent optional extensions; existing owners retained |

## Traceability

- WR-01: M11/M15; WR-02: M01–M07/M10, S01/S04; WR-03: M08–M09/M13–M14, S03.
- WR-04: M12/S02/C03; WR-05: C01–C02; WR-06: applicable acceptance criteria and S05.
- C04 is a separate optional enhancement. W01–W04 constrain all tracks. All security, privacy, authority and source/native admission gates remain mandatory; optional extensions do not block the standard pilot.

See [design](design.md) and [delivery plan](plan.md).
