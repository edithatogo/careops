# Assessment completion — item 190 — 28 October 2026

## Review and central validation

Item 190 (`Nicotine`, UID `PRIVATE-NATIVE-BINDING-0143`) was reviewed
from retained capture 3603: original SHA-256
`0bc35b76fa229d8d23df0a1db5440309dfaf7832f412772c7435ca52879075b5`; extracted
text SHA-256 `ea549ff32b02e3ebcf5a37339a730f4a06a6dea926f321105d2e60a55d48839d`.
The seven printed pages and full text were reviewed across references, operative
dependencies, governance/handoffs and contradictions. The cited smoking
cessation pathway is an ieMR form/workflow or external Queensland Health
material, not a PPG catalogue endpoint. Current literal lead count and exact
subject relationship count are zero. The source prints an expiry date of
28 August 2026; this review does not establish current authority or clinical
acceptance.

Partition 01 supplied an evidence packet and the existing batch CLI prepared it
with no native writes. The central writer independently re-prepared the same
packet against the R36 exact Catalogue, Relationship and item 190 Assessment
preimage. It produced one prepared row, 986 pending, zero blocked, and the same
sealed checkpoint `bea5f6beee3cab9c4de71f1383b751777435675aa51e617b3fd19aea6c0dc7e3`.
The central transition SHA-256 is
`f020abe97a6ce5241a04921bcbc9e25546d50bd66fe44dfd5f10d0c00a0986b2`.

## Native save, exact readback and replay

The existing guarded `complete-assessment-cli.mjs` requalified the assessment
list effects and exact item preimage before one conditional merge. Native readback
matched the transition: item 190 is `Assessed with no finding`, complete, with
`CurrentAuthorityVerified=false`; its version advanced from 2.0 to 3.0. The
completion key is `024cb5cc7e301e270bdb1df0a4ec9db0326bd6541f713435440cf12210b972c6`.
A separate replay of the same transition returned `replay=true` and zero
mutation sends.

Independent exact-list readback R37 returned 987 Catalogue rows, 987 Assessment
rows and 48 Relationship rows. Catalogue, Relationship and unique-UID membership
remain unchanged from R36; 987 Catalogue-to-Assessment UIDs still match exactly.
Item 190 is the only changed Assessment row. Coverage is 47 complete of 865
reviewable cases: 12 with candidates, 35 no-finding and 818 still needing
relationship review; 100 need evidence and 22 remain on source/extraction hold.
All 48 relationships remain Proposed. The separate 2,160 retrieval leads remain
pending. This case adds no relationship row. Clinical applicability and current
authority remain unaccepted.

Private central evidence is under
`.local/relationship-assessment-central-case190-r1/`; independent full-list
readback is under `.local/relationship-current-native-reconciliation-20261028-r37/`.
