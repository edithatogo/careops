# Specification: RIMS flow reliability, lake consumption and platform lean-up

## Overview
Remediate the 14 findings from the end-to-end RIMS flow, lake, semantic model, and analytics audit so that scheduled reporting and monitoring run reliably, Bronze lake captures flow through Silver registers into the semantic model and offline analyses, and redundant test/duplicate assets are retired.

## Functional Requirements

### Priority 1 — Restore reporting, monitoring & model refresh (Findings #1–#3)
1. **Register export paging and atomic manifest (#1):** Page the monthly `Register export` semantic-model query (`Canonical_Query_Rows`) using bounded pages (for example by year or key range, reusing the `full-register-page.dax` pattern) and write the completion manifest only after every query page succeeds so partial outputs are never published as complete.
2. **Dynamic delivery monitor window (#2):** Replace the hardcoded monthly deadline in `Delivery monitor` with dynamic current-month first-of-month window calculation in AEST (UTC+10), record structured late/missing status without failing the flow run on expected observational states, and re-enable the suspended flow.
3. **Remove live semantic model key freeze (#3):** Remove the static hardcoded canonical-key freeze list from the live semantic model `Publication` table; load from the live `Publication Registry` / committed manifests and surface membership drift in an audit table rather than failing dataset refresh.

### Priority 2 — Stabilise failing collectors & storage boundaries (Findings #4–#7)
4. **ARDC incremental scoping (#4):** Pause `ARDC identifier collection` immediately; before re-enabling, add an incremental `from` cursor from the last good run (or organisation-scoped filter) with bounded pagination and timeout guards, and pair it with a Silver consumer.
5. **Shared storage and SharePoint threshold remediation (#5):** Decouple RIMS archives and SharePoint lists from single-user personal OneDrive `DEV` storage to a shared team SharePoint site (or optional Fabric Lakehouse when authorised), and move high-volume historical award tables out of SharePoint lists to avoid the 5,000-item list-view threshold.
6. **MRFF WAF/browser-check resolution (#6):** Pause unattended HTTP scraping on browser-gated `MRFF` pages and adopt either an official machine endpoint or a monitored manual workbook drop folder feeding `MRFF archived award refresh`.
7. **DoRA and ARC collector hardening (#7):** Replace repeated full double-pass HTML scrapes in `DoRA publication source collection` with incremental/changed-item or bounded-retry retrieval, and update `ARC award source collection` to retry or reject null HTTP page payloads before writing incomplete page files.

### Priority 3 — Connect lake outputs to Silver registers, semantic model & analyses (Findings #8–#9)
8. **Enforce consume-or-pause rule across active collectors and analyses (#8):** For every active bronze collector (`DoRA source`, `NHMRC`, `MRFF`, `ARC`, `QGIP`, `DataCite`, `ROR`, `ARDC`, `Open-access paper archive`), either activate its silver upsert/refresh bridge and bind dynamic latest-manifest readers in Power BI, or pause the bronze collector until a consumer exists. Replace static pinned filenames and inline base64 snapshot tables in the live semantic model with dynamic committed-manifest reads, and wire offline Python analyses (`portfolio-scripts/rims_*.py` and `portfolio-scripts/research_observatory/`) to reproducible committed lake exports.
9. **Reconcile checked-in PBIP with live semantic model (#9):** Align the checked-in `modules/careops-rims/powerbi/` PBIP model with the live semantic model using parameterised SharePoint/lake bindings (no personal URLs in Git), populate `Clinical Analytics` enrichment columns so visuals do not render blank, and wire or prune orphaned `modules/careops-rims/config/*.m` queries.

### Priority 4 — Lean-up, retention & flow deduplication (Findings #10–#14)
10. **Business notifications cadence (#10):** Reduce `Grants | Business notifications` polling from 15-minute recurrence to daily or list-change triggered execution.
11. **Lake retention and pruning (#11):** Enforce bounded retention on `01 Source archive` and `03 Reporting` (keep latest `N` committed snapshots plus monthly baselines, prune superseded/failed run folders, and remove the unused empty `02 Registry` folder).
12. **Retire test/qualification harnesses (#12):** Under owner-authorised cleanup, delete stopped one-off test/qualification flows and leftover `TEST_ONLY_*` / `RIMS_SYNTHETIC_*` SharePoint lists, and reconcile one canonical production flow register.
13. **Flow deduplication (#13):** Retain `Crossref | Incremental DOI enrichment` and retire superseded Crossref flows; enforce a single writer pattern for `Publication Registry` (eliminating overlap between direct collector upserts and `Register ingestion and enrichment`).
14. **Calendar signal consolidation (#14):** Merge the three identical single-action Calendar signal wrapper flows (`Classification`, `Deadline`, `Preference`) into one shared trigger or scheduled check in `Calendar | Live subscriptions`.

## Non-Functional Requirements
- Core RIMS workflows remain standard-connector-only (no premium connector required in core).
- Personal URLs, tenant/list IDs, emails, operational row/file counts, and private receipts stay outside public Git.
- Last-good manifests and rollback snapshots are preserved before any live flow, list, or model mutation.
- Every live tenant mutation, schedule change, flow/list deletion, or model publish requires explicit owner authorisation and separate native verification.

## Acceptance criteria
- Monthly `Register export` completes all paged DAX queries before writing a completion manifest; `Delivery monitor` runs daily without self-suspending.
- Live semantic model refreshes cleanly with new publications and reads dynamic committed manifests instead of hardcoded keys or pinned single-run folders.
- Every active Bronze collector feeds an active Silver/model/analysis consumer or is explicitly paused; Git PBIP passes local validation and matches live schema structure.
- Duplicate/test flows and `TEST_ONLY_*` lists are retired with owner approval, lake retention is bounded, and one canonical production flow register reflects live state.

## Non-Duplication & Out of Scope
- Builds on `rims_boundary_reconciliation_20261211`, `rims_native_flow_quality_20261110`, `rims_full_data_utilisation_20261110`, and `rims_medallion_verticals_20261110` rather than duplicating their schemas or contracts.
- Out of scope in this track initialisation: live tenant mutations, credential changes, and `.careops-security/` policy edits.
