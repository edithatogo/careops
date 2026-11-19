# NSQHS bounded evidence snapshot

> Historical technical evidence: observations, test results, permissions and task-state language below refer to their dated checkpoints. Later owner-only technical results supersede earlier partial-status statements; current delivery status is recorded in the [accreditation plan](../conductor/tracks/ppg_accreditation_evidence_20261024/plan.md). Other-person testing belongs to the roadmap. These records do not establish current clinical authority or production acceptance. Exact original text and operational bindings are preserved in owner-local evidence.

The synthetic, non-personal `NSQHS-TECH-PILOT-20261025` case has a locally
validated snapshot manifest at
`OWNER_LOCAL_EVIDENCE` (manifest SHA-256
`a3f02d92eed6d86828caad47c3c34ccf75a9fbec1003f178432e4b1e490b7ad4`). The
validation receipt is stored beside it. The original export and validation
receipt remain private local evidence; the frozen manifest now also has a
byte-identical file copy in the versioned SharePoint recovery artifact library.
That native file copy is not itself an isolated restore receipt.

The manifest freezes the two selected NSQHS requirements, one cycle-free review
context, both evidence-version records (1.0 and 2.0), the two Proposed mappings
still on 1.0, and the two Unknown assessments. It retains the human-edited
assessment rationale and exact source locators. The evidence 1.0 bytes were
captured and hashed before its version change; version 2.0 bytes are retained.

On 26 October, read-only M365 CLI reads returned the current source and evidence
file metadata and bytes. Their identities, current version labels, ETags, lengths
and paths matched the saved records; the source file bytes matched SHA-256
`f9432f4b52e8465d36f4ec5ff9c7bbc849d98f2877df05b3f6a37b16784d0f97`, and the
evidence 2.0 bytes matched SHA-256
`b8d5ea151cdc1d1011b8680115a9a9c28919fbb7bfa00e4ecd234c1612d215f1`.

The saved list-row exports were captured after the evidence version change and
were included in the manifest. After the retained Queensland Health account was
renewed on 26 October, the exact five selected lists were read again through the
M365 CLI with page size one. The reads returned 1 context, 2 evidence versions,
2 mappings, 2 assessments and 2 requirements. Every stable-key set matched the
snapshot; all saved snapshot fields matched the fresh rows, mappings remained
Proposed on evidence version 1.0, and both assessments remained Unknown. The
private readback and validation receipts are in
`OWNER_LOCAL_EVIDENCE`; the readback
SHA-256 is `87d0ee397d14c5474dee59e490ae852e897aaed1dbdc254b8e4a4bd35cd263e0`.
The exact requirement-row read also confirmed current CLI access to the bound
requirements list. This refresh strengthens current-state reconciliation; it does
not constitute an isolated restore or alter any native row.

The initial historical-file request through `m365 spo file get` against its
returned `_vti_history` URL returned HTTP 404. A subsequent exact SharePoint
REST version `$value` request retrieved source version 1.0 and verified its
2,794,382-byte body against the pinned SHA-256; it was also restored as a
separate file in the isolated library. See [the historical version read](nsqhs-ac07-historical-source-version-20261026.md).
This selected-case manifest still does not represent complete native file
history for the source library. At the time of this selected-case snapshot,
the separate full requirement
corpus recovery remained open. That 533-node recovery was subsequently completed
and freshly read back; see [the isolated recovery evidence](nsqhs-native-access-isolated-recovery-20261025.md).
This snapshot still does not represent complete file history for every source
in the wider collection. Authenticated restricted-principal testing and full
native file-history recovery across the wider source library remain open.
AC-07's snapshot gate is qualified; AC-09 remains partial.

## Byte-preserving native manifest copy — 28 October 2026

The frozen `snapshot.json` was uploaded create-only to the existing
`PPG NSQHS Recovery Artifacts 20261025` library. Fresh M365 CLI metadata and a
download through `m365 spo file get --asFile` confirm file version 1.0, 20,278
bytes, and byte-for-byte equality with the local frozen export. The downloaded
file SHA-256 is `a44ef4f22d492f9b48cfec478f314a1bbbfb8537a9b206b9ffe630f6ab424cba`;
the embedded manifest digest was independently recomputed as
`a3f02d92eed6d86828caad47c3c34ccf75a9fbec1003f178432e4b1e490b7ad4`. Library
versioning remains enabled; the new file has no earlier native file version.
Existing artifacts were retained, the library still inherits site access, and
no permission or sign-off change was made. Exact identity and readback are in
private `OWNER_LOCAL_EVIDENCE`.

The copied manifest deliberately preserves its original
`nativeRecoveryQualified=false` value, which describes the point when the
snapshot was frozen. Separate later receipts qualify restoration of the
selected case and 533-node requirement corpus. A conditional attempt to add a
link on the unpublished pilot page was reconciled against a fresh read: page
ETag/version and canvas hash remained at the exact pre-send values, and the
link is absent. The page was not changed; do not replay that send journal.
Private reconciliation is in
`OWNER_LOCAL_EVIDENCE`.
The file copy does not recover the wider library's complete file history or
qualify authenticated restricted-principal access. AC-07 remains complete for
its selected case; AC-15 and AC-16 remain open.

The page-link outcome changed after that initial no-change reconciliation. Once
the SharePoint lock cleared, a separately journaled conditional update added
the snapshot file link to draft version 0.18. Native readback verified the
manifest digest, preserved at-freeze value, current metrics and all existing
links; the authenticated in-app browser rendered the link. The page remains
unpublished. See [the AC-15 recovery follow-up](accreditation-ac15-structured-recovery-20261027.md)
and the current readback under
`OWNER_LOCAL_EVIDENCE`.
