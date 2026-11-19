# P6 shared-source reconciliation and integration safety

**19 November 2026 — bounded source/evidence implementation.** The original P6 work is *not* accepted or merged. The sole shared integrator remains CareOps coordinator `6af804a0-2e6c-83ec-b207-9e72c38da276` / [PR334](https://github.com/edithatogo/careops/pull/334). The eight existing recovered-work PRs and all module owners retain their boundaries. This P6 producer work does not change a maintained source, workflow, dependency lock, contract, native object, repository visibility or security control.

## What is implemented

- [`p6-observed-reconciliation.json`](p6-observed-reconciliation.json) records **all 35** accepted-P1 P6 *exceptions* (23 suite/shared and 12 maintained-module) and the actual inspected Git blobs/modes of receiving main, PR304, PR305, PR313, PR314 and PR334. Each original blob, SHA-256, mode and rights context remains pinned to the immutable P1 source record. All entries say **retain current and review**, with **zero** source-admission, native-qualification or merge claims. No private recovered file bytes are included.
- [`tools/p6_reconciliation.py`](tools/p6_reconciliation.py) implements a fail-closed **read-only** comparison that rejects missing or duplicate exceptions, changed source identity/rights/mode, dishonest retained-main status, incomplete owner snapshots, unrecognized optional claims, false acceptance flags and unsupported Git modes. The CLI binds to the SHA-256 of the **accepted P1 record**, `2c82e01fe45a9d020e0d42e8cc447e4a35ee423f0f7ac802e50c0e0fb8ae0a66`. It never executes Git, performs network calls, provisions anything or edits source.
- `audit_inventory_delta` checks a sorted, case-collision-free **exact additive** publication-inventory delta. It refuses deletions, wildcard/surplus paths and traversal. This is *structural*, not permission to publish or distribute material.
- `audit_ci_receipt` checks exactly the six required protected contexts, an exact candidate commit, completed/successful status and an actual positive executed-step count. Queued, skipped, failed, stale and **zero-step** jobs refuse. A clean syntactic check still returns `releaseAccepted=false`: independent human review, semantic approval, actual GitHub-authenticated runs, source rights, and receiving-main verification are separate.
- [`tests/test_p6_reconciliation.py`](tests/test_p6_reconciliation.py) has **48 test-first fictional positive/negative cases**; an additional RED pass exposed and fixed false-acceptances for rights flags, P1 digest and same-blob divergence, plus a boolean-vs-integer schema bypass. No skipped tests or private records.

The observed snapshot was **generated from freshly inspected GitHub trees**, not from the historical ZIP. It does not prove that those 35 original files may be imported, nor that all six owner branches are up to date at any later merge time. To requalify, re-read the live branch heads and regenerate a new snapshot; do not edit historical P1 identities to retroactively match.

## Exact six-ref comparison at the recorded checkpoint

| Source and inspected ref | P6 regular-file paths present | Historical source blobs exactly matching | Absent paths |
| --- | ---: | ---: | ---: |
| Receiving main `11f5b224fdd0263cc9ec7f27441231eb72674a24` | 30 | **0** | **5** |
| PR304 `3eb762e567162a7b9d005ef941d9bb6149d0674f` | 30 | 7 | 5 |
| PR305 `e652f61ecb5da2801ae06d72db9b66afa8ef9418` | 26 | 7 | 9 |
| PR313 `08abaf791fb21712ee538f086379d03f01a62db1` | 30 | 9 | 5 |
| PR314 `11ec87020f9963c0ca27e4b4b42a698df231a3f5` | 30 | 11 | 5 |
| PR334 `7d992709a89986e8285750361b9056cddd9ff86e` | 30 | **0** | **5** |

The five main-absent paths are three original `conductor/tracks/portfolio_expansion_20261115` planning files, `docs/medallion-architecture.md`, and `portfolio-scripts/checks/test_expansion_integration.py`. They are **unadmitted** archive candidates, not a list of files that should automatically be added. All 30 present receiving-main blobs differ from the archived source.

## P6 conflict handling — maintained source wins until qualified

| Source family | P6 decision and required owner action |
| --- | --- |
| Root `.github/workflows/privacy.yml`, `security.yml`, `validate.yml`, RIMS/Clinical Hub workflows | Retain current controls and PR334's historical-scanner correction. Historical blob equality on a different PR is not a security fix. Any shared CI change is coordinated by PR334/approved workflow owner and independently requalified at the combined head. |
| `PUBLIC_SOURCE_FILES.json`, `.gitignore`, `.careops/module.json` | **Never copy the recovered inventory or profile.** Once the exact source files are admitted, regenerate only their tracked-path entries, keep all existing entries/gitlinks and preserve disabled/optional module state. Exact additive validation, no wildcard or deletion. |
| `portfolio/repos.json`, `portfolio/delivery-catalog.json`, `portfolio/module-catalog.md`, Conductor navigation and README | Reconcile using the actually merged source and qualified module owners. Maintain truthful source-only versus native/operational statuses; don't activate an unadmitted Catalogue, Metrics, Fatigue, MJP or vertical from a plan. |
| PPG package locks and tests (six paths) | Keep maintained PPG package authorities and current dependency locks; historical PPG blobs on older owner branches are not upgrade/admission evidence. Recompute relevant requirements and tests under their own owner. |
| Workforce `.gitignore`, report pages and `source-lock.json` | Retain maintained Workforce BI authority and the more recent receiving-main lock. The legacy source-lock patch is historical evidence only; do not replay or overwrite a model/report lock independently of the exact accepted PBIP/TMDL/PBIR source. |
| Clinical Hub forum recovery docs (three paths) | Retain current H2/Clinical Hub owner, source versions and recovery decisions; archive text is not a revised approval or deployment receipt. |
| Five absent historical planning/test files | Review individual utility and rights. Add only genuinely necessary, newly reviewed source; never claim P6 is complete because archived names were restored. |

## Status of prerequisites from P2 through P5

- **P2** — [PR341](https://github.com/edithatogo/careops/pull/341) implements an isolated lossless `DatasetKind` candidate and locally tested oracle. Existing #304/#305 design owners still have to select the authoritative representation, reconcile maintained conceptual/physical contract, complete source rights and native M1.
- **P3** — [PR342](https://github.com/edithatogo/careops/pull/342) implements synthetic Metrics validation and binding drift checks. [Issue #343](https://github.com/edithatogo/careops/issues/343) lacks a named dictionary owner; 35 metrics' owner roles, bed-days denominator and consumer contracts are not qualified.
- **P4** — [PR344](https://github.com/edithatogo/careops/pull/344) implements an inert Fatigue negative harness and 96-path MJP source worksheet. Original MJP-002/MJP-005 rights, MJP owner selection and [Fatigue policy/privacy owner #345](https://github.com/edithatogo/careops/issues/345) remain unresolved.
- **P5** — [PR347](https://github.com/edithatogo/careops/pull/347) implements held-only source/gate/gold assurance. Seven optional tooling paths match PR314 byte-for-byte but need upstream rights/host review; reporter status concerns remain with #313; N09 owner and suppressed integer/null conflict remain [issue #348](https://github.com/edithatogo/careops/issues/348).

All **191 recovered-source exceptions** retain their original admission holds. The P2–P5 candidates are independent **siblings** stacked on PR340; do not interpret them as one already integrated source tree or grant rights by merging an inventory.

## Qualification and downstream P6 tasks

Executed locally with **Python 3.13.5**: `python -m unittest discover -s tests -p test_p6_reconciliation.py -v` → **48 passed / 0 skips**, and `python -m compileall` passed for the new tool and tests. Test-first RED captures initial absence and follow-up false acceptance. The required repository-local Python **3.15.1** is not available in this isolated working runtime, so this is **not** the required exact-runtime evidence. The standalone tests do not run the entire CareOps integration/coverage/security suite.

From a checkout with both evidence files admitted, a future owning lane can run:

```sh
python tools/p6_reconciliation.py --p1 p1-reconciliation.json --p6 p6-observed-reconciliation.json
```

The tool will refuse a different P1 file hash; it also refuses source mutation, status promotion and metadata changes. A green record-level check is not live GitHub identity authentication, full integration or source admission. Pin/check the exact repository Python and use the parent focused runner before submitting an acceptance receipt.

**REC-060:** no shared source/lock regeneration until the actual admitted P2–P5 slices exist. **REC-061:** 3.15.1 and appropriate full integration/coverage required. **REC-062:** six exact-head required hosted checks, with actual steps executed. New private-repo Actions runs previously returned failures with **zero executed steps**; no runner/billing bypass. **REC-063:** the sole coordinator obtains independent reviews, handles conflict-free protected integration and reads back receiving `main` and derived source locks. **REC-064:** close each path with a documented accepted/superseded/rejected/held disposition and truthful native/operational status; do not mark the overall track complete while admissions remain unresolved.

**No merge, activation, change of rights, owner delegation, native access, quota/billing modification or operational approval is asserted by this increment.**
