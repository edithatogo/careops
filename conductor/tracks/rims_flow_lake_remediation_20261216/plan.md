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
- [~] Task: Phase Verification & Checkpoint (see `conductor/workflow.md`) — local unit tests, real-preimage dry-run, and static validators passed; live tenant deployment & re-enablement await owner re-auth and approval

## Phase 2: Stabilise Failing Collectors & Storage Boundaries (Findings #4–#7)
- [ ] Task: Add contract/replay checks for incremental ARDC cursoring, MRFF drop-folder fallback, DoRA bounded retry, and ARC null-page rejection (#4, #6, #7)
  - [ ] Write synthetic positive/negative tests for ARDC `from` cursoring, empty/null HTTP payload handling in ARC, and MRFF WAF HTML detection
- [ ] Task: Pause and refactor `ARDC identifier collection` (#4)
  - [ ] Pause weekly full-catalogue harvest immediately under owner signoff
  - [ ] Add incremental `from` timestamp or organisation-scoped query with bounded pagination/timeout guards before any re-enablement
- [ ] Task: Harden `MRFF workbook collection`, `DoRA publication source collection`, and `ARC award source collection` (#6, #7)
  - [ ] Pause unattended scraping on WAF-gated MRFF pages and configure monitored manual drop folder or official machine feed into `MRFF archived award refresh`
  - [ ] Convert `DoRA publication source collection` to incremental/bounded-retry fetching and add null-response retry/rejection in `ARC award source collection`
- [ ] Task: Plan and execute shared storage migration and 5,000-item list threshold remediation (#5)
  - [ ] Define parameterised target profile for a shared team SharePoint site (or optional lakehouse backend) replacing personal OneDrive `DEV`
  - [ ] Move high-volume historical award datasets (`GrantConnect Historical Awards`, `GrantConnect Confirmed Award Links`) out of SharePoint lists into partitioned files or a table store
- [ ] Task: Phase Verification & Checkpoint (see `conductor/workflow.md`)

## Phase 3: Connect Lake Outputs to Silver Registers, Semantic Model & Analyses (Findings #8–#9)
- [ ] Task: Enforce consume-or-pause audit across all active Bronze collectors (#8)
  - [ ] For each active Bronze source (`DoRA source`, `NHMRC`, `MRFF`, `ARC`, `QGIP`, `DataCite`, `ROR`, `ARDC`, `Open-access paper archive`), either enable its Silver upsert/refresh bridge + dynamic latest-manifest reader or pause collection
  - [ ] Replace static pinned filenames and inline base64 snapshot tables in the live semantic model with dynamic committed-manifest readers
  - [ ] Wire `portfolio-scripts/rims_*.py` and `portfolio-scripts/research_observatory/` entrypoints to reproducible committed lake exports
- [ ] Task: Reconcile checked-in Git PBIP (`modules/careops-rims/powerbi/`) with live semantic model (#9)
  - [ ] Write local validation/schema checks covering parameterised bindings and `Clinical Analytics` enrichment columns
  - [ ] Export/sync live semantic model structure into Git with parameterised site/lake URLs (no personal paths), populate `Clinical Analytics` fields, and wire or prune orphaned `modules/careops-rims/config/*.m` queries
- [ ] Task: Phase Verification & Checkpoint (see `conductor/workflow.md`)

## Phase 4: Lean-Up, Retention & Flow Deduplication (Findings #10–#14)
- [ ] Task: Reduce `Grants | Business notifications` polling cadence (#10)
  - [ ] Change recurrence from 15-minute polling to daily or list-change triggered execution and verify delivery ledger parity
- [ ] Task: Implement bounded lake retention and pruning (#11)
  - [ ] Retain latest `N` committed snapshots plus monthly baselines in `01 Source archive` and `03 Reporting`, prune superseded/failed run folders, and remove unused empty `02 Registry`
- [ ] Task: Retire dead test/qualification assets and consolidate duplicate flows (#12, #13, #14)
  - [ ] Under owner authorisation, delete stopped test/qualification flows and leftover `TEST_ONLY_*` / `RIMS_SYNTHETIC_*` lists (#12)
  - [ ] Retain `Crossref | Incremental DOI enrichment`, retire superseded Crossref flows, and enforce a single writer pattern for `Publication Registry` (#13)
  - [ ] Merge the three identical calendar signal wrapper flows (`Classification`, `Deadline`, `Preference`) into one shared trigger or scheduled check in `Calendar | Live subscriptions` (#14)
  - [ ] Regenerate one canonical production flow register matching live surviving flows
- [ ] Task: Phase Verification & Checkpoint (see `conductor/workflow.md`)
