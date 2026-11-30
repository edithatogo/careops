# Native progress after the first two completion saves — R50

At 11:19:20 UTC, the retained M365 CLI SDK binding re-read the exact Catalogue,
Assessment and Document Relationships lists. The read made zero native writes.

| List | Rows / unique keys | SHA-256 |
|---|---:|---|
| PPG Catalogue | 987 / 987 DocumentUIDs | `6f0df98e7ba70469009a4201befb6a1fbeb2f825d7f7542c7edd39870b5943d3` |
| PPG Relationship Assessments | 987 / 987 DocumentUIDs | `8a69093afc8d3b5ce0e4c2d3bd2d2cfee11438c1010133c6c4a27622f993b7b0` |
| PPG Document Relationships | 54 / 54 RelationshipKeys | `2bd9e9e4d00eebdf016c4f5a1f3e1e85993a0454fa84505fa4cbb0b767562c3c` |

Catalogue and assessment UID membership remains equal and unique at 987/987;
source membership is 985 active and two retained outside the active snapshot.
The state count is 17 complete with candidates, 39 complete with no finding,
809 needing relationship review, 100 needing evidence and 22 on source or
extraction hold. All 54 relationship rows are Proposed. Current authority is
false on all assessment rows. The read-only R50 audit found zero relationship
count/manifest-key mismatches and zero source-count/manifest mismatches.

Items 302 and 48 now have separate exact native after-readback and duplicate-free
replay receipts. These two technical completions preserve clinical acceptance
as unset. There are 56 completed technical assessments in the 865-case
reviewable cohort; 809 still need relationship assessment. The separate 2,160
pending leads, 100 text/identity gaps, and 22 edition holds remain open. Exact
private rows, metadata and projection receipts are retained under
`.local/relationship-current-native-reconciliation-20261028-r50/`.
