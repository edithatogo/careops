# CR-08 Full-population coverage reconciliation — 25 October 2026

## Decision

CR-08 has a current evidence reconciliation, but full-population acceptance is **not met**. Keep the track in progress. This report supersedes the 24 October dated reconciliation for current counts; it does not close the track, perform human applicability acceptance, or claim a fresh simultaneous full native read after the last two assessment saves.

The evidence view combines the full 987-row native snapshot from 25 October 05:14:17 UTC with exact after-images for two subsequent assessment saves (05:16:07 and 05:16:16 UTC). Their saved-field preimages match the full snapshot, the guarded transitions match the exact after-images, and replay receipts show no further writes. The 23-row relationship read at 05:15:45 UTC includes two new Proposed records and matches the 23-row post-publish snapshot. No native operation was performed for this reconciliation. Input paths and SHA-256 digests are recorded in private `.local/relationship-cr08-reconciliation-20261025-256f532d-a027-4f00-af0a-a6ed5c901b6c/inputs.json`.

## Reconciled population

| Measure | Current evidence |
| --- | ---: |
| Catalogue identities | 987 unique |
| Active source identities / retained outside source snapshot | 985 / 2 |
| Catalogue delta from frozen baseline | 0 added / 0 removed / 0 changed |
| Assessment records | 987 |
| Completed assessments | 9 (6 with candidates; 3 scoped no-finding) |
| Active cases incomplete | 976: 856 review-needed, 98 evidence-needed, 22 source/extraction holds |
| Retained outside active source snapshot and incomplete | 2 evidence-needed |
| Relationships | 23 Proposed / 0 Accepted; 13 references, 1 governed_by, 9 depends_on |
| Retrieval leads | 2,164 unique; 4 dispositioned; 2,160 pending |
| Current-authority verification / clinical acceptance | false / unset |

All 23 relationship endpoints resolve to catalogue identities and have edition assertions. Each of the nine substantive `depends_on` relationships has both endpoint evidence assertions (original and extracted-text SHA-256, locator, quotation, and source version). The two new assessment completions and their relationship proposals were saved by the existing qualified route with exact readback and duplicate-free replay receipts. These are Proposed annotations, not clinical acceptance.

Four incoming cached relationship counts are stale: catalogue rows 57 (stored 2, expected 3), 255 (2, 3), 378 (0, 2), and 686 (0, 1). Outgoing cached counts reconcile. The full current native record inventory is 987 assessments plus 23 relationships (1,010 records); previous recovery evidence predates the five relationships added since its 18-row baseline and the later assessment changes.

## Acceptance criteria

| Criterion | Verdict | Evidence and remaining requirement |
| --- | --- | --- |
| 1. Dated denominator and additions/removals | **Pass for identity accounting** | 987 unique identities, 985 active source rows and 2 retained outside; no catalogue delta from the frozen baseline. |
| 2. Full assessment coverage | **Fail** | 9 complete; 976 active identities remain incomplete and both retained outside identities remain evidence-needed. Full coverage requires zero unassessed or evidence-blocked identities. |
| 3. Typed, directional, edition-bound evidence | **Pass for saved relationships; overall assessment incomplete** | 23 endpoint-resolved Proposed rows; all 9 dependencies have evidence assertions on both endpoints. Remaining review and lead disposition are outstanding; no relationship is Accepted. |
| 4. Native web context and representative access | **Partial** | Prior CR-06 native presentation evidence covers representative shapes, and all current endpoints resolve locally. Five relationships were added after prior presentation qualification; no fresh browser rendering check was made for them or all 987 entries. |
| 5. Native persistence, parity, replay and recovery | **Partial** | The two newest assessment saves and two new relationships have exact readback/replay evidence. Four incoming cached counts are stale; no fresh full list read followed the final two saves; current end-to-end partial-failure/history recovery has not been repeated over the 1,010-row state. |
| 6. Isolated reconstruction from current export | **Partial** | Earlier CR-07 recovery evidence is valid for its dated 18-relationship baseline only. Re-export and reconstruct current 987 assessment plus 23 relationship rows, associations and histories in an isolated target. |
| 7. Separate technical, coverage, currency and human outcomes | **Pass as reporting separation** | Technical receipts, population coverage, current-source authority and human applicability are reported separately. Authority remains unverified and human acceptance remains unset. |

## Remaining CR-08 work

1. Resolve the four incoming-count cache mismatches through the assigned qualified writer, with current preimages, exact ETags, native readback and replay evidence; preserve any later human edits.
2. Obtain a new stable full native snapshot after that reconciliation and account for every assessment, relationship, source-membership and lead disposition against the 987-identity denominator and 2,164 unique leads.
3. Repeat native presentation checks for newly added relationship shapes and verify representative incoming/outgoing, unresolved, no-finding and review-pack cases using the authorised operator route.
4. Re-export and reconstruct the current 1,010-row records, evidence associations and retained histories in an isolated target; prove replay and recovery against current inputs.
5. Complete all 976 active incomplete assessments, the two retained outside-source evidence gaps, and the 2,160 pending lead dispositions; then refresh the denominator and acceptance matrix. Any still-unresolved source or identity case must remain explicitly accounted, not reported as full coverage.
6. Report current-source verification and human applicability acceptance separately. Do not infer either from Proposed records or technical qualification.

This is an accounting and acceptance audit only. It did not inspect policy contents, write native records, refresh authentication, operate another lane, change shared status files, or perform track closure. The repo-local runtime was verified as Python 3.15.1; no code changed, so no test suite was run.

## Superseding native reconciliation — 25 October 2026, 07:50 UTC

A later exact CLI read of the versioned native lists returned 987 catalogue
identities, 987 assessments and 29 relationships. It followed the 07:09
progress/count/manifest reconciliation and two additional assessment
publications (items 127 and 648), each with a current preimage, sealed reviewed
transition, conditional save, exact after-image, zero-write replay and retained
version history. Full-list comparison found only those two assessment rows
different from their immediate pre-save snapshot; catalogue and relationship
rows were exact. Count and relationship-manifest reconciliation across all 987
assessments returned zero differences. All 29 relationship endpoints resolve.

The updated state is 15 complete of 865 reviewable identities (850 Needs
relationship review, 10 Assessed with candidates, 5 Assessed with no finding),
100 Needs evidence, and 22 Source or extraction hold. Membership remains 985
active and 2 retained outside the source snapshot. All 29 relationships are
Proposed (17 references, 2 governed_by, 10 depends_on), with zero Accepted.
All current-authority flags are false; clinical acceptance is unset. All 865
reviewable identities are assigned exactly once across three disjoint agent
worklists; there are no missing IDs or identity mismatches. The earlier counts
of 9 completed, 23 relationships and four stale incoming-count caches in this
report are historical and superseded by the later native reconciliation and
07:09 correction evidence. Private snapshots, transitions, readbacks, replays,
history and recovery rehearsals are documented in the execution map and stored
under `.local/relationship-assessment-publication-20261025-r2/` through `...-r3/`.

CR-08 remains open: 850 reviewable assessments remain, alongside 100 evidence
gaps, 22 edition holds and 2,160 pending retrieval leads. Full current-source
authority, clinical/human applicability acceptance, renewed CR-06 navigation
coverage and isolated reconstruction from this 1,016-record state remain
unproven. Technical native completion evidence does not satisfy those gates.
