# Central assessment completion — case 74 — 28 October 2026

## Decision and scope

The existing central writer completed assessment item 74 after a fresh exact-list
effects qualification and exact preimage comparison. The prepared assessment was
no-finding and preserves `CurrentAuthorityVerified=false`; this is technical
assessment completion, not current-authority verification or clinical acceptance.

## Write, readback and replay evidence

- Native target: `PPG Relationship Assessments`, list ID
  `PRIVATE-NATIVE-BINDING-0080`, item 74, document UID
  `PRIVATE-NATIVE-BINDING-0054`.
- The 12-field native preimage matched the prepared transition before the write.
- The existing guarded `complete-assessment-cli.mjs` writer sent one conditional
  update using expected ETag `"2"`; exact after-image readback observed ETag
  `"3"` and the keyed completion receipt.
- A separate same-key replay returned `replay=true`, `mutationSends=0`, and one
  read. The identical completion key is recorded in the private writer receipts.
- The operation-specific effects qualification SHA-256 was
  `c638b37783ff7051900c993558de738c6ee64ac174ab721475fd9a90ba0aaced`.
  It was scoped to the exact current list, service binding and recorded
  accessible automation scope, with email disallowed and no tenant-wide
  guarantee. Four additional active flows visible through the M365 CLI but
  absent from the PAC inventory were read individually and did not reference
  this list. This bounded check does not establish effects for inaccessible
  automation or all tenant resources.
- Receipts and transition are retained under the private local directory
  `.local/relationship-assessment-central-case74-20261028-r2/`.

## Whole-list reconciliation after publication

An independent exact-list GET at `2026-10-27T23:28:19.630Z` UTC found:

| Native list | Count | SHA-256 |
|---|---:|---|
| PPG Catalogue | 987 | `6f0df98e7ba70469009a4201befb6a1fbeb2f825d7f7542c7edd39870b5943d3` |
| PPG Relationship Assessments | 987 | `7d47d8016b5e87b965f924e3ca618ed434d306bbb2d1f7cc59c74a39ed7221c2` |
| PPG Document Relationships | 48 | `849c36b1fb5dfce17c8f94bcb55a81b9a215977c491cb21ccb7017906ae53293` |

Catalogue and assessment identities reconcile 987-to-987 with identical unique
UID membership. The projection audit found zero mismatches across all 987
assessment rows, counts and source membership. Current state is 11 complete
candidate assessments, 34 complete no-finding assessments, 820 needing
relationship review, 100 needing evidence, and 22 on source/extraction hold.
This leaves 820 of the 865 reviewable cohort incomplete. The 2,160 retrieval
leads remain a separate denominator. Two catalogue identities are outside the
active source snapshot. All 48 existing relationships remain Proposed.

## Limits and next work

The 100 evidence gaps and 22 edition holds remain unresolved. The R30 delegated
packet-readiness snapshots predate this publication and retain their own
historical counters; use current native state and refreshed partition evidence
for subsequent batches. Continue exact preimage/effects checks before each
existing writer call, then retain batch readback, zero-write replay, coverage,
recovery and operational-effect evidence as separate results. No schedule,
notification, relationship row, or clinical acceptance state was changed.

### Evidence files

- Private transition and writer receipts: `.local/relationship-assessment-central-case74-20261028-r2/`
- Independent exact-list snapshot: `.local/relationship-current-native-reconciliation-20261028-r33/`
- R32 projection audit reported zero mismatches; R33 repeated the exact list reads.
