# Case 98 offline central assessment validation — 28 October 2026

The full-text review packet for item 98, **BRAVO Capsule Monitoring of
Oesophageal pH for Quantification of Acid Reflux**, passed the existing offline
completion compiler against retained R41. Its eight contiguous ranges cover all
17,979 subject-text characters; all four review dimensions, both generated
leads and both existing exact-edition Proposed relationships validate. Original
and extracted-text hashes for the subject and both endpoints match the packet.

The prepared transition is `a4351df96f831540f8903b68c724a990734d294fee1b4d24dfe25a42f35d3a42` for assessment key
`cr-assessment:4df1df5c13b1ce5af2e8cad865cd6eb915676637598640122e095a3a9f24e457`. It proposes `Assessed with candidates` and retains both
relationship rows as Proposed. `CurrentAuthorityVerified` stays false;
`clinicalAcceptance` is false; native writes are zero. Transition SHA-256:
`47795a7289b4003c05b36904e8f24f9bb340e200871f410df479d8c084ce027c`. Patch SHA-256: `1b207e2662e1509bc90868b3f7b39405aa603db01d2751d1fae9be3e1c11f4f7`. Detailed private
inputs and validation receipt are under
`.local/relationship-assessment-central-case98-validation-20261028-r1/`; the
review packet is under `.local/relationship-assessment-delegation-20261025/agent-01/case-98-review/`.

The reviewers found the target capture fields absent for catalogue items 108
and 109 in the retained 27 October R24 projection. The validated link therefore
binds exact retained editions only and does not establish an active Capture
association, current authority, or the wireless-Bravo operational scope of the
separate catheter/impedance procedure. The subject and targets were overdue in
R41. **At its original offline-validation checkpoint this was not yet a native assessment completion.** R41 is a retained snapshot
observed at `2026-10-28T03:52:06.805Z`. A fresh exact assessment preimage and effects
qualification, guarded conditional update, exact native readback and zero-write
replay were still required before counting it complete at that checkpoint. The existing Proposed links
and their history were not changed.

## R28 revalidation and conditional native completion


The retained full-text review for item 98 was originally validated against an
R41 catalogue/relationship projection. I preserved that original packet and
created a separate R28-rebased packet that changed only the relationship
projection digest. The 987-identity catalogue comparison was unchanged. R41 had
48 relationship rows; R28 had 54, with six additions, no removals or modifications,
and no added row touching the subject or its two cited endpoints. R28 preserved
both existing outgoing Proposed rows, IDs 35 and 36, with the same keys and
endpoints.

The Python 3.15 schema-v2 completion validator and the existing writer's
`validateTransition` both passed against the R28 assessment row, catalogue,
relationship projection, retained subject bytes/text, and exact endpoint source
pins. The transition classifies the reviewed scope as `Assessed with candidates`;
its validation keeps `CurrentAuthorityVerified=false` and `clinicalAcceptance=null`.
The retained sources were overdue at review time, and the endpoints' current
Capture association was not established. The two links remain Proposed; this
transition does not approve them.

## Conditional save, exact readback and replay

The exact assessment-list effects qualification at 09:25:23 UTC remained valid
through 10:25:23 UTC and was rechecked by the existing guarded writer. Its exact
native item read matched the transition preimage. One conditional merge updated
item 98. Exact after-image readback returned `Assessed with candidates`, complete,
`CurrentAuthorityVerified=false`, and ETag `"4"`. A separate same-key replay
returned `replay=true` and `mutationSends=0`.

| Evidence | Value |
| --- | --- |
| Completion key | `654f313110b91211625a461d44d76422e654b552cffa94c2e423957d6497770d` |
| Original review packet SHA-256 | `4cfdeae12a48d3c4669b10deacd61d7b81b577488aeb5f69c6242b5ff79f5bef` |
| R28-rebased packet SHA-256 | `a8264065124aadeda0f40806d146cccd2e62daf0615a1df5939ca519f7f0847f` |
| Validated transition SHA-256 | `9aba9742a6c3aa749c2acc2044e970d520063b637f40bfd2580e57ddce3d980f` |
| R28 relationship projection SHA-256 | `2dc95713520cfef96db61eda05068b3d7b4cb77f80e4bbbed0a33b535c8da0d2` |

The prior review, rebased packet, endpoint pins and central validation receipt
remain private under `.local/relationship-assessment-central-case98-r28-validation-20261028-r1/`.
The guarded save and exact native reads remain under
`.local/relationship-assessment-central-case98-r28-save-20261028-r1/` and
`.local/relationship-assessment-central-case98-r28-replay-20261028-r1/`.
The complete R48 assessment-list read is under
`.local/relationship-assessment-native-reconciliation-20261028-r48/`; its
summary SHA-256 is `63b758a0a8e86d0619a4d5e1a38d7f18772797d055983b543515a7c11167ed2f`.
The separate R47 relationship-list read returned 54 unique rows and preserved
item 98's two Proposed outgoing rows; it made no writes.

## Current assessment-list coverage

At `2026-10-28T09:44:17.715Z`, the exact assessment list contained 987 rows and
987 unique `DocumentUID`s: 16 `Assessed with candidates`, 38 `Assessed with no
finding`, 811 `Needs relationship review`, 100 `Needs evidence`, and 22 `Source
or extraction hold`. Thus 54 of the 865 reviewable cases are technically
assessed; 811 remain pending. This is assessment coverage only. The 2,160 pending
retrieval leads, relationship coverage, source gaps, recovery, and clinical
acceptance remain separate and open.
