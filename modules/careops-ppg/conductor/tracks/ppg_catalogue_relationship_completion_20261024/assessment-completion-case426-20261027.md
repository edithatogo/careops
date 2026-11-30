# Case 426 assessment completion and R25 reconciliation — 27 October 2026

## Assessment transition

The partition-02 full-text review packet for Elective Surgery urgency
categorisation procedure item 426 was centrally validated against the exact R24
source bytes/text, full-text sections, no-finding scope, zero current leads,
zero incoming/outgoing relationships, and the sealed 987-row catalogue and
assessment membership. The transition keeps `CurrentAuthorityVerified=false`,
clinical acceptance null, and counts/source membership unchanged. Its
completion key is `639de201b0f186b3f86a02e2026a372857f43f6eba2312f7dac78e6d6ed3451a`.

Before the write, a fresh effects qualification at 13:37:49Z found one active
SharePoint list subscription, 11 matching first-party event receivers for event
types 10001–10011, zero list rules, and two alerts targeting a different list.
The exact current socket matched the subscription ID, client state, endpoint,
and expiry. The current accessible Default-environment PAC inventory contained
65 parsed definitions (32 active), with zero assessment-list references and no
relevant non-manual triggers. The qualification is scoped to that accessible
environment and does not establish tenant-wide absence or downstream behavior
beyond the observed webhook. It reports `emailAllowed=false`; no schedule or
notification was enabled or changed.

The guarded existing CLI writer rechecked effects and read item 426 at ETag
`"2"`; all bound assessment identity, state, evidence-manifest, count and source
membership preimage fields matched. It sent one conditional mutation and read
back ETag `"3"`, with `Assessed with no finding`, complete true, authority false,
incoming/outgoing counts 0/0 and source count 1. Replaying the same completion
key returned `replay=true` with zero mutation sends. The exact receipts are in
`.local/relationship-assessment-central-case426-save-20261027-r1/`.

## Current native coverage

The post-write exact CLI snapshot at 13:39:44.734Z returned 987 catalogue rows,
987 assessment rows, and 48 unique Proposed relationship rows. Catalogue and
assessment UID sets remain equal at 987/987. Assessment states are 11 complete
with candidates, 28 complete with no finding, 826 needing relationship review,
100 needing evidence, and 22 on source/extraction hold. No current-authority
flag is true. The assessment list has 39 completed rows; the 865-case delegated
review denominator is not thereby complete.

The frozen 2,164-lead ledger replayed against this same R25 snapshot remains at
4 linked findings, 14 not-a-relationship, 1 preserved historical/native
conflict, and 2,145 pending. The pending split remains 2,047 retained-reviewable,
73 target-evidence holds, and 25 ambiguous targets. Fifty pending leads have
exact local review evidence; packet matches and held packets are overlapping
measures. This is accounting, not substantive lead closure.

Private evidence and exact hashes:

- Transition SHA-256: `6ddb74274a712307cb7c8b975e08eed06a5d3105dfa3f027d82635d35f387922`.
- Effects qualification SHA-256: `82103836184dc2ed95fa8cb724dc1a3d58c4b2318e2b64cbd4a66d384cd81048`.
- Save result SHA-256: `beddb0c9a4f35e7e755120450a9b6a14699fc7c0d782abf1830b0ead4abb346e`.
- Zero-write replay result SHA-256: `c1f6ae89dc7be2c7a4620b21ac2e57f3150bea247bb5ae4c91f8abe625a19387`.
- R25 snapshot summary SHA-256: `0220fcdbe1a5f34cb4ea77656f02a75ff085564784a7c71cd363897d91005ca7`.
- R25 lead-ledger replay summary is `.local/cr03-retrieval-leads-20261027-r25/qualification-summary.json`.

This closes one technical assessment transition only. Relationship coverage,
native-navigation proof, remaining reviewable cases, evidence/edition holds,
recovery, operational effects and clinical acceptance remain separate and open.
