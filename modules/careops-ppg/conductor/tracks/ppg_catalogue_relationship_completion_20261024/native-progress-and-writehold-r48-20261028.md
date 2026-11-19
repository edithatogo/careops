# Native progress and assessment effects — R48, 28 October 2026

At 11:12:29 UTC, the retained M365 CLI SDK binding performed exact-list GETs
for Catalogue, Relationship Assessments, and Document Relationships. The read
made zero native writes. Local receipts and full rows are retained privately at
`.local/relationship-current-native-reconciliation-20261028-r48/`.

| List | Rows / unique keys | SHA-256 |
|---|---:|---|
| PPG Catalogue | 987 / 987 DocumentUIDs | `6f0df98e7ba70469009a4201befb6a1fbeb2f825d7f7542c7edd39870b5943d3` |
| PPG Relationship Assessments | 987 / 987 DocumentUIDs | `9c8d17a35fe46fe300c9f8b2961d65a75532db9a3cae606eccd0c7d8f0a32957` |
| PPG Document Relationships | 54 / 54 RelationshipKeys | `2bd9e9e4d00eebdf016c4f5a1f3e1e85993a0454fa84505fa4cbb0b767562c3c` |

Catalogue and assessment UID memberships are equal and unique (987/987);
source membership is 985 active and two retained outside the active snapshot.
Assessment states are 16 complete with candidates, 38 complete with no finding,
811 needing relationship review, 100 needing evidence, and 22 on source or
extraction hold. All 54 relationship rows are Proposed. Current authority is
false for all assessment rows. The read-only R48 projection audit found zero
relationship count or manifest-key mismatches; a separate source-count check
found zero differences between `SourceCount` and the evidence-manifest source
entries. No corrective native merge was needed. Historical and human-edited
rows were preserved.

A fresh exact assessment-effects check at 11:08:43 UTC qualified the existing
assessment-list subscription/socket state and observed accessible PAC flow
inventory (65 definitions, 32 active; no assessment-list references or
non-manual triggers). The existing effects digest remained
`3c11d66c7b7416b566e1f15836b0579e746c304d36869b7f4591a014f532e6bb`; email
was disallowed and no subscription, rule, alert, flow or assessment row was
changed. The qualification expires at 12:08:43 UTC and is limited to the exact
list and accessible environment. The guarded writer must repeat its own effects
and exact preimage checks before any approved conditional merge.
