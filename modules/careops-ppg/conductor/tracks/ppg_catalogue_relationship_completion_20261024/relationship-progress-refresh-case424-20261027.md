# Case 424 relationship publication and replay — 27 October 2026

## Result

A single retained-evidence `references` candidate for case 424 was centrally
validated and published as `Proposed`. The source assessment is catalogue item
424, “Cardiovascular Implantable Electronic Devices - Implantation, Replacement
and Revision (CIED)” (source identifier
`CHHHS-Clin-Proc-Cardiac-998-V3-07/27`). The exact target is catalogue item 387,
“Antibiotic Prophylaxis in Surgery (ADULT)” (source identifier
`CHHHS-Clin-Proc-Infec-1210-V3-06/27`). Both endpoint identities were resolved
against the live catalogue and their retained PDF bytes, extracted text and
cited passages matched the case packet. The relationship key is
`09a1dacf511f2af782955648ff9c1691a543d123432fb07191594eb168a2051c`.

## Write and readback evidence

Immediately before publication, the central writer re-read exact list
preimages and requalified the existing relationship and assessment webhook
surfaces. The qualified relationship list had one first-party realtime
subscription, 11 event receivers, no list rules and two alerts targeting other
lists. The same scoped CLI inventory contained 65 accessible Power Automate
flows, with all available definitions read; no assessment-list automation
reference or relevant file trigger was found. The inventory is limited to the
accessible environment. No webhook, flow, alert, schedule or notification
setting was changed.

The guarded write added one relationship row and refreshed only the outgoing /
incoming counts and evidence-manifest membership projections on the two
incomplete endpoint assessments (items 424 and 387). It preserved both
assessment states, `AssessmentComplete=false`, and
`CurrentAuthorityVerified=false`. The native after-readback showed 41
relationship rows, one exact row for the new key, and both endpoint projection
after-images. The new row remains `Proposed`; clinical acceptance is unset.

A separate read-only replay at 05:40:38Z read the native relationship list and
both endpoint assessments again. It found the candidate key exactly once,
preserved all 40 rows present before this publication, matched the exact
relationship payload and assessment after-images, and sent zero mutations.
A separate full reconciliation at 05:41:16Z confirmed 987 catalogue rows,
987 assessment rows and 41 relationship rows, all unique identities, exact
relationship-list parity against the publication readback, zero count and
incomplete-manifest membership mismatches, and no unexpected assessment
business-field changes against the immediately prior full assessment snapshot.
All 41 rows are Proposed; no assessment has current-authority verification.

Local receipts and scripts are retained under
`.local/relationship-candidate-publish-20261027-r4/` (`result.json`,
`relationships-after.json`, `native-after-readback.json`, `replay-receipt.json`,
`full-reconciliation.json`, and their CLI scripts). The central publish reported
three native writes: one relationship create and two conditional assessment
projection merges.

## Limits

This is technical publication and membership evidence only. Case 424 remains
`Needs relationship review` and incomplete because other named leads have not
been resolved. No clinical applicability or authority finding is made. The
whole review population, pending-lead ledger, source/identity gaps, edition
holds, recovery drill and browser-rendered native-navigation proof remain
separate open gates.
