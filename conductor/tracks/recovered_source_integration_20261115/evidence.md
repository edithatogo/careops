# Audit evidence and remaining gaps

This is a sanitized source audit record dated 15 November 2026. It contains
artifact identities, source paths and review findings. Raw artifacts, operational
evidence and private recovery history remain outside this repository.

## Fresh comparison baseline

| Property | Observed value |
| --- | --- |
| Repository | `edithatogo/careops` |
| Main commit | `11f5b224fdd0263cc9ec7f27441231eb72674a24` |
| Main tree | `88943cf0cc0a4db6f74f28b341d456ed8e2cb6a1` |
| Main ancestry | 248 reachable commits; sole root `1de5cfbbc089a6914166dede4ae73fd5c6491fb2` |
| Main recursive entries | 4,445 blobs and three gitlinks |
| Fresh archive comparison | v0.5.0 ZIP, earlier updated ZIP and enhanced updated ZIP |
| Fresh comparison runtime | Repository-local Python 3.15.1 |

Archive CRC, normalized paths, declared inventories and exact Git blob identities
were checked. This does not execute application code or prove behavioural
equivalence, rights clearance, native delivery or operational outcomes.

| Source | Regular files | Same path and bytes on main | Same path, different bytes | Other absent paths | Legacy workforce paths requiring reconciliation |
| --- | ---: | ---: | ---: | ---: | ---: |
| v0.5.0 | 4,138 | 3,946 | 50 | 61 | 81 |
| Earlier updated | 4,492 | 4,321 | 49 | 42 | 80 |
| Enhanced updated | 4,494 | 4,320 | 50 | 43 | 81 |

The legacy column includes absent tentative destinations and two differing
same-relative-name destinations. It does not assert semantic equivalence or an
established rename. All non-identical source/main comparisons are in the ledger.

### Archive-to-archive exceptions

v0.5 and the enhanced updated snapshot share 4,095 identical files, five differing
files, 38 v0.5-only paths and 394 updated-only paths. All 38 v0.5-only paths are
absent from main. Of the 394 updated-only paths, 373 exactly match main, 20 are
absent optional developer tooling files and one existing N09 plan differs.

The five shared divergences are `.gitignore`, `PUBLIC_SOURCE_FILES.json`,
`modules/careops-workforce/source-lock.json`, `portfolio/delivery-catalog.json`
and `portfolio/module-catalog.md`. Main's ignore file already equals the enhanced
snapshot; the remaining shared records require reconciliation with accepted
source and current owners.

The enhanced updated variant adds `docs/medallion-architecture.md` and a legacy
workforce receipt Markdown file. Five shared files also change: the RIMS platform
workflow, public inventory, legacy workforce ignore/JSON receipt files and
Workforce source lock. Later receipt timestamps and runtime labels are not fresh
test execution. Four supplied enhanced ZIP copies are byte-identical.

## Retained earlier audit evidence

The earlier recovery audit reconstructed the same 25-commit, single-root archive
chain through two independent bundle routes and passed strict Git object checks.
The root is a snapshot, not the beginning of the original project history.
The v0.7.1 tag peels to `b356e39f1b7e290d938b6b7c5c2ccb80010d4048`;
`master` stops at v0.7.0. The reported root-to-tip delta is 73 paths across
24 post-root commits. Release/tag identities are retained in the manifest.

The v0.6/v0.7/v0.7.1 ZIPs passed CRC and release-tree path parity in that earlier
audit. Twenty-eight PowerShell files differed only by ZIP CRLF versus Git LF;
other bytes and recorded release modes matched. Those inputs are not part of
this pass's fresh main comparison. REC-010–012 explicitly recheck them.

The newly recovered v0.5 bundle has the expected incremental prerequisite and
tag/source identity. Its pack and contained object structure were inspected;
full prerequisite connectivity was not re-executed from that standalone file
in the current pass. Earlier complete-chain results remain attributed to the
earlier reconstruction.

Standalone workforce releases establish recoverable source progression and
manifest identities. Historical 89/131/155 test totals and native-false receipts
do not demonstrate current Python 3.15 or native qualification. The current
Medical Job Planning provenance explicitly retains partial clean-room source
and original-source rights decisions.

## Remaining gaps and how the plan handles them

| Gap or contradiction | Disposition |
| --- | --- |
| Original pre-snapshot development history | Preserve as an acknowledged historical gap; do not fabricate commits or import private history. |
| External gitlink objects absent from the ZIPs/bundles | Resolve required public pinned source through its current owner; preserve independent repositories and terms. |
| Later release bytes not freshly compared here; three ZIP SHA-256 values not retained | REC-010–012 rehydrate, hash and compare before dependent source imports. |
| Five expansion modules reportedly absent from authoritative `portfolio/repos.json` despite catalogue entries | Verify against the reconstructed latest source; reconcile accepted registrations atomically in REC-060. |
| Catalogue README/planned status versus existing source; inconsistent 145/153/152 test and 31/35 metric counts in prior artifacts | Derive status and counts from accepted source plus fresh test evidence; preserve historical receipts without using them as current truth. |
| Fatigue activation accepts missing status and synthetic labels do not establish provenance in prior inspected source | REC-042–043 confirm, repair and demonstrate negative refusal before admitting that source. |
| Optional Trove/Graph and operational vertical acquisition deferred | REC-050–052 preserve explicit optional scope; source contracts do not imply collectors or native enforcement. |
| Medical Job Planning capability/rights/native gaps | Existing track and MJP-005 govern; no automatic legacy-directory rename or full archive admission. |

## Inspected active owner references

These are the inspected heads, not approvals or promises about future status.

| PR | Inspected head | Scope retained |
| --- | --- | --- |
| [#304](https://github.com/edithatogo/careops/pull/304) | `b9e15d751a8289a6d53f7d633dc35b089d3a073f` | Standard core, catalogue bootstrap and migration |
| [#305](https://github.com/edithatogo/careops/pull/305) | `e652f61ecb5da2801ae06d72db9b66afa8ef9418` | Catalogue design and implementation |
| [#313](https://github.com/edithatogo/careops/pull/313) | `08abaf791fb21712ee538f086379d03f01a62db1` | Engineering frontier and execution evidence |
| [#334](https://github.com/edithatogo/careops/pull/334) | `ddc934eb29b3cf345e05326151752dcf798e6bf0` | Existing shared coordination and bounded privacy/CI integration |

Check-run metadata at inspection showed all six required contexts successful
for #334, while #304/#305/#313 had failures. This is metadata inspection, not a
fresh review of all job logs or authorization to merge those changes. Recheck
current heads and branch rules before any integration decision.

## P0 validation record

The publication PR records the exact planning commit and executed checks. Source
comparison results above are separate from planning-file validation. No runtime
module tests, native calls or deployment acceptance are claimed by this record.
