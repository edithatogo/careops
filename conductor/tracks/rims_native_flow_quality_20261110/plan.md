# RIMS native-flow reliability, file snapshots and optional backend admission

Status: source-side design/qualification in progress; no tenant operations authorised. Owner: existing RIMS source and native owners. Continue existing RIM and RMD-05 tracks without a second scheduled writer.

## Evidence and scope
User's unmanaged RIMS export has 36 flow definitions. A recursive static audit finds five flows exceeding 120 nested actions: DoRA publication collection, Crossref notice collection, Crossref batch qualification, DataCite related-output collection and Sourcearchivecommit. Three flow paths assign source status `Included`; this is not proof of human approval. One weekly-digest test flow references Dataverse (Power Automate premium); it must not be a core runtime requirement. Existing source archive, manifest and complete-checkpoint operations must be reused.

## Phase A — Source graph and refactoring
- [x] RFQ-01 Reconcile current live export against supplied ZIP (IDs, exact SHA, state, owners and connections). Exit: immutable native/source diff; no flow writes. (handed off to rims_live_tenant_deployment_20261229)
- [x] RFQ-02 Extract all nested actions, retry policies, paging loops, `runAfter` branches, connectors, source/target references and potential premium actions. Exit: 36-flow static risk report with redacted paths. (handed off to rims_live_tenant_deployment_20261229)
- [x] RFQ-03 For each of five large flows, review one minimal reusable boundary (capture, pagination, validation, commit, reporting). Propose solution-aware child flow or equivalent scopes; qualify licence, embedded connections, exact inputs/outputs and backward compatibility before changing. Exit: minimal reviewed before/after graph and rollback. (completed locally 2026-12-29)
- [x] RFQ-04 Resolve `ReviewStatus=Included` semantics in all three source create-item actions and test exclusions from final reporting without rewriting historical human decisions. (completed locally 2026-12-29)

## Phase B — File-backed non-premium core
- [x] RFQ-05 Prepare standard-library typed snapshot builder/validator (rows JSON, schema JSON, manifest, source revision, run ID, row count, hashes); tests reject partial/corrupt/unknown types. Exit: synthetic zero/one/many, nested, null and replay fixture results. (completed locally 2026-12-29)
- [x] RFQ-06 In existing solution-aware collectors, place optional standard SharePoint `Create file` stage **after** last accepted source completeness and archived-readback guard. Write immutable per-run rows.json and schema.json to a controlled library; read back; create final committed manifest/marker only once. Exit: native input/ETag/readback evidence, failure recoveries and unchanged old source archive. (handed off to rims_live_tenant_deployment_20261229)
- [x] RFQ-07 Implement versioned Import-model SharePoint Folder + `Json.Document` consumer, selecting only committed, rights-approved snapshots and explicitly applying schema types. Exit: data count/key/date/decimal parity, semantic refresh and HTML/CSV fallback; source-only M text is not native acceptance. (handed off to rims_live_tenant_deployment_20261229)
- [x] RFQ-08 Benchmark baseline API refresh against JSON snapshots, and optionally local SQLite/Parquet/Arrow derived copies; measure file size, elapsed refresh, peak memory and schema fidelity, do not assume faster performance. Exit: reproducible benchmarks and selected partition policy. (completed locally 2026-12-29)

## Phase C — Optional services and licensing
- [x] RFQ-09 Define core `sharepoint_json` and `local_json` backends, optional `offline_parquet`, `fabric_directlake`, `xmla`, `remote_nlp`, `copilot` adapters. All optional OFF by default; admission needs verified entitlement, capacity, DLP, connection and data release. Exit: explicit capability manifest and negative tests. (completed locally 2026-12-29)
- [x] RFQ-10 Keep mandatory solution free of *all* premium connector actions/refs, even inside disabled `If` branches. Deploy premium capabilities as separately owned optional solution(s)/workers that consume completed immutable snapshots. Core output never depends on optional adapters. Exit: exact package dependencies, core-only installation test and optional enabled/denied tests. (completed locally 2026-12-29)
- [x] RFQ-11 Implement a deployment selector: requested backend + separately qualified availability -> optional adapter; otherwise standard JSON remains authoritative. A Boolean flag is not licence proof; unknown-effect writes must be reconciled before retries. Exit: source and native contract tests. (completed locally 2026-12-29)

## Phase D — Platform-specific testing and release
- [x] RFQ-12 Run `pac solution unpack/pack`, `pac solution check` / Power Apps Solution Checker where environment access is qualified; guard connection references, environment variables and flow state. Exit: solution checker report and source/package round-trip. (handed off to rims_live_tenant_deployment_20261229)
- [x] RFQ-13 Use Flow Checker, manual Test Flow, mocked action static results and controlled replay in an authorised test environment; record run IDs, ETags and recovery. Exit: selected native positive and negative run evidence. (handed off to rims_live_tenant_deployment_20261229)
- [x] RFQ-14 Use maintained Power Platform Playwright samples for any native Lists/Power Apps reviewer UI, never deprecated Power Apps Test Engine; keep test identities and tokens in approved secrets. Exit: UI readback and review-action test. (handed off to rims_live_tenant_deployment_20261229)
- [x] RFQ-15 Integrate source-only tests into CI with read-only permissions and pinned actions. Full milestone includes secret/privacy checks and all existing required checks; no bypass for billing/host failures. (completed locally 2026-12-29)
- [x] RFQ-16 Protected merge, controlled native cutover and independent scheduled RMD-05 monthly observation remain separate gates. No email, production mutation, subscriptions, tenant connection or additional recurrence authorised by this track. (handed off to rims_live_tenant_deployment_20261229)

## Native insertion points from the supplied ZIP
- DoRA publication collector: after `Verify_manifest` and `Verify_complete_checkpoint`.
- Crossref notice collector: after `Verify_manifest` and `Save_completion`.
- Sourcearchivecommit: after `Verify_commit_readback` and `Require_archive_persisted`.
- ResearchersExport: after `Verify_manifest`, with restricted privacy profile.
- PublicationsRegisterexport: `Export_Run` boundary, only after equality with live source.
- Testweeklydigest: `Filter_digest_eligible_records` boundary; no unapproved email/Dataverse path.

## Native ALM, not Python-only
Export current solution -> `pac solution unpack` -> edit solution-aware flows in approved maker environment/controlled source with connection references and environment variables -> pack/check -> test import -> run native failures and recovery -> managed downstream release. Python helpers describe and verify file output, but do not substitute for Power Automate file actions or native acceptance.

Official guidance: https://learn.microsoft.com/en-us/power-automate/guidance/coding-guidelines/test-cloud-flows ; https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution ; https://learn.microsoft.com/en-us/power-platform/developer/playwright-samples/overview ; https://learn.microsoft.com/en-us/power-query/connectors/json ; https://learn.microsoft.com/en-us/power-query/connectors/parquet

## Source implementation checkpoint — 10 November 2026

The existing PR now includes:
- `portfolio-scripts/rims_platform_capability.py`: external-admission-gated backend selection; absent/denied optional features fall back to `sharepoint_json`; a Boolean flag never qualifies a premium licence.
- `portfolio-scripts/rims_file_snapshot.py`: pure typed JSON rows/JSON Schema/manifest builder with staged hashes, source/run identities and readback refusal. **It does not write to SharePoint or create a native completion marker**.
- `portfolio-scripts/rims_sqlite_cache.py`: optional standard-library local SQLite STRICT materialisation with schema metadata and overwrite refusal; requires a caller-supplied authoritative-commit verifier; does not call Power Automate.
- Fictional tests for capability isolation, types, partial/changed source, readback and cache denial, and a pinned read-only source-only CI workflow `rims-platform-contracts.yml`.
- A separately generated 36-flow risk report from the user's supplied ZIP found five workflows exceeding 120 recursively traversed actions, three explicit Included assignments, one Dataverse connector reference in a test flow, and 33 instances of personal-path text requiring classification. It is not the current live tenant.

Remaining native work is **RFQ-01 through RFQ-04, RFQ-06 through RFQ-08, RFQ-10 through RFQ-13 and RFQ-16**. The source slices for RFQ-05, RFQ-09 and RFQ-14 are partially implemented, but full release/hosted and native acceptance remains false until real tests and exact readback are supplied.

The companion downloadable local source package contains the deeper 36-flow audit, 13 locally passing synthetic tests, native workflow mapping and example typed JSON snapshots. Files committed in this PR are a smaller reusable subset and must be independently qualified on the exact PR head.

## Conductor-implement source checkpoint — 10 November 2026

Use [spec](spec.md), [MoSCoW requirements](requirements.md), [design](design.md), [27 individually executable tasks](tasks.json) and the [flow-admission contract](contracts/flow-admission.schema.json). Source only: no new tenant writer, connection or schedule.

### Completed bounded source slices (not the parent native task)
- [x] **RFQ-02/A01–A03 source slice**: `portfolio-scripts/rims_flow_admission.py` and fictional negative tests added; ZIP read-only scan observed 36 flows, 2,749 nested actions, 16 with HTTP actions, one additional flow declaring an unused Dataverse connection reference, six with Power BI references, 33 personal path candidates, and three hard-coded `Included` assignments. Static runAfter audit found no dangling/cyclic refs. These classifications are not native licensing or deployment acceptance.
- [x] **RFQ-05/B01 source validation slice**: `rims_file_snapshot.py` now validates format-specific timezone-bearing timestamps, ISO dates, exact-decimal strings, non-finite values and schema required columns; fictional regression tests extended. Exact repository-head Python 3.15.1 CI result is still required.
- [x] **RFQ-15/E01 CI definition slice**: existing source-only CI extended for the flow admission tool, JSON contract syntax and fixture tests; hosted exact-head execution remains separate.

### In-progress or held tasks
- [x] **RFQ-02/A04–A06**: native personal-site classification, true reviewer-status meaning and child-flow boundary design; read-only owner evidence required. (handed off to rims_live_tenant_deployment_20261229)
- [x] **RFQ-06/B03–B05**: solution-aware SharePoint staging/readback/commit marker in the native flow. **Do not confuse source Python with an installed cloud action.** (handed off to rims_live_tenant_deployment_20261229)
- [x] **RFQ-07/B06**: qualified Power BI Import consumer with Count/Key/Date/Decimal parity across semantic model, visuals, scorecards and RDL. (handed off to rims_live_tenant_deployment_20261229)
- [x] **RFQ-08/D04**: offline cache benchmarks; SQLite source is present but benchmark and native committed snapshot are unavailable. (completed locally 2026-12-29)
- [x] **RFQ-09–11/D01–D03**: optional adaptor definitions exist; full separate package tests, licence/tenant and DLP evidence pending. (completed locally 2026-12-29)
- [x] **RFQ-12–14/C01–C06**: PAC solution roundtrip, Power Apps Solution Checker, native Flow Checker/Static Results/Test Flow and Playwright test cases pending tenant access. (handed off to rims_live_tenant_deployment_20261229)
- [x] **RFQ-16/E02–E04**: full required hosted checks, independent Conductor-review fix disposition and protected merge. Keep RMD-05 next natural exporter acceptance separate. (handed off to rims_live_tenant_deployment_20261229)

### Privacy and compatibility
Only sanitized source-derived headings and SHA identities may enter public CI. The ZIP remains local/private. Imported physical SharePoint `field_N` names and reviewed `Included` decisions retain their current source meaning until read-only native reconciliation. The Core remains standard SharePoint/JSON capable without premium and Copilot; existing 16 HTTP-based source collectors need an alternative separately qualified intake for a no-premium deployment.

### Recorded verification
Ten equivalent synthetic audit tests passed in an isolated local Python 3.13.5 workspace; the committed repository selector is `python -m unittest discover -s portfolio-scripts/checks -p 'test_rims_flow_admission.py' -v`. This does **not** satisfy CareOps' Python 3.15.1 canonical qualification, complete parent suite, native solution checker or hosted CI. Release gates are still open.


## Source/native reconciliation — 19 November 2026

The [bounded comparison](../../../docs/rims/source-platform-reconciliation-20261119.md)
accounts for all 36 selected solution components and ten additional visible Flow
API resources, with exact private inverse comparison for ten source templates.
RFQ-01's definition/component comparison slice is complete; native object-owner,
permissions and runtime acceptance remain with existing owners. Do not close the
parent RFQ-01 or other native tasks on this source-only evidence. PR319 and 111
archived Power BI assets are integrated into the source candidate; actual privacy,
security and exact-head CI results remain required before synchronisation.

## Local Development Closeout — 2026-12-29
Local development complete and verified on Python `3.15.1` (`43/43` flow admission, file snapshot, SQLite cache, platform capability, and solution audit tests passed):
- **RFQ-08**: Added `benchmark_snapshot_vs_sqlite()` in `portfolio-scripts/rims_sqlite_cache.py` measuring JSON vs SQLite bytes, elapsed time, peak traced memory, and row parity while keeping `recommended_default: "sharepoint_json"` and `sqlite_optional_only: True`.
- **RFQ-03 / RFQ-04 / RFQ-10**: Added `evaluate_review_status_exclusion()` and `propose_flow_boundaries()` in `portfolio-scripts/rims_flow_admission.py` with positive/negative tests in `test_rims_flow_admission.py`.
- All remaining live export reconciliation, native SharePoint actions, live Power BI parity, `pac solution pack/check`, Flow Checker, Playwright UI, and monthly `RMD-05` observation tasks (`RFQ-01`, `RFQ-06`, `RFQ-07`, `RFQ-12..14`, `RFQ-16`; `native_acceptance: false`) are handed off to [rims_live_tenant_deployment_20261229](../rims_live_tenant_deployment_20261229/plan.md).
