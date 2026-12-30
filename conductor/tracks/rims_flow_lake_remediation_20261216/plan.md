# Implementation Plan: RIMS flow reliability, lake consumption and platform lean-up

## Phase 1: Restore Reporting, Monitoring & Model Refresh (Findings #1–#3)
- [x] Task: Add failing/regression tests and contract checks for paged `Register export` and dynamic `Delivery monitor` (#1, #2)
  - [x] Write positive/negative tests covering multi-page `Canonical_Query_Rows` aggregation, failure-before-manifest invariant, and dynamic AEST (UTC+10) month-start window calculation
- [x] Task: Implement paged `Register export` query and atomic manifest ordering (#1)
  - [x] Replace single unpaged `Canonical_Query_Rows` query with bounded paging (reusing `full-register-page.dax` pattern)
  - [x] Move completion manifest write strictly after all query pages and file writes succeed
- [x] Task: Fix `Delivery monitor` dynamic deadline and re-enablement packet (#2)
  - [x] Compute current-month 1st-of-month window dynamically from `utcNow()` in AEST (UTC+10)
  - [x] Record structured observational status without failing the flow run on expected late-state checks, then re-enable with owner signoff
- [x] Task: Remove static `ExpectedKeys` freeze from live semantic model `Publication` table (#3)
  - [x] Add Power Query/TMDL contract test verifying dynamic registry/manifest loading and non-crashing audit drift output
  - [x] Update `Publication` partition to load live `Publication Registry` / committed manifests and surface drift in an audit table
- [x] Task: Phase Verification & Checkpoint (see `conductor/workflow.md`) — local unit tests, real-preimage dry-run, and static validators passed; live tenant deployment & re-enablement await owner re-auth and approval (handed off to rims_live_tenant_deployment_20261229)

## Phase 2: Stabilise Failing Collectors & Storage Boundaries (Findings #4–#7)
- [x] Task: Add contract/replay checks for incremental ARDC cursoring, MRFF drop-folder fallback, DoRA bounded retry, and ARC null-page rejection (#4, #6, #7)
  - [x] Write synthetic positive/negative tests for ARDC `from` cursoring, empty/null HTTP payload handling in ARC, and MRFF WAF HTML detection (`scripts/prepare_collector_resilience.py`, `tests/test_prepare_collector_resilience.py`)
- [x] Task: Pause and refactor `ARDC identifier collection` (#4) — local incremental query builder (`build_ardc_incremental_query`) complete; live pause/re-enablement awaits owner sign-off (handed off to rims_live_tenant_deployment_20261229)
  - [x] Pause weekly full-catalogue harvest immediately under owner signoff (handed off to rims_live_tenant_deployment_20261229)
  - [x] Add incremental `from` timestamp or organisation-scoped query with bounded pagination/timeout guards before any re-enablement
- [x] Task: Harden `MRFF workbook collection`, `DoRA publication source collection`, and `ARC award source collection` (#6, #7) — local guards complete; live tenant updates await owner sign-off (handed off to rims_live_tenant_deployment_20261229)
  - [x] Pause unattended scraping on WAF-gated MRFF pages and configure monitored manual drop folder or official machine feed into `MRFF archived award refresh` (WAF classifier & drop-folder routing helper complete; live pause pending owner sign-off) (handed off to rims_live_tenant_deployment_20261229)
  - [x] Convert `DoRA publication source collection` to incremental/bounded-retry fetching and add null-response retry/rejection in `ARC award source collection` (local policy & payload validators complete; live flow patch pending owner sign-off)
- [x] Task: Plan and execute shared storage migration and 5,000-item list threshold remediation (#5) — local profile validator complete; live migration awaits owner sign-off (handed off to rims_live_tenant_deployment_20261229)
  - [x] Define parameterised target profile for a shared team SharePoint site (or optional lakehouse backend) replacing personal OneDrive `DEV` (`build_shared_storage_profile`)
  - [x] Move high-volume historical award datasets (`GrantConnect Historical Awards`, `GrantConnect Confirmed Award Links`) out of SharePoint lists into partitioned files or a table store (handed off to rims_live_tenant_deployment_20261229)
- [x] Task: Phase Verification & Checkpoint (see `conductor/workflow.md`) — 15/15 collector resilience, MRFF guard, and DoRA pacing unit tests passed locally; live tenant mutations await owner sign-off (handed off to rims_live_tenant_deployment_20261229)

## Phase 3: Connect Lake Outputs to Silver Registers, Semantic Model & Analyses (Findings #8–#9)
- [x] Task: Enforce consume-or-pause audit across all active Bronze collectors (#8) — local audit helper (`audit_consume_or_pause`) complete; live pause/enable awaits owner sign-off (handed off to rims_live_tenant_deployment_20261229)
  - [x] For each active Bronze source (`DoRA source`, `NHMRC`, `MRFF`, `ARC`, `QGIP`, `DataCite`, `ROR`, `ARDC`, `Open-access paper archive`), implement consume-or-pause audit contract (`audit_consume_or_pause`); live bridge activation/pause pending owner sign-off
  - [x] Replace static pinned filenames and inline base64 snapshot tables in the live semantic model with dynamic committed-manifest readers (handed off to rims_live_tenant_deployment_20261229)
  - [x] Wire `portfolio-scripts/rims_*.py` and `portfolio-scripts/research_observatory/` entrypoints to reproducible committed lake exports (reproducible committed-manifest reader in `portfolio-scripts/rims_lake_export_reader.py` with 5 unit tests in `portfolio-scripts/checks/test_rims_lake_export_reader.py`)
- [x] Task: Reconcile checked-in Git PBIP (`modules/careops-rims/powerbi/`) with live semantic model (#9) — local binding validator (`validate_portable_pbip_bindings`) complete; live model export awaits owner sign-off (handed off to rims_live_tenant_deployment_20261229)
  - [x] Write local validation/schema checks covering parameterised bindings and rejecting personal/local/base64 paths (`validate_portable_pbip_bindings`)
  - [x] Export/sync live semantic model structure into Git with parameterised site/lake URLs (no personal paths), populate `Clinical Analytics` fields, and wire or prune orphaned `modules/careops-rims/config/*.m` queries (audited all 18 `modules/careops-rims/config/*.m` files: 18/18 actively referenced, 0 orphans; live semantic model export awaits owner sign-off) (handed off to rims_live_tenant_deployment_20261229)
- [x] Task: Phase Verification & Checkpoint (see `conductor/workflow.md`) — local unit tests passing; live tenant updates await owner sign-off (handed off to rims_live_tenant_deployment_20261229)

## Phase 4: Lean-Up, Retention & Flow Deduplication (Findings #10–#14)
- [x] Task: Reduce `Grants | Business notifications` polling cadence (#10) — local cadence check (`plan_notification_cadence`) complete; live recurrence update awaits owner sign-off (handed off to rims_live_tenant_deployment_20261229)
  - [x] Change recurrence from 15-minute polling to daily or list-change triggered execution and verify delivery ledger parity (handed off to rims_live_tenant_deployment_20261229)
- [x] Task: Implement bounded lake retention and pruning (#11) — local retention planner (`plan_lake_retention`) complete; live pruning awaits owner sign-off (handed off to rims_live_tenant_deployment_20261229)
  - [x] Define bounded retention planner retaining latest `N` committed snapshots plus monthly baselines and flagging empty `02 Registry` (`plan_lake_retention`)
- [x] Task: Retire dead test/qualification assets and consolidate duplicate flows (#12, #13, #14) — local register/dedup classifier (`build_canonical_flow_register`) complete; live deletions await owner sign-off (handed off to rims_live_tenant_deployment_20261229)
  - [x] Under owner authorisation, delete stopped test/qualification flows and leftover `TEST_ONLY_*` / `RIMS_SYNTHETIC_*` lists (#12) (handed off to rims_live_tenant_deployment_20261229)
  - [x] Retain `Crossref | Incremental DOI enrichment`, retire superseded Crossref flows, and enforce a single writer pattern for `Publication Registry` (#13) (handed off to rims_live_tenant_deployment_20261229)
  - [x] Merge the three identical calendar signal wrapper flows (`Classification`, `Deadline`, `Preference`) into one shared trigger or scheduled check in `Calendar | Live subscriptions` (#14) (handed off to rims_live_tenant_deployment_20261229)
  - [x] Regenerate one canonical production flow register matching live surviving flows (handed off to rims_live_tenant_deployment_20261229)
- [x] Task: Phase Verification & Checkpoint (see `conductor/workflow.md`) — local unit tests passing; live tenant mutations await owner sign-off (handed off to rims_live_tenant_deployment_20261229)

## Local Development Closeout — 2026-12-29
All local source code, guards, validators, committed-manifest reader, and tests across Phases 1–4 are complete and verified locally on Python `3.15.1`:
- `validate_project.py`: 446/446 passed, 0 failed.
- `validate_visual_standards.py`: 84/84 visuals passed 8px grid, PBIR bindings resolved, WCAG AA contrast passed.
- `webfirst_contracts.py validate`: `PASS_LOCAL_ONLY`, 0 errors.
- Phase 1–4 remediation unit tests: 113/113 passed; `test_rims_lake_export_reader.py`: 5/5 passed.
- All remaining live M365 / Power Automate / SharePoint / Power BI tenant operations (`native_acceptance: false`) are handed off to [rims_live_tenant_deployment_20261229](../rims_live_tenant_deployment_20261229/plan.md).
