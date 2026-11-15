# Recovered source integration plan

**Status: plan prepared; source admission and implementation pending.**
This supporting recovery track records the work requested on 15 November 2026.
It supplies evidence and bounded implementation tasks to the existing suite
coordinator and module owners. It does not replace their plans or priorities.

## Integration decision

Continue from the maintained public CareOps `main` history. Admit useful recovered
source in small, owner-reviewed changes after comparing it with current code.
Keep archive identities and disposition records as provenance; retain the raw
archives and their independent history outside the public repository.

The baseline for this plan is
[`11f5b224fdd0263cc9ec7f27441231eb72674a24`](https://github.com/edithatogo/careops/commit/11f5b224fdd0263cc9ec7f27441231eb72674a24),
with 248 reachable commits. The previously audited archive chain has a separate
snapshot root and 25 commits through v0.7.1. Its `master` stops at v0.7.0, while
the v0.7.1 tag identifies the later tip. These histories do not provide a basis
for an unrelated-history merge, wholesale replacement or historical backdating.

## What the recovered files resolve

All 20 supplied file instances were received and audited across the recovery
session, representing 16 distinct artifacts. File intake is complete for that
supplied set. Full original development history, external gitlink objects and
native acceptance evidence remain separate questions.

The current pass freshly compared the v0.5.0 ZIP and both distinct updated
snapshots with the pinned main tree using repository-local Python 3.15.1.
Later v0.6/v0.7/v0.7.1 findings remain explicitly attributed to the earlier audit
until those retained inputs are available for a fresh comparison.

| Finding | Evidence | Integration consequence |
| --- | --- | --- |
| Updated-only paths already match main | 373 of 394 have identical path and Git blob | Retain the maintained files; no restoration change is needed. |
| Remaining updated-only paths | 19 developer skill/reference files and one bootstrap script absent; one native-adapter plan differs | Review tooling separately and reconcile the existing adapter plan with its owner. |
| v0.5-only expansion paths | All 38 absent from main, with no identical blobs elsewhere | Review as source candidates in the module slices below. Absence does not establish approval or lack of semantic overlap. |
| Shared integration records differ | Five archive divergences; current `.gitignore` matches the enhanced snapshot | Regenerate or reconcile inventory, locks and catalogue records from accepted source. |
| Legacy workforce app differs | 81 archive paths: 79 lack a same-relative-name Medical Job Planning destination and two destinations differ | Use the existing Medical Job Planning track for capability reconciliation. A directory rename is not established. |
| Archive mode metadata varies | v0.5 marks 4,100 files executable; updated exports often omit Unix mode metadata | Compare bytes and preserve current Git modes unless a specific change is reviewed. |

The [source disposition ledger](source-dispositions.json) enumerates the exact
path comparisons. [Source identities](source-manifest.json) distinguish fresh
checks from retained earlier evidence. Counts describe source content, not tested
behaviour, licensing clearance, native readiness or operational acceptance.

## Ordered implementation

| Slice | Work and owner | Exit condition |
| --- | --- | --- |
| P0 — this change | Register this supporting plan, evidence and exact public paths | Planning files reviewed and publication checks satisfied; no runtime import. |
| P1 — complete source reconciliation | Recovery work supports the existing suite coordinator | Latest archive tip rechecked; every post-baseline change and every exception has a named destination or documented deferral. |
| P2 — standard core and catalogue | Existing [#304](https://github.com/edithatogo/careops/pull/304) and [#305](https://github.com/edithatogo/careops/pull/305) owners | Catalogue source reconciled with the existing SharePoint-native design and source migration plan. |
| P3 — bounded module source | Metrics/Incidents, registration, trainee, Workforce and Decisions owners | Separate coherent changes have provenance, meaningful contract tests and consistent registration. |
| P4 — Medical Job Planning and fatigue | Existing Medical Job Planning/Workforce authority owners | Original rights and semantics resolved; fatigue activation and provenance refusals demonstrated before admission. |
| P5 — optional adapters and verticals | Existing RIMS, N09 and module owners | Optional source contracts qualified independently; deferred acquisition remains explicit. |
| P6 — integration closeout | Existing suite coordinator and each affected owner | Each admitted slice has current-head checks, readback, rollback and truthful source/native status. |

P2–P5 can proceed independently where P1 has resolved the relevant source slice.
Optional adapters do not become new gates for an independently usable core.
The [detailed plan](plan.md) records tasks, dependencies, intended changes and
acceptance evidence. The [specification](spec.md) defines the boundaries.

## Existing work remains authoritative

- [Suite delivery queue](../../suite-delivery.md) retains portfolio sequencing.
- [#334](https://github.com/edithatogo/careops/pull/334) retains its existing shared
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

This planning change adds no runtime source, module activation, native deployment,
policy adoption or email capability. Implementation completion will be recorded
only against the specific accepted changes and their evidence.

## Navigation

- [Specification and ownership](spec.md)
- [Execution plan and acceptance criteria](plan.md)
- [Audit evidence and remaining gaps](evidence.md)
- [Artifact identities and historical release pointers](source-manifest.json)
- [Path-by-path source dispositions](source-dispositions.json)
- [Track metadata](metadata.json)
