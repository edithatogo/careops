# Recovered source integration

**Status: bounded P1 reconciliation and verification tooling implemented;
source admission and integration acceptance pending.**
This supporting recovery track records the work requested on 15–16 November 2026.
It supplies evidence and bounded implementation tasks to the existing suite
coordinator and module owners. It does not replace their plans or priorities.

## Integration decision

Continue from the maintained public CareOps `main` history. Admit useful recovered
source in small, owner-reviewed changes after comparing it with current code.
Keep archive identities and disposition records as provenance; retain the raw
archives and their independent history outside the public repository.

The baseline for this plan is
[`11f5b224fdd0263cc9ec7f27441231eb72674a24`](https://github.com/edithatogo/careops/commit/11f5b224fdd0263cc9ec7f27441231eb72674a24),
with 248 reachable commits, rechecked for P1. The freshly reconstructed archive chain has a separate
snapshot root and 25 commits through v0.7.1. Its `master` stops at v0.7.0, while
the v0.7.1 tag identifies the later tip. These histories do not provide a basis
for an unrelated-history merge, wholesale replacement or historical backdating.

## What the recovered files resolve

All 20 supplied file instances were received and audited across the recovery
session, representing 16 distinct artifacts. File intake is complete for that
supplied set. Full original development history, external gitlink objects and
native acceptance evidence remain separate questions.

The P1 pass recovered all later artifacts, completed two independent private
bundle reconstructions and freshly compared v0.7.1 with main and 11 owner heads
under repository-local Python 3.15.1. The executable verifier checks actual
artifact bytes and Git objects; its independent tests use fictional inputs.

| Fresh P1 finding | Evidence | Consequence |
| --- | --- | --- |
| Complete supplied intake | All 20 instances / 16 artifacts verified; three missing ZIP hashes recovered | The local-availability/hash gap is closed. Pre-snapshot history and external gitlink objects remain separate gaps. |
| Latest source versus main | 3,966 identical blobs, 30 divergent and 161 absent paths | All 191 exceptions receive per-path decisions; no application import is admitted. |
| Post-root development | 24 commits and 73 changed paths, all within those 191 exceptions | Exact commit-to-path provenance is retained without importing private history. |
| Existing owner overlap | All 191 exceptions compared with 11 pinned heads; no post-root source blob matches any owner tree | Existing lanes receive bounded packets; semantic review remains necessary. |
| P0 tooling ownership | All 20 P0 tooling paths absent from main match PR314 exactly | Preserve that owner; selected upstream rights/parity still need review. |
| Historical modes | 3,972 shared paths have different Git modes | Preserve current modes; no blanket import or chmod. |

The [P1 handoff](p1-handoff.md) gives concrete owner routes, unassigned holds,
static defects, CI dependencies and qualification requirements. The
[P1 record](p1-reconciliation.json) binds exact identities, rights context,
admission decisions, destinations and missing evidence for each exception.

### Retained P0 comparison

The earlier pass freshly compared v0.5.0 and both updated ZIP variants. These
observations remain useful; they are not substituted for the latest P1 comparison.

| Finding | Evidence | Integration consequence |
| --- | --- | --- |
| Updated-only paths already match main | 373 of 394 have identical path and Git blob | Retain the maintained files; no restoration change is needed. |
| Remaining updated-only paths | 19 developer skill/reference files and one bootstrap script absent from main; one native-adapter plan differs | P1 routes the 20 exact matches through PR314. The N09 receiving architect still needs confirmation. |
| v0.5-only expansion paths | All 38 absent from main, with no identical blobs elsewhere | Review as source candidates in the module slices below. Absence does not establish approval or lack of semantic overlap. |
| Shared integration records differ | Five archive divergences; current `.gitignore` matches the enhanced snapshot | Regenerate or reconcile inventory, locks and catalogue records from accepted source. |
| Legacy workforce app differs | 81 archive paths: 79 lack a same-relative-name Medical Job Planning destination and two destinations differ | Use the existing Medical Job Planning track for capability reconciliation. A directory rename is not established. |
| Archive mode metadata varies | v0.5 marks 4,100 files executable; updated exports often omit Unix mode metadata | Compare bytes and preserve current Git modes unless a specific change is reviewed. |

The [P0 source disposition ledger](source-dispositions.json) preserves those exact
path comparisons. [Source identities](source-manifest.json) distinguish fresh
checks from retained earlier evidence. Counts describe source content, not tested
behaviour, licensing clearance, native readiness or operational acceptance.

## Ordered implementation

| Slice | Work and owner | Exit condition |
| --- | --- | --- |
| P0 — this change | Register this supporting plan, evidence and exact public paths | Planning files reviewed and publication checks satisfied; no runtime import. |
| P1 — source reconciliation and verifier | Reconstruction/comparison implemented; owner/rights acceptance held | Every exception has exact identities and an explicit destination or hold. Independent review, candidate gates and receiving-main verification remain required. |
| P2 — standard core and catalogue | Existing [#304](https://github.com/edithatogo/careops/pull/304) and [#305](https://github.com/edithatogo/careops/pull/305) owners | Catalogue source reconciled with the existing SharePoint-native design and source migration plan. |
| P3 — bounded module source | Confirmed Metrics/Incidents, declaration, trainee, Workforce and reporting receiving lanes | Adjacent PR scope is consultation, not automatic ownership. Each slice needs provenance, meaningful tests and consistent registration. |
| P4 — Medical Job Planning and fatigue | Existing Medical Job Planning/Workforce authority owners | Original rights and semantics resolved; fatigue activation and provenance refusals demonstrated before admission. |
| P5 — optional adapters and verticals | Existing RIMS, N09 and module owners | Optional source contracts qualified independently; deferred acquisition remains explicit. |
| P6 — integration closeout | Existing suite coordinator and each affected owner | Each admitted slice has current-head checks, readback, rollback and truthful source/native status. |

P2–P5 can proceed independently where P1 has resolved the relevant source slice
and the actual receiving owner has accepted it.
Optional adapters do not become new gates for an independently usable core.
The [detailed plan](plan.md) records tasks, dependencies, intended changes and
acceptance evidence. The [specification](spec.md) defines the boundaries.

## Existing work remains authoritative

- [Suite delivery queue](../../suite-delivery.md) retains portfolio sequencing.
- Coordinator `6af804a0-2e6c-83ec-b207-9e72c38da276` /
  [#334](https://github.com/edithatogo/careops/pull/334) remains the sole shared
  integrator and retains its existing shared
  coordination and narrowly bounded inventory/privacy/CI repair; [#313](https://github.com/edithatogo/careops/pull/313)
  retains its engineering harness and execution-evidence work.
- [Catalogue](../ckan_catalogue_20261106/index.md),
  [Medical Job Planning](../medical_job_planning_20261113/index.md),
  [Registration assurance](../registration_assurance_20261113/index.md),
  [Decisions reporting](../decisions_clinical_hub_reporting_20261111/index.md)
  and existing module tracks retain implementation and native ownership.
- The standard-suite track is not present on this main baseline. Use the
  [pinned PR304 source migration plan](https://github.com/edithatogo/careops/blob/b9e15d751a8289a6d53f7d633dc35b089d3a073f/docs/source-migration-plan.md)
  until its owner integrates it; no duplicate local track is created here.

The P1 implementation adds evidence tooling and synthetic verifier tests, with
exact publication admissions. Runtime module imports, native deployment,
policy adoption and email capability remain outside this change. PR337's P0
scope is preserved. Its full-history security dependency is handed to PR334;
no shared fix is duplicated or gate weakened here.

## Navigation

- [Specification and ownership](spec.md)
- [Execution plan and acceptance criteria](plan.md)
- [Audit evidence and remaining gaps](evidence.md)
- [P1 owner handoff, prerequisites and bounded assignments](p1-handoff.md)
- [P1 exact-source and owner reconciliation](p1-reconciliation.json)
- [P1 evidence verifier](tools/verify_p1.py)
- [Independent synthetic verifier tests](tests/test_verify_p1.py)
- [Artifact identities and historical release pointers](source-manifest.json)
- [Retained P0 path-by-path dispositions](source-dispositions.json)
- [Track metadata](metadata.json)
