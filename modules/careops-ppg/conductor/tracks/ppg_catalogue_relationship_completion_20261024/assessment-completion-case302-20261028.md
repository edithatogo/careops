# Assessment completion — item 302 — 28 October 2026

## Conditional save and replay

The centrally validated no-finding transition was checked against the exact R48
native assessment row. The row was incomplete (`Needs relationship review`),
active, source count 1, and had no incident relationship rows. The retained
source and complete extracted text were hash-verified; candidate references had
no unique exact local endpoint, so no relationship was proposed. The transition
preserved `CurrentAuthorityVerified=false` and left clinical acceptance unset.

At 11:16:45 UTC the existing guarded CLI rechecked the assessment-list effects
qualification and current item preimage, then made one conditional merge at ETag
`"2"`. Native readback at ETag `"3"` confirmed `Assessed with no finding`,
`AssessmentComplete=true`, and the completion manifest carrying the reviewed
source pins and completion key. The replay at 11:16 UTC returned the same key
with `replay=true` and zero mutation sends. The item title, source membership,
source count, and existing relationship rows were preserved.

The post-save R49 full-list read at 11:17:08 UTC returned 987 Catalogue rows,
987 Assessment rows and 54 unique Proposed relationship rows, with 987/987 UID
membership. Counts are 16 complete with candidates, 39 complete with no finding,
810 needing relationship review, 100 needing evidence and 22 on source or
extraction hold. The R49 audit found zero relationship count/manifest-key
mismatches, zero source-count/manifest mismatches and zero rows with current
authority verified. This is one technical assessment completion; it is not
clinical acceptance or current-authority verification.

Private save/readback/replay receipts are in
`.local/relationship-assessment-central-case302-save-20261028-r48/`; the exact
post-write list snapshot and audit are in
`.local/relationship-current-native-reconciliation-20261028-r49/`.
