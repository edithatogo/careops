# Native relationship-count and manifest correction — 25 October 2026

## Result

A fresh CLI-backed read of the active native lists found ten incomplete assessment
rows whose incoming relationship count and manifest membership lagged the current
29-row relationship register. A reviewed, private correction updated only
`ExistingIncomingCount` and `EvidenceManifest.existingIncomingKeys` on those rows.
No assessment state, completion flag, source identity, source membership, authority
flag, outgoing count, relationship record or catalogue row was changed by this
increment.

The guarded writer made ten conditional ETag merges and read back every exact
after-image. All ten affected rows now retain native versions 1.0 and 2.0 with
version 3.0 added. A separate replay returned the same result with zero mutation
sends. The full after-read found that only the two reviewed business fields
changed on those ten assessment rows; the full catalogue and all 29 relationship
rows exactly matched their pre-read snapshots.

## Reconciled state and evidence

At 25 October 2026 07:09 UTC, the native lists contain 987 catalogue rows, 987
assessment rows and 29 Proposed relationships (17 `references`, 2 `governed_by`,
10 `depends_on`; zero Accepted). All 987 relationship endpoints resolve to
catalogue identities. Assessment coverage is 13 complete of 865 reviewable cases:
852 need relationship review, 100 need evidence, and 22 remain source/extraction
holds. Source membership is 985 active and 2 retained outside the source
snapshot. Current-authority verification remains false for all 987 records and
clinical acceptance remains unset.

Independent full-list reconciliation confirmed that every assessment's incoming
and outgoing counts match the current relationship register and that each
manifest’s relationship keys match native membership. Completed rows retain their
finding keys; their manifests were not rewritten. All other assessment fields,
including the existing human-completed row, remained unchanged. The existing
assessment-list effects qualification was rechecked by the writer before and
after the writes: one first-party subscription, 11 receivers, zero list rules
and two alerts targeting other lists. The accessible flow inventory was 77 flows
with 30 active flows inspected; this is not tenant-wide coverage. No flow,
schedule, notification or binding was changed.

A local lost-acknowledgement rehearsal against the exact ten-row transition
recovered each committed after-image with zero second sends. This was a local
simulation; no native failure was injected. The native zero-write replay is
reported separately. Private exact snapshots, ETags, effects qualification,
write intent, readback, replay, version history and recovery rehearsal are kept
under `.local/relationship-progress-refresh-20261025-r8/`.

## Remaining work

This increment does not assess the remaining corpus or close CR-03/04/05/08. The
852 relationship reviews, 100 evidence/identity gaps (81 unlocated originals,
17 identity conflicts and 2 outside-snapshot identities), 22 edition holds and
2,160 pending retrieval leads remain open. Leads are not evidence. The current
review plan limits further acquisition for the 81 unlocated originals and
requires existing retained metadata or a user-supplied decision to resolve the
identity and edition holds. Clinical acceptance and current authority remain
separate decisions and are not claimed here.
