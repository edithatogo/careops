# PPG repository gap assessment — 28 October 2026

## Visibility change

GitHub repository1430683001 (edithatogo/ppg-workbench) is verified private and archived. GitHub initially rejected visibility edits while archived; it was temporarily unarchived, changed to private, and immediately rearchived. Main remains e4a9b4059088e9444a0a9c6c05e7b2f9dc5b71b5. No code/history/settings beyond archive/visibility were changed. Prior public copies cannot be recalled by this change.

## Scope

Compare blob paths/hashes in archived remote main against canonical careops-ppg main2e02816ef4a62245c1b7bc135c19eb90532e721f. Separately compare committed local HEAD 34afb54b69010aa995464acd4099c69fc038bc40. Uncommitted/untracked work, other branches, runtime state and semantic equivalence are outside these counts. Both recursive remote trees reported truncated=false. Byte differences do not establish missing functionality: canonical code may contain adaptations or improvements.

| Comparison | Source files | Same path, identical bytes | Same path, different bytes | Path absent from canonical |
|---|---:|---:|---:|---:|
| Archived GitHub main | 1544 | 422 | 59 | 1063 |
| Local committed HEAD | 1968 | 404 | 112 | 1452 |

Canonical main contains558 blob files. No absent source-path blob was found unchanged under a different canonical path. Gitlinks/directories are excluded. A full semantic/function-level reconciliation is still needed.

## Archived publication: interpreting the gap

Of1063 absent paths,980 are documentation/Conductor records (627docs,353conductor),39 are solution files and22 are configuration files. Six absent scripts are repository-specific bootstrap/setup/publication utilities or the workflow-documentation compiler; three absent tests cover those retained facilities. The one absent tools path is a surveillance README. These absences are not evidence that1063 portable capabilities were missed.

All469 sourcePaths in the existing canonical consolidation manifest are present. That historical manifest accounts for1559 paths from its separately identified retained-working-source snapshot, rather than the1544 blob files in archived remote main. Preserve the distinct snapshots and counting scopes. Adapted or later-modified contents are not counted as identical.

Absent script paths:

- `scripts/bootstrap_conductor.py`
- `scripts/check_publication.py`
- `scripts/check_setup.py`
- `scripts/install_publication_hooks.py`
- `scripts/ppg_workflow_docs.py`
- `scripts/publish_github.py`

## Newer local work: candidate delivery backlog

Local committed HEAD has52 absent script/tool paths (36scripts,16tools) plus63 absent tests/fixtures. Another45 script/tool paths and42 tests differ. This includes repository-only infrastructure and work owned by other lanes; do not port all paths blindly or change their ownership. Most of the1452 absent paths are1255 documentation/Conductor records,39solution files and31configuration files.

Prioritise this lane: relationship-versioning journal/recovery/checkpoint code; publication admission and versioned-publication builders; multisource event context; ownership pagination/guards; and their fictional tests. Accreditation, catalogue relationship assessment, standards sourcing and case-workspace deltas remain separately owned.

## Recommended delivery

1. Preserve the newly private archived duplicate; do not push local mixed history to canonical source.
2. Use a clean clone at exact canonical main; classify every proposed lifecycle path as reusable code, fictional fixture, deployment evidence or historical record.
3. Diff adapted equivalents semantically, port only missing reviewed behavior and retain native qualification evidence privately.
4. Run current content/secret/history checks, targeted regressions and coherent package/recovery tests.
5. Deliver scoped PRs through exact-head checks, protected merge and merged-main readback. Prune only new delivery branches/worktrees.

Detailed machine-readable inventories remain private in `.local/repository-comparison-20261028/`: published-comparison.json, local-committed-comparison.json, both raw trees and the retained canonical disposition manifest. No new source PR was opened by this assessment.
