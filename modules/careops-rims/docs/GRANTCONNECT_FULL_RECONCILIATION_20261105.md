# GrantConnect full retained-source reconciliation — 5 November 2026

The selected ready-register reconciliation is accepted. The existing comparator
completed successfully against the full retained source bundle and all three
native historical lists, rather than relying on terminal run status or counts.

| Retained population | Exact native records reconciled | Result |
|---|---:|---|
| Award versions | 369,349 | PASS |
| Closed opportunities | 1,072 | PASS |
| Historical identifier pairs | 144,237 | PASS |
| Total | 514,658 | PASS |

All 518 source shards named in the recovered import manifest were downloaded
from the retained SharePoint archive. Each passed its content-addressed filename
hash and manifest row-count checks before native comparison. No provider was
reacquired and no import was restarted.

The unchanged `scripts/grantconnect_history_verify.py` compared exact HistoryKey
membership and Title, GAID, GOID and EvidenceHash fields, and independently
hashed each native SourceEvidence value. It rejects duplicate/unexpected/changed
keys, missing expected keys, differing fields, changed source evidence and
incomplete native paging. All checks passed; native comparison exited zero.
The receipt completed at 07:58 UTC on 5 November.

## Evidence and storage recovery

The prior terminal import receipt and full recovered manifest were reused.
The PortableSSD filled during archive recovery. Only this operation's private
files were preserved onto the internal disk; one incomplete shard is retained
separately. Already verified shards were reused. No unrelated files were deleted.

Final acceptance, complete source bundle, comparator identity/hash, bounded
native responses and first-failure log are retained under
`<workspace>/rims-grantconnect-reconciliation-20261105/private/ops/grantconnect-full-reconciliation-20261105/`.
That explicitly CLI-created detached no-checkout worktree is retained solely for
private evidence. It is not app-managed and does not own source integration.
Source changes remain in the existing flow-conductor worktree; main promotion
remains with the sole integrator. No operation remains in flight.

## Scope retained

This accepts the selected historical ready-register population against its
retained source generation. It does not establish completeness of all provider
history beyond that bundle, actual original connector ACL denial, historical
removal/recoverability or broader platform restoration.

Historical source pairs are not confirmed project links or dashboard business
totals. The previously partial history-reader snapshot was not refreshed or
relabeled. No list records, models, reports, flows, schedules, recipients or
sharing settings were changed. RMD-05 remains pending for 1 December.

The completed ready-register row is removed from the
[remaining-work tables](../conductor/remaining-flow-work-20261105.md), which now
retain 23 primary flows and 11 additional components. Other G5 exits remain open.

## Subsequent existing-reader refresh

[The later reader refresh](GRANTCONNECT_HISTORY_READER_REFRESH_20261105.md) is accepted with full retained-generation coverage and preserved protected counts/bindings/schedule. It supersedes the earlier partial-reader boundary above; original historical-removal and broader-restoration gates remain open.
