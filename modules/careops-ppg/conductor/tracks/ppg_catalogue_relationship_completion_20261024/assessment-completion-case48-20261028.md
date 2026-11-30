# Assessment completion — item 48 — 28 October 2026

## Conditional save and replay

The centrally validated retained-edition transition was rechecked against the
exact R49 item preimage and current assessment-list effects. Item 48 had one
existing Proposed relationship, which remains unchanged. The conditional
assessment update retained `CurrentAuthorityVerified=false` and clinical
acceptance unset; it did not create, edit or delete a relationship.

The guarded CLI made one conditional merge at ETag `"3"`. Native readback
confirmed the transition to `Assessed with candidates`, complete, with the
existing relationship key retained in the evidence manifest. The separate
replay returned the same completion key with `replay=true` and zero mutation
sends. Requestor scope and source currency remain limitations.

R50's exact-list read at 11:19:20 UTC returned 987 Catalogue rows, 987
Assessment rows and 54 unique Proposed relationship rows, with exact 987/987
UID membership. Counts are 17 complete with candidates, 39 complete with no
finding, 809 needing relationship review, 100 needing evidence and 22 on source
or extraction hold. The read-only audit found zero relationship count/manifest
mismatches, zero source-count/manifest mismatches and zero current-authority
flags. This is technical assessment completion, not clinical acceptance or
current-authority verification.

Private save/readback/replay evidence is in
`.local/relationship-assessment-central-case48-save-20261028-r49/`; the R50
full-list snapshot and audits are in
`.local/relationship-current-native-reconciliation-20261028-r50/`.
