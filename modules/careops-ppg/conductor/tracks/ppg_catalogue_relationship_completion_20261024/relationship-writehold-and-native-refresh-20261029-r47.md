# Assessment write-hold and native refresh — 29 October 2026, R47/R55

## Exact assessment-list effects

The retained VS Code Power Platform extension PAC 2.14.1 profile was the active
Queensland Health profile. An explicit read of the saved Default environment
succeeded. The exact environment's bounded `list-cloud-flows --json` read
returned 65 definitions; all 65 parsed. At 00:26:26 UTC, 33 were published,
48 had Request triggers and 17 had Recurrence triggers. No other trigger type
was present. No definition referenced the exact Relationship Assessments list.
This covers the accessible Default environment only, not every tenant
environment.

The retained exact-list effects validator re-read the assessment list at
00:27:22 UTC and returned `qualified=true`. It observed one active first-party
subscription, 11 event receivers, zero list rules and two alerts targeting
other lists. The subscription/socket binding passed the existing validator.
This qualification expires at 01:27:22 UTC and is limited to the exact list,
saved SharePoint binding and accessible flow inventory. The read made zero
native writes and changed no subscription, receiver, rule, alert, flow,
schedule or notification. Email remains disallowed. Private evidence is under
`.local/relationship-writehold-current-20261029-r47/`; raw endpoint data stays
private.

## R55 exact native state and projections

The retained M365 CLI SDK and guarded SharePoint adapter read the exact
Catalogue, Assessment and Document Relationships lists at 00:28:06 UTC.
Metadata item counts matched each full-list read; all three lists have
versioning enabled. Their SHA-256 hashes match R54 exactly, so no native row
changed between the two snapshots:

| List | Rows / unique keys | SHA-256 |
|---|---:|---|
| Catalogue | 987 / 987 DocumentUIDs | `6f0df98e7ba70469009a4201befb6a1fbeb2f825d7f7542c7edd39870b5943d3` |
| Assessments | 987 / 987 DocumentUIDs | `8a69093afc8d3b5ce0e4c2d3bd2d2cfee11438c1010133c6c4a27622f993b7b0` |
| Document Relationships | 54 / 54 RelationshipKeys | `2bd9e9e4d00eebdf016c4f5a1f3e1e85993a0454fa84505fa4cbb0b767562c3c` |

Catalogue and assessment membership is exact at 987/987. The 00:28:19 UTC
projection audit found zero relationship-count, manifest-key or membership
mismatches, zero completed rows missing completion evidence, zero malformed or
missing evidence-manifest source arrays, zero `SourceCount` versus manifest
source-count mismatches and zero `CurrentAuthorityVerified` rows. Therefore
the reviewed state, count, evidence-manifest and membership correction set is
empty; applying no row update preserves all human edits and history.

Assessment state is 17 complete with candidates, 39 complete with no finding,
809 needing relationship review, 100 needing evidence and 22 on source or
extraction hold. Thus 56 of 865 reviewable assessments are technically
complete. The relationship list has 54 Proposed and zero Accepted rows.
Clinical acceptance remains unset.

The last native pending-lead derivation remains 2,134 from unchanged R53/R54
assessment rows; it was not independently regenerated in R55. The frozen
retrieval denominator is 2,164 IDs, all locally accounted for as 2,146 exact
passage reviews plus 18 prior consistent dispositions. The historical 2,160
overlay is not the current denominator. The 100 text/identity gaps and 22
edition holds remain unresolved.

## Publication boundary

No assessment transition or relationship publication was submitted in this
refresh. The fresh effects qualification clears only the effects component of
the write hold. Any later batch still needs centrally validated packets,
fresh exact row preimages and an immediate repeat of the effects check through
the existing conditional writer, followed by exact native after-image
readback, separate zero-write replay and recovery evidence. Keep those results
separate from full coverage, pending-lead resolution and clinical acceptance.

Private exact snapshots and the read-only projection audit are under
`.local/relationship-current-native-reconciliation-20261029-r55/`. No source
text, raw policy content or native endpoint was added to this report.
