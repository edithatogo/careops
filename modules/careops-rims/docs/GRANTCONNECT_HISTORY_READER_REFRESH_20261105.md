# GrantConnect history reader refresh — 5 November 2026

The existing reader was refreshed from the fully reconciled historical register.
One transactional request processed only GrantConnectAwardHistory,
GrantConnectClosedHistory and GrantConnectAwardOpportunity. Native status is
Completed, from 08:08:37 to 08:11:05 UTC. No refresh was resubmitted.

| Population | Before | Refreshed | Exact coverage |
|---|---:|---:|:---:|
| Award versions | 220,124 | 369,349 | ✓ |
| Closed opportunities | 1,072 | 1,072 | ✓ |
| Historical award-version/opportunity pairs | 100,888 | 144,237 | ✓ |
| Total | 322,084 | 514,658 | ✓ |

All 514,658 records match the [reconciled retained bundle](GRANTCONNECT_FULL_RECONCILIATION_20261105.md)
by exact HistoryKey membership and selected Title, GAID, GOID and EvidenceHash
values. Each population has distinct nonblank keys. Missing, unexpected,
duplicate and changed records are rejected by the comparison. The preceding
register reconciliation independently hashed native SourceEvidence; the reader
exposes its matching evidence hash, rather than the raw evidence payload.
This is complete coverage of the selected retained generation, not a claim of
every historical record ever published by the provider.

## Preserved state and rendered output

All exported model-definition parts match their preimage. The existing report's
metadata and model binding match exactly, as does the refresh schedule.
Protected publication, project-link, candidate, discovery, activity and grants
counts remain equal to their pre-refresh values. The three existing history
visuals render records and evidence hashes without data errors in the Codex
internal browser, in the author's default view.

Award-version counts are not distinct-grant or monetary totals. Historical source
pairs remain separate from confirmed project relationships and business totals.
The existing page layout and conditional partial-import warning are preserved;
the snapshot verified here is now complete for the reconciled retained bundle.
No report publication, source-list edit, flow change, schedule change, sharing
change, subscription or business send occurred. RMD-05 remains pending for
1 December.

## Receipt continuity

Preflight corrected the personal report endpoint after the group endpoint
returned GroupNotAccessible; this was a route mismatch, not an authentication
renewal or broader permission change. The refresh was submitted once with
transactional commit and zero automatic retries. A later status-read connection
failure was reconciled through its retained handle, proving Completed.
Read-only coverage/export interruptions reused captured successful responses
and completed the outstanding reads; the refresh was never replayed.

Acceptance, preimages, request intent/handle, terminal refresh status, exact
record comparisons, protected counts, schedule comparison, report metadata and
model-definition readback remain in ignored private storage:
`<workspace>/rims-grantconnect-reconciliation-20261105/private/ops/grantconnect-reader-refresh-20261105/`.
The existing full source bundle is retained beside those receipts. No native
operation remains in flight. Sole-integrator source promotion and the remaining
original ACL, historical-removal and broader-restoration gates are unchanged.
