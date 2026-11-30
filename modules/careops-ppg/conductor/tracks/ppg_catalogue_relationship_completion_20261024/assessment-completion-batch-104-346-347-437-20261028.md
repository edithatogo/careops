# Assessment completion batch 104, 346, 347 and 437 — 28 October 2026

## Central validation and publication

Four reviewer-prepared no-finding packets passed central offline validation
against retained source bytes/text and exact native assessment/catalogue/
relationship preimages. Item 104 was rebuilt against R27; items 346, 347 and
437 were rebuilt against R28. All four transitions retained active source
membership, source count 1, incoming/outgoing counts 0/0,
`CurrentAuthorityVerified=false`, and clinical acceptance null. Their case
reviews account for the source pages, literal leads, named references, and
current relationship scope recorded in the private transition manifests. These
are scoped technical assessment completions, not currency, compliance,
clinical applicability or clinical acceptance decisions.

The fresh webhook check first observed the existing subscription expired while
its socket had a later expiry and mismatched endpoint. A subsequent exact read
returned the same subscription identity with subscription/socket expiry and
endpoint matching. No subscription, alert, rule, schedule or flow was changed
in this work. The qualified 22:18:10Z effect snapshot recorded 11 matching
SharePoint event receivers, zero list rules, two alerts on a separate list,
and 65 parsed flow definitions (32 active) in the accessible Default
environment, with no assessment-list references or relevant non-manual
triggers. The qualification is limited to that environment and observed
first-party webhook; it is not tenant-wide or a claim about unobserved
downstream systems.

The guarded CLI writer rechecked the effects and each exact row preimage before
one conditional mutation per item. All four exact after-state reads passed. A
replay of each completion key returned `replay=true` with zero mutation sends.
No relationship row or catalogue row changed.

| Item | Completion key | Central transition SHA-256 | Save result SHA-256 | Replay result SHA-256 |
|---:|---|---|---|---|
| 104 | `98754d78cd91e970b184cb480983bbb9cb3102000bfd95a6e4d3102dbd621401` | `625a190cd3e562e657f351d169f19d6013fa5f4af76eed6edc252d5de051f1a2` | `6b1deda03655bddeadd0ab15ebac2c6697773146e33d9842b58ab94a667f6856` | `84be08851f7410bec0d63574213030ce84eb70f9c75a1285d1661e51602283a6` |
| 346 | `b627788b115f648fabe39d7f7fc81852b2414e935a6ea92ceac379954be2d12f` | `55ee841169b980e974d3e2b388ee22728e282313784669e97b7e0a5462364095` | `7eac1cf4c53d5f7fed9bd4346b738c751ac8c641727fddfdabe4969816c40523` | `10b398f097977a7adf0db65c92a30b35e91e3c1654333410031fc86ffe68e4df` |
| 347 | `ae55df9b3a2eb32cbe8eb1684f095f171c2097c62b888bf9c10642702e830faa` | `c9ba6e286859262ce827077a0738c22867396d7819d80f54bc28eb5236f8782c` | `67b6a9c550eced45e7e6326968394b1c117edc1d9a7eb64fbf055f926b51a164` | `ccfb073afdf738515ce880d8ad473022570c0c139287c816ec2d0441af74402b` |
| 437 | `e0bbdf3233252a514cfb132bdee030f8ac9abb066ee3e6825bcdbb34037b94d2` | `9d6e01e2797efa2584619cc350218610a8c7e1aa3618b7eafa9478d124047882` | `8cf56b5fd4a5b99190816b9a5d20d3f67bc95001b17e797598d40f8525f53da8` | `d70c23a92817d8f65b3e619938165d5126af960c47502d2c15f7d64afe3d6d9d` |

Private case-104 receipts are under
`.local/relationship-assessment-central-case104-validation-20261028-r1/` and
`.local/relationship-assessment-central-case104-save-20261028-r1/`. The other
three central transitions are under
`.local/relationship-assessment-central-batch346-347-437-validation-20261028-r1/`;
save, readback and replay receipts are under
`.local/relationship-assessment-central-batch346-347-437-save-20261028-r1/`.
The current effects qualification is under
`.local/relationship-writehold-current-20261028-r14/`.

## Post-write reconciliation

The R29 exact-list snapshot at 22:20:42.988Z returned 987 catalogue rows, 987
assessment rows and 48 unique Proposed relationship rows. Catalogue and
assessment UID sets remain equal at 987/987; no authority flag is true.
Assessment totals are 44 complete (11 with candidates, 33 with no finding), 821
needing relationship review, 100 needing evidence and 22 on source/extraction
hold. The 865 reviewable cohort therefore remains in progress. The separate
2,164-row lead replay remains 4 linked, 14 not-a-relationship, one preserved
historical/native conflict and 2,145 pending (2,047 retained-reviewable, 73
target-evidence holds and 25 ambiguous targets). No new lead disposition was
invented by these no-finding assessments.

The R29 native snapshot summary SHA-256 is
`d264d6fa3e84bc06ee3d1bf287035994022ad7df0a7927f8059fd520163d89b5`; the
R29 lead replay summary SHA-256 is
`533990cfae39ba0a002cd1441186519ffbafedf59da8f597e7b836434af3c137`. These
completions close four assessment rows only. Relationship publication,
navigation, the remaining assessments and leads, the 100 evidence gaps, 22
edition holds, recovery and clinical acceptance remain separate and open.
