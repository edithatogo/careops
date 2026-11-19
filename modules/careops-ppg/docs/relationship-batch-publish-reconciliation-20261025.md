# Relationship batch publish and recovery reconciliation — 25 October 2026

## Incremental publish — 02:52 UTC, item 929

The previously blocked Frusemide packet was completed only after its two existing exact-edition Proposed links were checked against fresh native relationship membership, pinned subject/endpoint bytes and full extracted endpoint text. Its cardiac-monitoring link remains an explicit reference; no monitoring requirement is inferred. The subject’s named “Clinical and Related Waste Guideline” was resolved by agency/title to the public Queensland DETSI policy registry entry ESR/2015/1571. The PPG does not identify the cited edition, and this external document is not a local catalogue endpoint; no third relationship was created.

A fresh schema-v2 checkpoint prepared one of 987 identities (986 pending, none blocked, zero native writes); a repeated preparation was byte-identical. Exact assessment-list effects qualification passed for the recorded accessible scope. The existing completion writer performed one conditional merge for item 929, read back the exact after-image, and a separate replay returned `replay: true` with zero mutation sends. Independent reread found 987 catalogue rows, 987 assessments and 19 relationships. Item 929 is `Assessed with candidates`, complete, with current authority false; version 3.0 matches the full transition and versions 1.0 and 2.0 remain. The other 986 assessment rows, all catalogue rows and all 19 relationships are unchanged. Local lost-acknowledgement simulation resumed from the exact transition after-image with no second send and no native calls.

Current coverage: 861 Needs relationship review, 100 Needs evidence, 22 Source or extraction hold, 2 Assessed with candidates and 2 Assessed with no finding. Four of 865 reviewable cases are complete; 861 remain. Evidence gaps remain 81 unlocated originals, 17 identity conflicts and 2 identities outside the active-source snapshot. All 22 edition holds and 2,160 leads remain pending. Relationship membership is 19 Proposed, 0 Accepted. No clinical acceptance or current-authority verification is claimed.

Private exact receipts and checkpoint: `.local/relationship-assessment-frusemide-20261025-r1/`; native after-snapshot and version history: `.local/relationship-assessment-status-20261025-frusemide-post/`.

## Incremental publish — 02:34 UTC, item 228

A corrected fresh run preserved the earlier failed writer receipts. The exact versioned relationship list was requalified after the failed attempt; readback confirmed there were 18 prior rows, no PPD key, and no field-schema change. The guarded existing writer created one `references` record for the exact retained PPD and Immunisation Medication Management editions. Native readback shows one matching `Proposed` row, all 18 prior rows unchanged, 19 total relationships and zero Accepted relationships. The writer's post-create replay check recorded zero duplicate creates.

A full-source review packet and schema-v2 checkpoint were then prepared against all 987 catalogue identities using the 19-row relationship snapshot (1 prepared, 986 pending, 0 blocked; preparation made no native writes). The fresh effects qualification for the exact assessment list passed for one subscription, eleven receivers, zero rules and two alerts in the bounded accessible scope. The existing completion CLI performed one conditional merge for assessment item 228 and read back the exact after-image. A separate replay returned `replay: true`, one read and zero mutation sends. The assessment is `Assessed with candidates`, complete, and still has `CurrentAuthorityVerified: false`.

Independent native reread returned 987 catalogue rows, 987 assessment rows and 19 relationship rows. Item 228 is version 3.0 with versions 1.0 and 2.0 retained; the full transition after-image matches. The other 986 assessment rows and all 987 catalogue rows match their pre-save snapshots; each of the 18 earlier relationship rows is unchanged. A local lost-acknowledgement simulation against this exact transition resumed by reading the persisted after-image with no second send (zero native writes in the simulation).

Current coverage is 862 Needs relationship review, 100 Needs evidence, 22 Source or extraction hold, 1 Assessed with candidates and 2 Assessed with no finding. Three of 865 reviewable cases are complete; 862 remain. The 100 evidence gaps remain 81 unlocated originals, 17 identity conflicts and 2 identities outside the active-source snapshot. All 22 edition holds and 2,160 retrieval leads remain open/pending. The new link and review concern retained editions only: the PPD record has unresolved signature/date and currency assertions. No current-authority verification, clinical acceptance, or relationship acceptance is claimed.

Exact private proposal, before/after snapshots, native receipts, qualification, checkpoint and recovery simulation: `.local/relationship-proposal-ppd-20261025-r3/`; independent post-save full snapshots and native version history: `.local/relationship-assessment-status-20261025-ppd-post/`.


## Incremental batch — 02:12 UTC

A fresh sealed schema-v2 checkpoint covered all 987 catalogue identities with 1 prepared subject, 986 pending and 0 blocked; it made no native writes. The prepared subject was assessment item PRIVATE-NATIVE-ROW-0002, `PRIVATE-NATIVE-BINDING-0146`, with a scoped retained-edition no-finding result. Its packet records the catalogue/register date assertion mismatch (printed 05/26 versus register 05/28), no named PPG dependency in the retained text, and the generic cardiac-monitor passage as unresolved uncertainty. No clinical acceptance or current-authority verification is claimed.

The fresh exact-list effects qualification passed for the observed first-party list-realtime subscription and bounded accessible automation inventory. The native save performed one conditional merge, then returned an exact full after-image readback (`updated: true`, one mutation send). A separate save-mode replay returned `replay: true`, one read and zero mutation sends.

Independent native recovery comparison found assessment item PRIVATE-NATIVE-ROW-0002 at version 3.0, with versions 1.0 and 2.0 retained. Version 2.0 matches the exact saved preimage; version 3.0 matches the full transition business after-image. All non-target assessment rows matched the pre-save snapshot, and the full 987-row catalogue and 18-row relationship inventory matched their pre-save snapshots. A separate local lost-acknowledgement rehearsal against this exact transition resumed by reading the committed after-image with no second send; this simulation is not represented as a native failure event.

Coverage at 02:12 UTC (prior reconciliation): 987 catalogue rows, 987 assessments and 18 Proposed relationships; 863 Needs relationship review, 100 Needs evidence, 22 Source or extraction hold and 2 Assessed with no finding. Of 865 reviewable identities, 2 are complete and 863 remain. Evidence gaps remain 81 unlocated originals, 17 identity conflicts and 2 identities outside the active-source snapshot. All 22 edition holds and 2,160 retrieval leads remain unresolved/pending. The 18 existing relationships were unchanged.

Private checkpoint and exact receipts: `.local/relationship-assessment-batch-20261025-ed554/`; fresh before/after snapshots and native version history: `.local/relationship-assessment-status-20261025-0210/` and `.local/relationship-assessment-status-20261025-0212/`.

## Previous reconciliation — 25 October 2026, 01:40 UTC

## Native publish result

No additional completed assessment batch was eligible for publication in this pass.
The three selected cases in `.local/relationship-assessment-batch-20261025-00ec0f2c/`
remain blocked on endpoint, identity or edition evidence. Their batch replay is
identical, but preparation does not make them complete.

The only completed assessment is the scoped Adenosine intracoronary no-finding
assessment for `PRIVATE-NATIVE-BINDING-0111` (native item PRIVATE-NATIVE-ROW-0005). Its prior
native save used one conditional merge and exact after-image readback. Its native
replay receipt records `replay: true`, one read and zero mutation sends. A fresh
full-list read on 25 October 2026 at 01:40 UTC confirms the row still matches the
saved transition after-image and preserves `CurrentAuthorityVerified: false`.
The current completion CLI refuses the historical schema-version-1 transition
before making a native request; no retry or compatibility conversion was made.

The current realtime effects check passed for the exact assessment list and
reported `mutationSends: 0`, `itemWrites: 0`. Qualification expires at
2026-10-25 02:15:45 UTC and is limited to the exact list, binding and recorded
accessible automation scope.

## Coverage and recovery

Fresh native reads returned 987 catalogue rows, 987 assessment rows and 18
relationship rows. All current assessment business fields match the final
readback from the reviewed progress refresh. State counts are:

| State | Count |
|---|---:|
| Needs relationship review | 864 |
| Needs evidence | 100 |
| Source or extraction hold | 22 |
| Assessed with no finding | 1 |

The 100 evidence gaps remain 81 originals not located, 17 identity conflicts and
2 identities outside the active source snapshot. The 22 edition holds remain
unresolved. Retrieval coverage still has 2,160 pending leads. These are open
assessment/source-work items, not completed or accepted relationships.

The previously unexplained 494-row delta and subsequent updates now reconcile
exactly with the reviewed progress projection: all 987 current assessment
business-field rows match its final readback, including its preserved human row.
The projection's separate replay readback records zero assessment merges and
retains the human evidence manifest.
Catalogue, relationship and source-workbook pins also match the latest full read.
No relationship or annotation was added or changed in this pass.

Private exact readback and the fresh effects receipt are in
`.local/assessment-batch-publish-20261025-0140/`. The earlier save/replay receipts
and reviewed projection receipts remain in their original private folders.
Clinical acceptance and current-authority verification remain unset.
