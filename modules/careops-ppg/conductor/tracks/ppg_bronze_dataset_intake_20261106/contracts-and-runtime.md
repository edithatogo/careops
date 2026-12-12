# Dataset contracts and runtime — 6 November 2026

Phase 1 is complete as a contract and runtime-route increment. The full bronze
track remains in progress. The specification permits an explicit unresolved
source/access dependency for a requested family; those dependencies below remain
held and are not qualified sources or deployed intake flows.

## Geographic IVI child expansion — 7 November

The current register has 71 product/publication/dependency entries and 46 child
tables (117 identities). The remoteness workbook has three independent children:
its two published time series and the source concordance. Each owns a complete
original, records/context Parquet, native stores, flow, timer and state. The parent
is a publication bundle without a mixed-grain importer. Qualified runtime counts
now include child intakes separately; a parent cannot claim its children complete
until every child's own native output/timer acceptance is recorded. The checker
reports both parent and child status distributions; it remains a structural check,
not a substitute for private native receipts. Earlier snapshots below stay dated.

## Regional IVI expansion — 7 November

At the regional-series checkpoint the catalogue had 71 product/publication/dependency entries and 45
child-table definitions, with 116 independent identities. The original regional
IVI reservation now selects Averaged; Indexed has its own new dataset, flow,
control List/library, original history, job and state. Both retain the complete
three-sheet publisher workbook and all context. The source's different units are
never unioned or recomputed. Historical Phase 1 counts below remain dated evidence;
current per-dataset native acceptance is recorded in the catalogue and handoff.

## Contract register

The initial 6 November snapshot of [the catalogue](../../../config/bronze/dataset-contracts.json) contained 70 product,
publication or unresolved-source entries and 45 child-table definitions: 115
unique IDs, reserved flow names and storage namespaces. Six parent entries are
publication bundles. Their children have separate intake/state reservations;
the parents do not commission mixed-grain importers. These are definitions,
not 115 deployed datasets or flows.

Each contract records its exact resource or unresolved source, complete selection,
source grain/key policy, licence, proposed cadence, original retention, source
revision policy, storage namespace, state and runtime qualification. Child tables
inherit the immutable original publication, terms and release metadata explicitly,
while retaining their own flow, Parquet, manifest, List where required and state.

The checker is read-only and does not acquire data or deploy flows:

```sh
.venv/bin/python scripts/check_bronze_contracts.py
```

It verifies IDs, flow names, namespaces, List titles, original retention, API
Parquet/List requirements, inspected child sheets, independent state, concurrency
and runtime status. It passed for the current register and refused targeted
shared-namespace, missing-original and duplicate-table mutations. This structural
check is not evidence of source completeness, parser fidelity or native delivery.

## Family-by-family source evidence

| Requested family | Selected source and evidence | Remaining implementation dependency |
|---|---|---|
| ABS ERP, LFS, Census | Four named SDMX dataflows: structural dimensions checked; bounded CSV GETs returned 200. EQ08 workbook integrity and 801,212-row worksheet inspected. | Full acquisition/partition reconciliation, unique keys, delta/deletion semantics and List volume. ERP's all-series selection includes every published region type, not SA2 only. |
| AIHW MyHospitals | Official measure register identifies 33 measures. MYH0010 is natively delivered. Twenty-four other endpoint previews returned 200; eight timed out. | Full per-measure acquisition/schema/keys and runtime; the eight timed-out endpoints remain explicitly unqualified. Preview success is not a complete capture. |
| MMM, DPA, DWS, ASGS | Six selected archives passed integrity, DBF and CRS inspection. Publisher keys checked; DWS preserves 373 features across 340 SA3 codes using complete feature fingerprints. | Lossless geometry/GeoParquet parser, roundtrip and revision behavior. MMM's seven classification features are not a mesh-block crosswalk. |
| NHWDS | Public nursing, medical and allied summary pages expose four, five and two tables; headers/spans inspected. | HWD terms permit specified unaltered internal/non-commercial uses, not blanket open redistribution. Transformation/republication and full portal exports remain conditional/unqualified. Public summaries are not full cubes. |
| MET | Historical 2019 summary/report pages returned 200 but exposed no HTML tables or direct machine-table assets in the bounded checks. | Historical machine-readable tables and current portal exports remain unresolved; no older summary substitutes for current training cubes. |
| JSA IVI, TNV, OSL, projections | Eight workbooks passed integrity/worksheet inspection. Regional grains, TNV tables, projection tables, OSL ANZSCO/OSCA and IVI remoteness/Northern Australia tables have separate contracts. | Dataset parsers, complete source keys and representative volume. OSL has no assumed 800-row cap. Source projections are retained, never recalculated. |
| MBS / PBS | Separate CKAN item-data resources; bounded CSV reads verified state/item headers and descriptive preambles. | Each release's full schema/keys and complete acquisition. Historical half-year and monthly files overlap: retain file/revision identity and do not concatenate into a double-counted series. These resources do not prove SA3/postcode/age/sex coverage. |
| IHACPA | Exact NHCDC appendix, price-weight workbook and determination PDF assets returned 200. Workbook tables and terms inspected; XLSM macros never executed. | Separate table parsers/keys, source classification versions and output checks. Supporting PDF alone does not qualify observation Parquet. Landing-page challenge did not imply asset denial. |
| PHIDU | Three workbooks passed integrity/worksheet inspection, including the 61.5 MB PHN/PHA file. Multirow headers, source totals and indicator sheets retained in the source-cell contract. | Lossless cell/header/formula/context parsing and output checks. User retained PHIDU explicitly under CC BY-NC-SA 3.0 AU; those limits and attribution remain mandatory. |
| the state health department | Three exact CKAN resources returned 200 with 40 facilities, 40 current-status rows and 6,720 busyness rows in declared totals; fields inspected. | Full pagination/snapshot stability, source keys, new bronze targets and runtime. Existing operational importer is separately owned and unchanged. |
| HWQ | Publisher PDF cover confirms the 30 November 2024 snapshot despite its 2025 filename. | Open machine-readable data and reuse terms remain unqualified. No assumed November release or survey microdata intake. |

All counts and resource choices are the observed 6 November snapshot, not future
release guarantees. Original size ranges and month-of-release claims remain
unverified estimates unless explicitly recorded as observed evidence. Polling is
proposed, except the configured MYH0010 job. No provider-level catch-all flow,
internal join, computed HHS/college summary, reconstructed microdata or analytical
output is commissioned. G-NAF remains an unselected contextual candidate.

## Requirement audit for Phase 1

| Original requirement | Evidence and disposition |
|---|---|
| Resolve families into independent datasets/flows | Concrete catalogue selections and child sheets; unique identity/namespace check passed. Unresolved NHWDS/MET/HWQ and eight AIHW acquisition checks are explicit dependencies, as permitted by the specification. |
| Verify endpoint, licence, grain, key policy, cadence and complete selection | Exact publisher resource/metadata/schema checks summarised above; licence references and restrictive terms retained. Source contracts specify all records/series/files or exact sheets. Full parser/key-uniqueness/volume qualification is held for each later dataset implementation. No unqualified source is marked operational. |
| Keep tentative sizes/dates and excluded data explicit | Catalogue qualification policy and per-entry cadence qualification distinguish observations from estimates. Gated microdata and derived summaries are excluded; portal products remain held. |
| Inspect and retain ownership before native writes | Isolated worktree and owner history in [handoff](handoff.md); private journals and frozen native receipts. Only dedicated MYH0010 scopes were written. Main, existing flows and shared authentication were preserved. |
| Qualify one standard-connector/CLI runtime, target and List scale | MYH0010 original/Parquet byte checks and full 22,532-row native reconciliation; actual SharePoint admission runs and launchd timer invocations. No premium connector or paid worker. |
| Record missing capabilities accurately | Failed URL-copy route replaced with CLI capture. Mac awake/logged-in dependency, unobserved next daily 07:00 acquisition, held shared directory effects and remaining source/parser dependencies are explicit. |
| Prove chosen executable contract and distinct identities | Frozen MYH0010 contract, real acquisition/conversion, separate owned native Lists/library/flow/job and repeat reconciliation. Catalogue reservations are distinct; only MYH0010 claims native runtime. |

This closes the selected contract/runtime-route phase, not the full track's
changed-source, recovery, per-dataset deployment, directory and integration gates.

## Qualified MYH0010 runtime and limits

The [operator notes](../../../docs/bronze-dataset-intake.md) describe CLI acquisition,
standard SharePoint admission and the dedicated local worker. Four real captures
reached Complete against one 22,532-row batch, with original/Parquet byte readback
and zero-create replay. Actual flow runs and timer invocations succeeded. Twelve
focused source/runtime checks passed; unchanged receipts are reused. Detailed
native IDs, original bytes, identity pins and mutation journals remain private.

The Mac must be awake and logged in with the saved selected workload available.
The next daily 07:00 acquisition has not yet been observed. This is not an always-on
cloud worker. Shared directory integration remains held because of its unknown
subscription/effects. Do not move or archive the worktree or replace its environment
while its LaunchAgent is bound there. The frozen MYH0010 execution contract includes
historical preparation-status fields; its whole content participates in batch
identity. Current runtime status is in this catalogue/private native receipt, not
those historical fields. Do not casually edit that active contract to update status.

Integrator coordination after `4c099250` was refused because the existing chat is
archived. It was not unarchived. Main integration is pending; scoped source commits
and this lane's handoff remain available. No shared checkout or native scope was
claimed merely because another chat is archived.


## MyHospitals source-access update — 7 November

The eight timed-out sources in the Phase 1 audit now have complete local source
qualification through AIHW's documented reported-measure route. All 4,220
selected publisher dataset IDs are represented across 401 original responses
and 969,538 observations, with consistent source versions and final registry
recheck. Original/Parquet/full List payload accounting and local replay passed.
Prior whole-measure timeout observations are retained; no direct-endpoint parity
or native deployment is inferred. The eight register statuses are now
`contract_defined_runtime_not_deployed`; qualified native runtimes remain 33.
See [source implementation](../../../docs/bronze-aihw-partitioned-intake.md).


## Other MyHospitals and OSL source checkpoint — 7 November

Fifteen more MyHospitals sources now have complete local acquisition, originals,
Parquet/full List payloads and cached replay (440,959 observations). Together
with the prior eight, 23 undeployed intakes prepare 1,410,497 observations.
MYH0037/MYH0038 currently return complete empty responses with no dataset
registry entries; their originals are retained without inferring populated
data or native completion. Initial schema-preview evidence remains historical;
current register flags distinguish full capture and actual observation supply.

OSL 2026 state/territory inputs are explicitly not published, according to the
[methodology](https://www.jobsandskills.gov.au/sites/default/files/2026-10/2026_osl_methodology.pdf),
printed page 17/Table 6 note and footnote 22. The current state/state
requirement remains a source gap; national ratings cannot stand in for it.
Native runtime count remains 33. See [MyHospitals source commands](../../../docs/bronze-aihw-partitioned-intake.md)
and [state availability](../../../docs/bronze-jsa-osl-state-availability.md).
