# Conditional assessment completions — items 84 and 87 — 28 October 2026

## Review decisions

The central writer applied the independently validated schema-v2 transitions for
items 84 and 87. Both transitions record `Assessed with no finding` within their
reviewed scope, `AssessmentComplete=true`, and `CurrentAuthorityVerified=false`.
Item 84 retains the source register/cover review-date discrepancy in its evidence;
this write does not resolve that source chronology or establish authority. Item
87's reviewed approval chronology was compatible. Neither item received clinical
acceptance.

## Conditional save, readback and replay

The retained assessment-list binding was requalified at 09:25:23 UTC for the
exact `PPG Relationship Assessments` list and accessible Default-environment
automation inventory. Qualification expiry was 10:25:23 UTC; no email,
subscription change, or flow change was allowed. The existing guarded assessment
CLI rechecked list effects before each mutation and read the exact item preimage.
Each preimage matched the validated transition, so each item received one
conditional merge. Exact native readback matched the full transition after-image
at ETag `"3"`. A separate same-key replay for each transition returned
`replay=true` and `mutationSends=0`.

| Item | Completion key | Transition SHA-256 | Save and replay |
| --- | --- | --- | --- |
| 84 | `b67681fb17813e8876ac7b3205e6ba5773bcbd6ddcca75a52a5f75cba9159281` | `d8865a3d52a7d7b041c07266dc71adaf66751f02339dbceef097bff3de5cdbac` | One conditional update; exact after-image; same-key replay sent zero mutations. |
| 87 | `64241c591b38e7e7cad75ee136e3731ee89241ddad02b01279cffcba89e724b6` | `67e5a9ac514061222e7a4e1cf72553dff7be614ec91762ebef103472755d6c2f` | One conditional update; exact after-image; same-key replay sent zero mutations. |

The source packets, offline validation receipts, conditional transitions, writer
journals, and exact native reads remain private under
`.local/relationship-assessment-central-case84-r42-20261028-r1/`,
`.local/relationship-assessment-central-case84-r42-20261028-save-r1/`, and
`.local/relationship-assessment-central-case84-r42-20261028-replay-r1/`, with the
corresponding `case87` directories.

## Exact assessment-list reconciliation

A full read of the exact assessment list at `2026-10-28T09:33:11.624Z` returned
987 rows, 987 unique item IDs, and 987 unique `DocumentUID`s. States were 15
`Assessed with candidates`, 38 `Assessed with no finding`, 812 `Needs relationship
review`, 100 `Needs evidence`, and 22 `Source or extraction hold`. Items 84 and
87 read back complete with one source each, active-snapshot membership, and zero
outgoing/incoming relationship counts. The full private read and summary are
under `.local/relationship-assessment-native-reconciliation-20261028-r46/`;
the summary SHA-256 is
`9972d59abb07ad174e7289d2f0ad360b5ee1feadc9b2c038ec7ad327ff838495`.

This read reconciles the assessment list only. The relationship list has not been
re-read or qualified for publication as part of this batch. The 228 centrally
checked R42 review packets remain separate from native completion; full
relationship coverage, 2,160 pending leads, source/edition gaps, recovery, and
clinical acceptance are still open.
