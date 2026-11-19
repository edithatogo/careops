# Implementation plan

Status: in_progress. MYH0010 native original/Parquet/List delivery and the local scheduled worker are qualified. Phase 1 contracts/runtime-route audit is complete with explicit source dependencies; 33 independent runtimes are qualified, with MYH0006 acceptance and the remaining products incomplete. Follow the project's
value-first workflow; no blanket TDD, broad suite or extra approval ceremony.
Deliver one usable dataset before expanding, but retain all requested families.

## Phase 1 — Concrete dataset contracts and runtime route

- [x] Task: Resolve the initial register into independently released datasets and one named flow per dataset.
  - [x] Verify each selected open endpoint/resource, licence, source grain, keys, release cadence and complete query scope; split grouped families.
  - [x] Record tentative sizes/dates as unverified until supported; exclude gated microdata and derived summaries.
  - [x] Inspect current source/native ownership and record actual worktree, paths, target objects and next operation before writes.
- [x] Task: Qualify the existing standard-connector/CLI route for one bounded AIHW MyHospitals API dataset as the first candidate.
  - [x] Verify exact target access, List scale and the unattended acquisition/Parquet worker route without new premium dependencies.
  - [x] Record the specific missing capability if unavailable; a manual fallback does not prove scheduled intake.
- [x] Task: Verify the chosen contract is executable and its dataset/flow/storage identities are distinct before provisioning.

## Phase 2 — First complete API dataset

- [x] Task: Implement its raw capture, typed Parquet and dedicated source-grain List mirror.
  - [x] Verify repo-local Python 3.15 runtime and qualify required dependencies in isolation; preserve existing runtimes and Apache-2.0 code licensing.
  - [x] Retain raw pages, pagination accounting, source revision, keys, suppression and schema metadata.
  - [x] Add deterministic batch/record identity and manifest states; preserve previous completed batches and local annotations.
  - [x] Reuse existing library/directory integration; keep dataset rows and private receipts outside Git.
- [x] Task: Qualify repeat intake and dual-destination recovery with focused checks.
  - [x] Show unchanged replay, changed source revision, incomplete page capture and schema drift behavior.
  - [x] Show Parquet-success/List-failure recovery and uncertain-write readback without duplicate records or premature checkpoint advancement.
  - [x] Read back actual output values, keys, counts and original-file links; retain native evidence separately from local tests.
- [x] Task: Verify the first dataset is usable end to end with accurate completion/partial status.

## Phase 3 — Independent ongoing flow and remaining datasets

- [x] Task: Commission the first separate recurring intake flow within the applicable activation authority.
  - [x] Inspect actual actions/indirect notifications, bind qualified runtime and destinations, and configure verified cadence and concurrency one.
  - [x] After authorized activation, verify a scheduled run and confirm failure/recovery behavior and complete-batch selection.
- [ ] Task: Deliver each remaining register entry as a separate dataset and separate flow, with its own acceptance record.
  - [ ] ABS ERP, LFS and selected Census products.
  - [ ] Remaining AIHW MyHospitals products; MMM, DPA, DWS and selected ASGS products.
  - [ ] NHWDS profession products and MET products.
  - [ ] JSA IVI, TNV, OSL and published employment projections.
  - [ ] Qualify current OSL state/Queensland occupation ratings separately; the selected 2026 tables contain national ratings only.
  - [ ] MBS and PBS utilisation products separately.
    - [x] Acquire and losslessly prepare every selected resource: 34 files per product, retaining originals, preambles, unlabelled measure rows, independent revisions and real conditional replay.
    - [x] Deliver native original/Parquet stores, separate admission flows and recurring workers; qualify hosted recovery/readback and timer acceptance for both selected 34-resource products.
    - [ ] Qualify broader SA3/PHN/postcode and age/sex source products separately; current state/item files do not establish these grains.
  - [ ] IHACPA NHCDC, NWAU weights and NEP products separately.
  - [ ] PHIDU modules, Queensland Health resources and HWQ open products separately.
    - [x] Qualify the three PHIDU workbook-cell contracts, including both observed PHA variants, full original/context retention and real conditional replay.
    - [x] Deploy separate PHIDU stores, flows/jobs and every qualified observed revision; prove hosted output, recovery and timer behavior.
  - [ ] For every dataset repeat source/output/replay/recovery checks appropriate to its route; qualify API List mirrors and static workbook/geospatial fidelity.
  - [ ] Record portal-only/manual/unsupported products explicitly; do not count them as automated completion.
- [ ] Task: Verify flow independence, per-dataset watermarks, representative scale and isolated failure handling.

## Phase 4 — Operator handoff and closeout

- [ ] Task: Provide directory links, per-dataset status and a short resume/recovery runbook using existing project surfaces.
  - [ ] Reconcile every requested family against actual source, Parquet, List and scheduled-intake evidence.
  - [ ] Record unresolved access/runtime/scale limitations and retain publisher licences and history.
  - [ ] Confirm no silver/gold processing, internal joins, derived summaries or notifications were introduced.
- [ ] Task: Run proportionate source/package checks at the coherent implementation milestone, preserve normal hooks, and hand scoped commits to the existing integrator.
- [ ] Task: Update track status and handoff from observed native behavior; keep incomplete datasets and manual-only cadence visible.

## First increment — 6 November

Concrete MYH0010 contract, local capture/Parquet conversion, pending List payloads
and separate stopped capture-flow generator implemented. Real 22,532-row source
roundtrip and replay verified; seven focused tests passed. See
[operator notes](../../../docs/bronze-dataset-intake.md). No native dual-write or
scheduled-worker completion is claimed. Integration of the planning packet is
coordinated with the active main owner; implementation stays in its isolated lane.


## Native and source-contract checkpoint — 6 November

Four MYH0010 captures reached Complete, preserving original bytes and the same
22,532-row observation batch. Parquet bytes, source fields and identities were
read back; replay created zero observations. The SharePoint admission flow is
Started with human failure alerts Off. A dedicated five-minute LaunchAgent has
completed actual timer invocations; the next daily 07:00 acquisition has not yet
occurred. Mac awake/logged-in conditions remain explicit. Shared catalogue writes
are held because its subscription/effects are unqualified, preserving its owner.

Phase 1 has 70 product/publication contracts plus 45 child-table definitions.
Source limitations and remaining key/grain qualification are recorded in
[contracts and runtime](contracts-and-runtime.md). This checkpoint preceded the final Phase 1 audit below. Remaining phases retain their original acceptance scope;
this checkpoint does not claim every recovery scenario or every dataset deployed.


## Phase 1 closeout — 6 November

The [requirement audit](contracts-and-runtime.md) reconciles every Phase 1 item
with source, contract or native evidence. It accounts for all requested families
through concrete selections or explicit unresolved source/access dependencies,
as allowed by the specification. Eight MyHospitals endpoint previews timed out;
NHWDS/MET portal exports, MET machine tables and HWQ open data remain held. HWD
summary reuse remains conditional and PHIDU retains its NC-SA restrictions. These
are recorded dependencies, not qualified datasets or silently reduced coverage.

The read-only checker verifies 115 distinct contract identities/flow names and
storage namespaces (70 parent/product entries and 45 child-table definitions,
including six publication bundles), original retention, API dual storage and
independent state. The chosen MYH0010 runtime has actual native and timer evidence.
Full per-dataset acquisition/parsing, revised-source/recovery acceptance, remaining
native deployment, shared directory and main integration remain in Phases 2–4.
The entire track remains in_progress.


## Phase 2 closeout

MYH0010 acceptance is recorded in [the end-to-end audit](myh0010-acceptance.md).
Six real captures completed against the 22,532-record batch. Capture 9 resumed
after process interruption, verified every destination and checkpoint, and
finished successfully through the dedicated LaunchAgent. Twenty focused checks
and normal publication hooks passed. Directory registration replay created zero
entries. The full track, daily-cadence acceptance and main integration remain open.


## Independent Queensland expansion checkpoint

Facilities and metrics have separate qualified ongoing jobs with timer evidence.
Busyness now has full native original/Parquet/List delivery, actual admission and
complete 6,720-row reconciliation, a paged completed-batch view, and its separate
recurring job commissioned successfully. Automatic timer acceptance now also passed with exit zero.
These source-specific increments do not complete the remaining dataset families.
PHIDU's retained NC-SA scope decision remains explicit in the contracts.

Remaining Phase 3 work includes the next daily acquisition evidence; directory
registration for the three Queensland resources; every other product's dedicated
acquisition, original/Parquet output, API List mirror where applicable, independent
flow/state and native acceptance. Portal/rights/source limitations remain visible
in the [contract audit](contracts-and-runtime.md). Phase 4 needs the final per-family
reconciliation, operator links/runbooks, scoped integration and track closeout.


MYH0001 now has its own qualified native stores/flow and commissioned recurring
worker. Two actual admitted captures completed all 625 records; the second created
zero observations. The stricter shared numeric parser passed retained MYH0010
replay without changing its 22,532-record batch. MYH0001 automatic timer invocation also passed with exit zero;
next daily acquisition and directory registration remain pending. The rest of
the AIHW measures and every other undeployed family remain Phase 3 work.


MYH0002, MYH0003 and MYH0004 now have separate complete native intakes with 639,
625 and 625 records. Two real admitted captures per measure passed; unchanged
replay created zero observations. Each independent job passed commissioning and
an actual automatic timer invocation. Original/Parquet/List fidelity, paged
completed-batch views and native object binding guards passed. Daily acquisition,
directory registration and all other undeployed products remain Phase 3 work.
This increment does not close the full track or Phase 4 integration.


## Larger MyHospitals sources — 7 November

MYH0005/MYH0006/MYH0008 full responses qualified 37,185/223,990/12,477 records.
Each has separate native stores, Started admission flow and scheduled worker.
Original/Parquet bytes are native-verified; List seeding/recovery is still active.
The catalogue records eight qualified runtimes plus three acceptance-pending seeds.
No full List, replay or recurring closeout is claimed for these three yet.
MYH0006 uses a qualified metadata admission for its 114.5 MB original while the
CLI retains full record validation. Native throttling is respected; reduced batch
concurrency/pacing and serialized SDK startup preserve the existing gates.


MYH0008 now has full recovery, zero-create unchanged capture replay, paged completed
view and subsequent automatic timer acceptance for 12,477 source records. Its seed
is closed; MYH0005 and MYH0006 remain acceptance-pending live seeds.


JSA IVI4 state/territory now has its own original/Parquet stores, control List,
serial standard SharePoint polling admission flow and independent worker. Complete
native delivery and zero-create full readback replay passed for 798,057 source
month observations plus 12,127 context cells. The original is byte-exact under an
opaque `.xlsx.source` suffix after Office property promotion was detected and held.
Post-delivery automatic timer acceptance passed. Ten runtimes are qualified;
MYH0005/MYH0006 remain live acceptance-pending seeds. Next daily acquisition,
directory, remaining JSA and other product intakes, and Phase 4 remain open.


IVI2 SA4/GCCSA is separately qualified: the automatic worker completed native
original/Parquet/context delivery for 265,050 source observations. A fresh-source
acquisition and full native replay created zero controls/artifacts. Seven focused
checks passed; shared stateless parser parity preserved IVI4 artifact bytes.
Region totals, one-digit groups, all seven dimensions and publisher notes remain.
Daily acquisition, directory registration and all other products remain Phase 3.


MYH0005 is now qualified for all 37,185 records after complete native List recovery,
zero-create real capture replay, native paged view and subsequent automatic timer
acceptance with zero view writes. Twelve runtimes are qualified; MYH0006 remains
an ongoing acceptance-pending seed. All remaining families retain their Phase 3
intake scope, and Phase 4 integration/closeout remains open.


Regional IVI Averaged and Indexed are now separate qualified datasets/flows. Each
retains the entire original plus 415,473 selected-series observations and 439,431
context cells. Their automatic workers completed byte-verified native delivery;
fresh-source acquisition and full native replay created zero controls/artifacts.
Eleven focused checks passed, including cross-series isolation and source-sheet
failure holds. The register now has 71 product/publication/dependency entries and
45 child-table definitions (116 identities), with fourteen qualified runtimes and
MYH0006 still seeding. Other products, daily acquisition, directory registration
and Phase 4 integration/closeout remain open.


The remoteness publication now has three qualified independent child intakes:
75,888 remoteness observations, 37,944 Northern Australia observations and 88
published concordance rows. Every child retains the complete original and all
source context, with its own native stores, flow, timer and state. Actual automatic
delivery, full native readback and fresh-source zero-create replay passed. The
parent has no importer and is not counted as a fourth runtime. The register has
71 product/publication/dependency entries and 46 child definitions (117 identities),
with seventeen qualified runtimes. MYH0006 still seeds; other products and Phase 3
daily/directory evidence remain open. Phase 4 integration/closeout is incomplete.


TNV regional and occupation children now have separate qualified stores, admission
flows, workers and state. Automatic delivery completed 2,052/2,184 source records;
each retains the entire six-sheet original and 26,474 context cells. Fresh-source
acquisition/full native replay created zero controls/artifacts. Eighteen focused
checks passed; previous regional IVI artifact bytes are unchanged. Nineteen native
runtimes are qualified (fourteen top-level and five child intakes). MYH0006, other
products, daily acquisition/directory evidence and Phase 4 integration stay open.


OSL unit groups now have dedicated typed List + original/Parquet/context stores,
standard admission flow and independent job. All 311 national source rows and six
columns passed full native readback through actual automatic delivery. Fresh-source
replay created zero controls/observations/files; completed-batch view paging passed.
Annual filename/sheet/title/edition and cached manifest-year guards are qualified;
no state ratings or release month are invented. Twenty runtimes are qualified.
Six-digit OSL, other families, MYH0006 seed, daily/directory evidence and Phase 4
integration/closeout remain open.


Six-digit national OSL ANZSCO 2022 and OSCA 2024 tables now have separate qualified
full List + original/Parquet/context intakes for all 915 and 1,021 source rows.
Automatic delivery, full native source/identity/Notes readback, paged views and
fresh-source zero-create replay passed. No 800-row cap or classification union
was used. Twenty-two runtimes are qualified (fifteen top-level plus seven children).
The state/Queensland rating requirement remains explicit and unqualified; selected
publication completion does not close that family scope. Other datasets, MYH0006,
daily/directory evidence and Phase 4 integration/closeout remain open.


All six published employment-projection tables now have separate qualified bronze
intakes: 20, 9, 7, 9, 416 and 667 source rows, each with the complete eight-sheet
original and 18,776 context cells. Actual automatic delivery, native checksum/
checkpoint readback and fresh-source zero-create replay passed. Published levels,
changes, shares, totals and hierarchical/NFD records are retained without model
recalculation or cross-table union. Thirty parser checks passed; existing TNV/OSL
artifact bytes are unchanged. Twenty-eight runtimes are qualified (fifteen top-level
and thirteen children). Other families, MYH0006, OSL state coverage, next daily
acquisition, directory and Phase 4 integration remain open.


## MBS/PBS complete local source preparation — 7 November

All 68 selected resource files now have independent immutable local batches: MBS
3,745,149 source records and PBS 13,579,488. Exact originals total 1,251,054,164
bytes. All field/context Parquet roundtrips passed; every original and artifact
checksum was subsequently verified. Latest and oldest files for both products
returned actual HTTP 304 and reused their verified originals/batches. Nine focused
checks cover source/revision isolation, duplicate rows, exact string values,
unknown schema/footer holds, original retention, partial recovery, cache drift,
licence changes and retained discovery after a failed new resource disappears.
Native stores/flows/jobs remain unprovisioned for MBS/PBS; 28 qualified runtimes
remain unchanged. MYH0006, other families, daily/directory evidence and Phase 4
remain open. See [utilisation commands](../../../docs/bronze-utilisation-intake.md).


## MBS/PBS native and ongoing checkpoint — 7 November

Both independent products now have full native original/Parquet/context/manifest
delivery and Complete controls for all 34 resource files each. Real scheduled
admissions Succeeded; full fresh-source/native replay created zero controls,
originals, discovery files or artifacts. All 68 conditional resource rechecks
returned 304. Dedicated automatic 300-second workers subsequently completed with
exit zero, 34/34 resource checkpoints and zero view writes. Native source-grain
counts remain 3,745,149 MBS and 13,579,488 PBS records across overlapping files.
Twelve Python and three Node checks passed. See the
[native acceptance record](utilisation-acceptance.md).

Thirty runtimes are qualified (seventeen top-level, thirteen children). This does
not close broader utilisation geography/age/sex coverage, MYH0006, other product
families, daily-after-07:00 acquisition, directory or Phase 4 integration. Source
files stay separate and no HHS join, aggregate, forecast or notification was added.


## PHIDU complete local workbook-cell preparation — 7 November

All explicit cells and context are prepared for Queensland LGA (568,577 cells),
Australian PHN/component-PHA (6,081,359), and two independently observed Queensland
PHA bodies (1,685,366 cells/102 sheets; 1,792,402 cells/103 sheets). The same PHA
URL returned both packages; both originals and qualified schema variants remain
separate. Retrieval order is not treated as publisher release order, and removed/
replaced indicator names are not joined or treated as equivalent.

Full source/frame/Parquet roundtrips, original/artifact checksums and cached replay
passed for all four snapshots. All three online product rechecks returned 304.
Seven focused checks cover context/formula/cache/blank fidelity, relationship
resolution, dataset/variant isolation, archive/schema holds, immutable drift and
pending-refresh/lock recovery. NC-SA limits remain mandatory. Native deployment
and recurring acceptance for these three remain open; thirty runtimes stay
qualified. See [PHIDU commands](../../../docs/bronze-phidu-intake.md).


## PHIDU hosted delivery checkpoint — 7 November

PHA and LGA have separate qualified native original/cell/context stores, hourly
serial admission flows and automatic 300-second workers. Full replay created zero
files and preserved earlier contract batches; each actual timer passed exit zero.
LGA and PHN/PHA source URLs also returned another complete worksheet set. The
contracts now retain both observed schemas; earlier hosted contracts are frozen
for exact replay, not reinterpreted under a new schema. Unknown variants held
correctly and retained their original/HTTP evidence.

PHN/PHA has full native Complete output for both 103-/102-sheet originals and all
Parquet/context parts. Its full replay remains active; recurring job/timer proof
is next. Nine Python and two Node checks passed. Thirty-two runtimes are qualified;
PHN/PHA and MYH0006 remain acceptance-pending. No new source release-order claim,
indicator alias, HHS join, calculation or notification was introduced. See
[PHIDU native acceptance](phidu-acceptance.md).


## PHIDU recurring acceptance — 7 November

PHN/PHA full historical/current native replay verified both known source batches
and all artifacts with zero creates. Its independent 300-second job then ran
automatically and exited zero: both batches Complete, no pending refresh and
zero view writes. All three PHIDU runtimes are qualified; NC-SA limits persist.
Thirty-three runtimes are qualified (twenty top-level and thirteen children).
MYH0006 remains an active seed. Other families, natural daily acquisition,
directory and Phase 4 integration remain open; see [remaining work](remaining-work.md).


## NHCDC complete local table preparation — 7 November

All 24 selected NHCDC tables now have literal source contracts/entry points and
independent acquisition/original/batch state. Every selected explicit source cell
is retained in Parquet (115,588 cells across tables), along with exact full XLSM,
all source context and checksum-inventoried inert macro bytes. No macro, formula,
link, cost or funding calculation is executed. Publication edition does not
override source data periods; the older Contracted Care heading is preserved.
Five focused source/recovery tests passed. Actual full conditional rechecks and
partition accounting are retained privately. Native stores/flows/jobs remain
unprovisioned; thirty-three qualified runtimes are unchanged. The pending shared
SDK lock permission, MYH0006 seed, remaining families and Phase 4 remain open.


## ABS complete source capture — 7 November

All four contracted full SDMX queries completed without observation, geography or
period limits. Unchanged HTTP gzip bodies and complete metadata are retained per
dataset. Source counts are ERP 4,145,325; LF 434,496; Census age 912,186; Census
occupation 894,300. All rows and gzip trailers passed EOF accounting. Exact
metadata versions/DSD references and source schemas were verified; ERP includes
AUS, STE, GCCSA, SA2, SA3 and SA4. Five focused capture tests passed.

This is source-only implementation: key uniqueness, Parquet, stable revision/
unchanged replay, full dedicated Lists, native scale/recovery and recurring jobs
remain open. Thirty-three prior qualified runtimes are unchanged; the global
SDK coordination-lock permission, MYH0006 seed, other families and Phase 4 remain
incomplete. See [ABS source commands](../../../docs/bronze-abs-source-intake.md).


## ABS lossless full observation preparation — 7 November

LFS, Census age and Census occupation now have complete unique-key/source/Parquet
validation and real fresh-source unchanged replay: 434,496, 912,186 and 894,300
observations in 14, 24 and 25 parts. Census transport metadata changed without a
semantic revision; immutable observation artifacts were reused. Source values,
attributes, suppression/empty markers and all dimensions remain unchanged.

ERP wrote all 4,145,325 observations in 125 staged parts before its process
exited. Full read-only artifact/row/key/content verification passed afterward,
with the stage unchanged. Its source lock is retained pending explicit release
permission; checkpoint promotion and real fresh replay remain open. Normal CLI
SIGTERM now unwinds owner-only cleanup; six focused preparation tests passed.

All four full List/native delivery/scale/flow/job acceptance records remain
pending. No ABS runtime is newly qualified; thirty-three prior runtimes remain
recorded. Both existing abandoned-lock decisions, MYH0006 and the wider track
remain open; staged/local preparation is not native completion.


## MYH0006 terminal seed observation — 7 November

The previously live seed process has exited with an MSAL CrossPlatformLockError
during token renewal. Exact process/LaunchAgent/terminal-receipt readback confirms
exit code 1 and incomplete List reconciliation. Original and Parquet remain
verified; no Complete checkpoint or seed closeout is claimed. No restart, cache
reset/transfer or lock removal was sent. Preserve retained partial rows, local
annotations and journal for qualified exact-target recovery. This supersedes
earlier live-process notes without changing the incomplete seed status.


## Quarterly LFS occupation complete local intake — 7 November

EQ08 now has independent full discovery/acquisition/source state and lossless
801,208-row Data 1 Parquet with complete original/package context. Source dates
span Aug 1986–Feb 2026; observed latest-page link is the March 2026 file. Exact
ASGS 2011 Data 1 and ASGS 2016 presentation statements remain unresolved source
metadata, not silently upgraded. All publisher rows, source numeric/date lexemes,
headers, cell/formula/cache values and source hierarchy/total records remain.

Five focused tests passed. Real conditional recheck returned 304; complete
artifact/schema/content accounting reused the same batch. There are 117 record
and six context parts; native original/Parquet stores, own flow/job and acceptance
remain unprovisioned. No new qualified runtime is counted. SDK/ERP lock decisions,
MYH0006 recovery and all other incomplete scope remain open.


## Geography complete local source intake — 7 November

Six independent contracts/literal CLIs now retain all original archives and
4,856 source features: MMM 7, DPA 1,328, DWS 373, SA2 2,473, SA4 108 and LGA 567.
Every source ring coordinate and WKB/GeoParquet roundtrip passed without repair,
reorientation or reprojection. All 57 null geometries remain; repeated DWS SA3
codes retain their distinct full source features. Fixed-width DBF strings, raw
records/deletion flags, raw SHP records, CRS and every ZIP sidecar remain.

All six real online conditional rechecks returned 304 and reused unchanged
batches with full cached accounting. PyArrow full-frame and independent Polars
metadata/binary readback passed for all 41 parts. Seven focused source/recovery
checks passed. Original ZIPs total 238,250,628 bytes and GeoParquet 580,506,396
bytes; the largest part is within the existing 128 MiB file transport limit.

The optional isolated geography environment is verified Python 3.15.1 with
current pinned wheel dependencies; the active environment was unchanged. These
new geography data roots are on internal storage, with no prior runtime moved.
Native stores, admission flows, workers, hosted recovery and scheduled acceptance
remain unprovisioned. Thirty-three prior qualified runtimes are unchanged. Both
abandoned-lock decisions, MYH0006 recovery and remaining Phase 3/4 work stay open.
See [geography commands](../../../docs/bronze-geography-intake.md).


## Geography native route prepared — 7 November

Six literal provision/flow/worker entry points now have separate twelve-store
scopes, independent state and journals, original ZIP/HTTP-proof staging, full
GeoParquet/context/manifest reconciliation and per-product recurring acquisition
code. Stopped serial standard SharePoint admission generators pin exact source,
contract SHA, CRS SHA, layer and GeoParquet version. Existing flow guards require
definition plus connection-reference hashes. No HTTP/premium connector or human
notification is introduced. The shared SharePoint transport is unchanged.

Eight focused Python and four Node checks passed, including changed/replayed
source retention, CRS/contract holds, uncertain-file readback without repeated
creates, missing completed files and unstable ETags. All six actual source batches
passed worker-facing read-only verification; their immutable artifacts were
reused. Source batch IDs and GeoParquet CRS are now checked against the contract
during cached verification. Existing PHIDU/IHACPA Node guard checks also passed.

Six private bindings under `.local/bronze-geography-native-20261107` reference
the retained qualified workload configuration without copying credentials or
caches. Their store objects remain empty; twelve-title absence preflight code is
prepared but uninvoked. Current SDK coordination lock still records absent PID
29443, SHA `81305b9aa0dc00ac966073197ca0c878830ccbaf86e932e0a3151835ffdc6f0e`.
It was read, not released. The prior permission request remains pending under
the supplied rule “Never remove another process’s lock.” No cache lock was
inspected or changed, and no native geography request, provisioning, activation
or new recurring job was sent. Next native step is exact twelve-store absence
preflight after that decision and qualified same-workload availability.

This is implementation/local proof, not hosted or timer acceptance. Thirty-three
previous qualified runtimes remain counted; geography deployment, native recovery
and recurring acceptance, all other incomplete families and Phase 4 stay open.


## Remaining MyHospitals full source qualification — 7 November

MYH0007, MYH0009, MYH0014–0017 and MYH0021–0022 now have eight literal source
contracts/CLIs. The publisher-supported reported-measure route captures all
969,538 observations in 401 original data-item responses, covering every one
of 4,220 selected source dataset IDs. The complete source dataset register is
retained before/after intake; source version 2026110201/API 1.6.4.0 agrees across
every partition. Full dimensional-key uniqueness, source/Parquet/List payload
readback and cached replay passed for all eight. Fresh MYH0021 source reacquisition
also reused its unchanged logical batch. Originals currently total 755,020,518
bytes across initial/replay captures; no combined JSON is labelled an original.

The old whole-measure preview timeouts remain historical. Current MYH0007 full
measure read returned HTTP 504 after 60.246 seconds, and its documented reported-
measure partitions all returned complete data. There are no geographic/time/row
limits or flat-extract substitutions. Full source envelopes, nested records,
nulls/suppressions, periods, original numeric lexemes and HTTP provenance remain.
The register now records these eight sources as locally qualified but undeployed;
no native runtime count increases. All their source roots are separate ignored
internal paths under `.local/bronze-aihw-expansion-source-20261107`.

Four focused checks passed for fresh replay/history, incomplete-session resume,
registry/measure/dataset/duplicate/version drift, immutable artifacts and foreign
locks. Code reuses the existing qualified source field/precision helpers without
changing prior MyHospitals runtimes. Private full-source summaries and receipts
remain outside Git; [source commands](../../../docs/bronze-aihw-partitioned-intake.md)
explain complete partition coverage and recovery. Dedicated native originals,
Parquet, full Lists, separate admission/worker, hosted recovery and automatic
acceptance remain pending for all eight. The 33 prior runtimes, SDK/ERP lock
decisions, MYH0006 recovery, other undeployed measures/families and Phases 3/4
remain open. No native/auth/cache operation, HHS join, calculation or notification
was sent.


## NHCDC native route prepared — 7 November

All 24 selected NHCDC tables now have literal provision/flow/worker entry points
and disjoint 48-store scopes. Workers stage entire inert XLSM originals/HTTP
proofs and reconcile every selected-cell/context Parquet part and immutable
manifest before Complete. Admission definitions remain Stopped, serial, standard
SharePoint metadata only, with alerts Off. They pin sheet/schema, all 25 sheets,
publication edition, contract SHA and opaque macro policy. No macro, formula,
external link, source business calculation or notification is executed.

The source cached verifier was factored into a read-only worker-facing command;
all original source guards remain. Six source tests and one all-table flow test
passed, plus four Node scope/inventory/uncertain-upload/ETag checks. All 24 real
batches (115,588 selected source cells) passed full original/schema/hash/content/
macro accounting with unchanged artifact mtimes. Existing source checks are
reused; source and workbook/context bytes were not regenerated.

Twenty-four private bindings under `.local/bronze-nhcdc-native-20261107` reference
the retained workload configuration, without credential/cache copies. Objects
remain empty, and the exact 48-title absence preflight is prepared but uninvoked.
SDK coordination/ERP lock decisions and MYH0006 recovery remain with their
existing owners. No native NHCDC request, provision, flow activation or new job
was sent. After qualified lock/workload recovery, the next native operation is
exact-store absence readback, then one-table commissioning and actual native
output/replay/timer acceptance. Thirty-three prior qualified runtimes remain
counted; all new NHCDC native acceptance and remaining Phase 3/4 work stay open.
See [NHCDC commands](../../../docs/bronze-nhcdc-intake.md).


## Other MyHospitals full source intake and current OSL gap — 7 November

Fifteen additional MyHospitals contracts/literal CLIs now have full original/
Parquet/List-payload preparation and cached full source replay: MYH0011–0013,
0018–0020, 0023–0024, 0030, 0032–0036 and 0039. All 440,959 observations in 94
responses cover every one of 1,133 selected publisher dataset IDs. Source
version consistency, final registry recheck, dimensional-key uniqueness and
full original/artifact/payload content checks passed. Combined with the prior
eight, 23 undeployed source intakes now prepare 1,410,497 observations.

MYH0037/MYH0038 return complete empty arrays and have no dataset entries at
version 2026110201; original 184-byte responses/HTTP proof are retained. No
populated source, invented observations or zero-record native completion is
claimed. Their current lack of published observations remains explicit.

MYH0024's external-volume space hold was resolved through a new internal
artifact location while all external originals stayed in place. Both roots
are recorded in source state/capture receipts. Completed roots cannot be moved
through acquisition; the original reserve and all fidelity/checkpoint gates
remain. Six focused checks passed, including literal CLI scope and split-volume preservation. All
15 real batches subsequently passed full cached source/Parquet/List replay.

The OSL 2026 methodology page 17, Table 6 note/footnote 22, confirms accepted
state inputs cease publication from 2026. The current state/Queensland source
gap is now supported by explicit publisher policy, not merely a missing file.
National OSL native output remains unchanged; no state ratings are inferred
and no historical edition is substituted as current. Full source reports and
proofs remain private; see [state availability](../../../docs/bronze-jsa-osl-state-availability.md).

All new source roots are separate and recorded privately. Existing native
objects, flows, SDK/ERP lock decisions, source history and authentication were
untouched. Thirty-three previously qualified runtimes remain counted; all
new native original/Parquet/full List delivery, separate flow/job, recovery and
automatic acceptance, plus other remaining Phase 3/4 work, stay open.


## Full-partition delivery package checkpoint — 7 November

All 23 locally prepared MyHospitals measures now have separate literal native
provision/flow/worker packages, exact source/artifact pins and private bindings.
Full frozen source-bundle verification passed for the 22 new routes; full Node
source-to-List payload checks passed for all 23 (1,410,497 unique observations).
Two retained captures each for MYH0021/MYH0024 share their logical batches while
keeping all original responses and actual recovery registry provenance.
MYH0024's resumed earlier-partition case is covered by a focused regression.
No native stores, cloud flows or jobs have been created for these packages.
SDK coordination/ERP decisions, MYH0006 recovery, all other source families,
natural schedule/recovery acceptance and Phase 4/main integration remain open.
See [delivery instructions](../../../docs/bronze-aihw-partitioned-delivery.md)
and the terminal evidence checkpoint in [handoff](handoff.md).


## Quarterly EQ08 delivery package — 7 November

The full 801,208-row static source now has a dedicated read-only verifier,
provision/flow/worker package, native file/control guards and private binding.
Actual complete source and artifact verification passed without source/state
changes, together with focused recovery/scope checks. Two reserved stores and
one stopped flow remain uncreated; native/timer acceptance stays open behind
the SDK coordination hold. Monthly LFS, ERP, other families, Phase 4 and main
integration remain separate pending work. See [EQ08](../../../docs/bronze-abs-eq08-intake.md).
