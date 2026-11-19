# Case 814 assessment publication and replay — 27 October 2026

Assessment item 814 is `Secondary Post- Partum Haemorrhage`, UID
`PRIVATE-NATIVE-BINDING-0023`, source ID
`CBH-CoC-WPP-IWHU-2.12a-V7-02/29`. Central validation used a fresh exact
assessment preimage, the unique active catalogue row, current capture 4062 and
native file bytes, all 987 catalogue identities and all 45 relationship rows.
The captured PDF and extracted text matched the pinned SHA-256 values. Both
current generated catalogue matcher leads were checked against their exact text
passages and dispositions: they matched the NSQHS Standard 8 label in the source,
not the distinct local deterioration procedure. Therapeutic Guidelines, RCOG
Guideline 52, and NSQHS Standards 4 and 6 are references to external guidance or
standards; they were not retrieved or treated as local PPG endpoints. This is a
technical relationship assessment, not a postpartum haemorrhage clinical review.

## Native write and replay

The exact assessment-list webhook effects were rechecked by the guarded writer
against the qualification recorded at 11:28:28 UTC. The bound list had one stable
subscription, 11 event receivers, no rules and two alerts targeting other lists.
The accessible PAC inventory contained 65 parsed definitions (32 active), with
no assessment-list references or relevant non-manual trigger in scope. This is
not tenant-wide coverage. Email remained disallowed.

The conditional write read the exact preimage at ETag `"2"`, sent one merge, and
read the complete after-image at ETag `"3"`. It changed only assessment state,
completion flag and evidence manifest; current authority remained false, and
identity, membership and count fields were preserved. A separate replay found
the same completion key
`5daa77900f9eb62ac90da34e11e65b9dc2c096fa3c8620dfaccc8cbaea930a46` and sent zero
mutations. No relationship row was created or changed.

Private review, live preimage, native capture bytes, normalized transition,
effects qualification, write receipts and replay receipt are under
`.local/relationship-assessment-central-case814-20261027-r1/`. Exact list reads
are under `.local/relationship-current-native-reconciliation-20261027-r12/`.
Between the immediate pre-write case 813 snapshot and the post-write full read,
only assessment 814 changed; catalogue and relationship row digests remained
stable.

## Coverage after publication

The exact SharePoint read at 11:31:58 UTC returned 987 catalogue rows, 987
assessment rows and 45 unique Proposed relationships. Membership is complete
(987/987), and no authority flag is true. There are 33 complete assessments
(10 with candidates, 23 scoped no-finding), 832 needing relationship review,
100 needing evidence and 22 source or extraction holds. This completes 33 of the
865 reviewable cases. All 2,160 retrieval leads, 100 text/identity gaps and 22
edition holds remain open. Native replay/recovery and clinical acceptance remain
separate; no clinical acceptance, failure injection or rollback is claimed.
