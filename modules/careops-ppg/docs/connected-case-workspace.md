# Connected case workspace — acceptance and recovery

Current as of 25 October: [browser acceptance and repository reconciliation](../conductor/archive/ppg_sharepoint_case_workspace_20261024/review-acceptance-20261025.md).
Published page version 4.0 renders with decoded native list roots and an additive
compact selector. Two case contexts, empty/cleared histories, form layout and
keyboard/semantic smoke checks pass in the current administrator account. All
72 selected fields/eight views pass; 254 case/history records remain unchanged.
Non-admin access is outside this track's acceptance scope by user direction; no
non-admin access result is asserted. The native restore/reapply recovery check
remains open for full-track acceptance. The dated CLI-only evidence below retains
its original scope.

## Dated 24 October CLI qualification

The new **PPG connected case workspace** companion page is published in the existing
site as `SitePages/PPG-Connected-Case-Workspace-20261024.aspx`. The existing case form
links to it; Start Here and other existing pages were not edited. Use the existing
case List or the companion page, select one case, confirm its CaseUID, then inspect
readiness, assurance and consultation histories. Existing draft/evidence links stay
on the case. No library-wide case association was inferred from cover metadata.

## Delivered

- One native case List selector and three directly connected native history List
  web parts. Connections use the exact CaseUID, without chained filtering.
- Three separate **Connected case history** views, 50 rows per page with paging
  enabled and deterministic Created/ID ordering. Existing views/defaults are kept.
- Indexed CaseUID on the three history Lists; case-key index was already present.
- A simplified native form: case/next action first; source/draft second; proposed
  work/review recording third. Every prior body field and footer history link is
  preserved. No field is hidden, made mandatory, or treated as an access control.
- An explicit contract covering 72 selected fields and seven views. Checks include
  types, requiredness, indexes, uniqueness, choices, defaults, validation formulas/
  messages, list versioning, view fields/query/row limit/paging/default status.
  Source contracts supply requirements; remaining properties are explicitly pinned
  to the qualified preimage for preservation, not inferred enterprise standards.

## Native evidence and limits

Existing saved-client identity and exact-target permissions were checked. All four
case/history Lists returned empty Rules/Quick Steps, subscription and event-receiver
inventories before application. The evidence library has six receivers and no
universal CaseUID; it was not changed. No permissions, connections, flows, source
catalogue data, clinical decisions or email delivery were changed.

Published page version 1.0, all four web-part bindings and the exact form formatter
were read back. Four selected contracts pass with zero drift. All 254 original
case/history records (28/22/119/85), their full returned payloads, existing views,
list settings and unrelated fields are preserved. Twelve native
RenderListDataAsStream queries cover two existing case contexts, an unknown key
and an empty key across all three histories; five exercised native pagination.
Every returned ID matches the complete original export for its exact context.
A subsequent reconciliation plans and performs zero mutations.

These are actual server configuration/query results. They do not prove browser
selection propagation, visual layout, keyboard/screen-reader use, another user's
access, or clinical/operational acceptance. Those checks remain open under the
CLI-only constraint. Native list panels can show all records before selection or
when selection is cleared; the page explicitly warns users to confirm row CaseUIDs.
This is navigation, not a security filter. An empty history never establishes
approval, readiness or a completed no-finding assessment.

## Reproduce the selected audit

Use the explicitly selected repo-local Python 3.15.1. No new dependency is needed;
the base environment has no pytest, so focused tests use unittest and Node's runner.

```sh
.venv/bin/python --version
.venv/bin/python -m unittest tests.test_case_workspace_audit -v
node --test tests/test_case_workspace_build.mjs
.venv/bin/python scripts/ppg_case_workspace_audit.py \
  --snapshot .local/case-workspace-20261024/readiness-after.json \
  --contract config/case-workspace-assurance.json --profile readiness \
  --output .local/case-workspace-20261024/readiness-audit-new-revision.json
```

Use `cases`, `readiness`, `assurance` or `consultation` with its complete native
snapshot. Outputs are exclusive-create. Drift is reported, never automatically
repaired. SharePoint's optional brackets around simple field names are compared
only outside quoted strings; XML view queries are compared structurally. Raw native
snapshots remain intact. An incomplete export is not passing evidence.

## Maintenance and recovery

Private preimages, exact identities/bindings, action intents, native exports,
query pages and receipts are under `.local/case-workspace-20261024/`. Do not publish
that directory. The implementation uses the existing qualified M365 CLI SDK
connection in-process; no token/cache transfer, new login or new consent. Mutations
are single-attempt with redirects disabled. Page-item updates use actual ETags.
The content-type/field APIs did not supply an item ETag in this route; immediate
preimage checks and one-writer scope were used, not a claimed atomic form lock.

`tools/case-workspace/build.mjs` builds properties from exact native snapshots.
`tools/case-workspace/reconcile.mjs` plans an exact form update/restoration or
refuses an unexpected current value. Before any restoration, read the current
formatter and use `formChange(current, preimage, applied, {restore:true})`; restore
only if the applied formatter is still exact, and verify native readback. The
restoration planner is tested; a native restore/reapply was not performed.

Return to the preserved original Lists/views for navigation recovery. Do not remove
or overwrite a changed companion page/view, drop an index, or restore an older
formatter over a later human edit. Read current pins before any recovery action.
No rollback was needed for document bytes or records because none were mutated.

Two initial strict comparisons stopped safely: field XML differed only in the
space before an empty-element close, and SharePoint wrapped/encoded saved canvas
HTML. Fresh reconciliation verified exact schema meaning and parsed web-part
properties/paths rather than replaying creation. Publishing the checked-out draft
returned HTTP 500; readback confirmed version 0.1/checked-out. The owned page was
then checked in using the supported file operation and verified published at 1.0.
Existing objects were not deleted or recreated to clear those failures.
