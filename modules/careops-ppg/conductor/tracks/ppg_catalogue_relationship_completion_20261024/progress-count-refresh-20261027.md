# Assessment progress count refresh — 27 October 2026

Following the five-row relationship publication in
[the batch handoff](relationship-publish-20261027-batch-r2.md), a fresh native
read reconciled 987 catalogue rows, 987 assessment rows and 36 relationship rows.
All 987 catalogue identities have exactly one assessment membership; there are no
added, removed or duplicate assessment keys. The 36 relationship keys are unique
and all remain `Proposed`.

Thirteen incomplete assessment rows had stale incoming/outgoing counts and
relationship-key lists in `EvidenceManifest` after seven relationship rows had
been added since the prior progress projection. The central writer updated only
`ExistingOutgoingCount`, `ExistingIncomingCount` and the two relationship-key
arrays within `EvidenceManifest` on those rows. It validated the exact list
webhook effects, then read each current item, checked its full saved preimage and
ETag, and used a conditional merge. Every row preserved its assessment state,
completion flag, authority flag, source membership, source records and all other
human-edited fields. All thirteen versioned rows advanced from version 2.0 to
3.0; prior list versioning remained enabled.

Full native after-readback and separate read-only replay verified all thirteen
patches, the unchanged 987-row assessment denominator, and 36 relationships. All
incoming/outgoing counts now reconcile to the relationship register; all
incomplete assessment manifests' relationship-key arrays match it. Replay made
zero merges, recovery reconciliation made zero mutation sends, and source
membership is unchanged. State counts remain 30 complete (10 with candidates, 20
scoped no-finding), 835 needing relationship review, 100 needing evidence and 22
on source/extraction hold. Current-authority verified remains 0 and clinical
acceptance remains unset. The 2,160 pending retrieval leads, 100 text/identity
gaps, 22 edition holds and remaining 835 review cases stay open.

The assessment-list effects were requalified at 04:56 UTC after the alert-target
set changed. The live subscription, 11 receivers, zero list rules and socket
binding matched; both alerts still target a different list. Fresh CLI inspection
parsed 65 accessible cloud-flow definitions: 33 were Published, none referenced
the assessment list, and no file/event triggers were present. The existing
relationship-list on-demand flow remained Published and manual. Two unrelated
flow states had changed since the preceding inventory and were left untouched.
The flow read is limited to the currently accessible CLI inventory, not the
whole tenant. No schedules or notifications were enabled.

Exact private readback, intent, per-row effects checks and recovery evidence are
under `.local/relationship-current-native-reconciliation-20261027-r1/`. This
reconciliation refreshes the native projection only; it does not substantively
complete any assessment or establish clinical acceptance.
