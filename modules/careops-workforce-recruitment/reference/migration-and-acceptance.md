# Migration and acceptance plan

## Phase 0 — source stabilisation

Keep source-specific diagnostics, staff names, workbook coordinates, mappings and record counts in the deploying organisation's restricted migration records. This document describes a reusable procedure; it does not carry the original workbook's evidence.

- For a workbook source, configure named Excel Sheet Views and test two coauthors independently. Do not use the default view to apply shared filters.
- Identify clause selection inputs and the full text produced by each lookup. Test complete paragraphs in the approved Word template and data provider; distinguish lookup failure, truncated field storage and merge rendering. Preserve the full approved text and compare outputs before use.
- Identify the authoritative recruitment table and treat departmental sheets as derived views unless the source owner establishes a different contract. Replace positional departmental formulas with reviewed service-based filters where appropriate. Reconcile FTE formulas and term dates against the approved clinical year. Do not treat cached errors, blank cells or zero values as approved outcomes.
- Extract legacy notes with source references, author and date only when known. Preserve the restricted original and reconcile all imported, excluded and held notes. Review text before importing; historical notes may lack reliable dates or authorship.
- Compare defined table ranges with all populated source records; exclude formatting-only rows after review. Review declined and withdrawn applications separately. Map reference codes and clause versions explicitly. Record provenance, counts, errors, exclusions and an accountable owner privately.

## Phase 1 — migration into Lists
1. Baseline the approved live source version, checksum, date and row counts. Retain a secure archive in the deploying organisation's approved environment. Keep real records and source evidence outside this repository.
2. The source owner and recruitment process owner review the complete source-to-destination mapping against actual workflows. Resolve ambiguous status/date fields, legacy free text, clause selections, year, service and cost centre codes. Review all source worksheets or tables before cutover. Confirm that each selected field is necessary and appropriately restricted; retain the deployment-specific mapping privately.
3. Generate approved source-to-candidate and source-to-application key ledger in restricted staging. Do not use name, row number or email alone as a primary identity. Separate returning doctors and multiple appointments. Keep hold list and no silent merges.
4. Import reference data and approved establishment; candidates and applications; allocations and tasks; reviewed history; approved clauses and offer records. Use approved import methods with keyed staging, referential validation, duplicate detection, retry protection and batch receipts. The [offline staging tool](offline-staging.md) supports reviewed normalized CSV exports and keyed readback reconciliation for seven selected Lists. No script here automatically imports records. Do not copy every column by default.
5. Reconcile input, imported, excluded and held counts with no unexplained remainder; include every term allocation, FTE and approved denominator by service and clinical year. Reconcile note counts against the exact approved source version. Check long clause snapshots by text and digest, and retain offers, dates and source evidence in approved storage. Test with synthetic data, then a restricted pilot.
6. During cutover freeze source writes, capture final changes, run reconciliation, obtain business and privacy acceptance, then enable Lists authoring. Retain read-only Excel source per policy. Rollback: stop flows and new writes; capture and reconcile post-cutover changes before returning to prior authoritative store. Never maintain dual unrestricted writers.

## Phase 2 — Dataverse migration option
The managed export already contains `jmow_case` (Application), `jmow_worker`, `jmow_workitem`, `jmow_caseevent`, `jmow_assignment`, `jmow_slot`, `jmow_registration`, policy and receipt tables. It uses `jmow_key` alternate keys on many tables (64-character receipt keys); slots do not have that same alternate key in the export. Assignment FTE is an integer in thousandths. Existing API draft entities (`jmow_intake`, `jmow_batch`, `jmow_request`) and custom APIs are present; compiled plug-in source is not present. Model-driven command JS invokes a DraftId GUID and expects Outcome, RecordId, Reference and ReceiptId. This is not a generic CRUD interface.

| Lists entity | Dataverse destination / rule |
|---|---|
| Candidates | Resolve identities to Worker/Worker link; candidate is not necessarily an accepted worker. Keep local identity ledger; no direct state writes. |
| Applications | Source/intake and Application case; use documented intake or campaign import command once draft payload contract is available; map state via authorised case actions. Additional appointment/contract data may need extension. |
| Term allocations | Assignment and approved rotation slot references; ensure worker/slot and authority exist; use command contract, not direct upsert. Preserve FTE thousandths. |
| Establishment | Proposed new extension; do not equate funded establishment with slot capacity. |
| Tasks | Workforce queue / registration preparation where semantics match; approval and registration assertions remain distinct. |
| Activity | Case history / evidence with approved event semantics and retention; verify current destination field limits and hold or link full content rather than truncate. |
| Offer clauses and drafts | New governed extension; existing case offer field is not a full contract schema. Authorised case action only after review. |
| Reference | Approved scoped policy where semantically applicable; new reference data where necessary. |
| Followup queue | Map to approved work item/receipt concepts after contract review; no duplicate reminders or replayed decisions. |
| Documents | Retain approved library; future evidence references, not duplicate copies by default. |

Before migrating obtain unmanaged source/authoring project, plug-in command contract and tests. Build extensions in an approved dev environment, managed upgrade exported through supported ALM; do not hand-edit this managed ZIP or alter existing roles/commands. Document key-to-GUID and receipt mappings, preserve source keys and provenance. Never assume reference text fields accept local key instead of GUID or other domain ID. Extend if needed for employment/offer/establishment fields. Confirm licensing, DLP, environment, team ownership, column security and audit. Test full command paths and receipt/replay semantics. Reconcile one cohort read-only, validate independent counts and audit; freeze Lists authoring at cutover and migrate final deltas. Keep Lists as read-only archive or bounded projection only. No bi-directional dual writing.

## Acceptance tests (tenant, not yet executed)
- Two authorised staff with independent views; no interference; unauthorised staff and external user denied even via direct list URLs/export. Verify edit permissions, sensitive evidence segregation, version history, retention and direct-list edits.
- Candidate with two applications, duplicate/replayed import, wrong/missing key, same candidate across clinical years, changed cost centre; all holds visible and no silent merge.
- Multiple term allocations with different hours, partial/overlapping terms, zero/invalid denominators and reviewed establishment by term. Independent FTE comparison; no false zero or doubled FTE.
- Synthetic clauses of several thousand characters plus newlines and Unicode; optional absence, wrong edition and changed text after approval. Compare complete approved text with the generated Word/PDF; no truncation or unapproved issue.
- Open/Waiting vs Complete/Held/Not applicable tasks; null due dates, approved local timezone boundaries, duplicate recurrence, pagination limits, interrupted run, stale completion and replay. No external emails.
- Legacy note longer than 255 characters, missing original date/author, source cell not linked to valid appointment; preserve content or hold; counts reconcile.
- Approvals and versioned final documents; source changed post-approval requires fresh review. No automatic offer release.
- Dataverse migration: authorised source/receipt, command replay, rejected authority, partial failure, incompatible key, exact FTE, and independent receiving reconciliation. No cutover until all applicable gates accepted.

## Offline rehearsal (synthetic only)

The version 2 staging and outputs tests exercise multiline history and clauses, conflicting or missing evidence, partial receiving imports, exact-key reconciliation, JSON packet round-trip, restoration of missing/truncated fictional rows, repeated preparation and tampered provenance. See [offline outputs](offline-outputs.md). This proves only local reference behaviour; native source-freeze, record restore, permission withdrawal, actual document rendering and authority transitions remain unverified.
