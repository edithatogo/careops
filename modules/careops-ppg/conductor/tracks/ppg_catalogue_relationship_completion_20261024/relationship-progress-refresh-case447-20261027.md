# Case 447 relationship publication and replay — 27 October 2026

## Result

The central writer published one retained-evidence `references` row from case
447, “Clinical Bedside Handover in the Special Care Nursery”, pointing to
catalogue item 396, “Clinical Handover ”. The source endpoint is item 447 / UID `PRIVATE-NATIVE-BINDING-0057`, active identifier
`CHHHS-Clin-Proc-SCN-1028-V3-09/27`. The intended target row is item 396 / UID
`PRIVATE-NATIVE-BINDING-0027`, active identifier
`CHHHS-Clin-Proc-CHHHS-737-V4.1-06/27`. Retained source/target PDF hashes,
extracted-text hashes and cited passages matched the isolated case packet, but
the target capture identity did not match that active edition.
The initial central preflight relied on a candidate packet that repeated the
active target source identifier. A subsequent live SharePoint read at
05:46:17Z fetched the exact capture list items and files, checked stable file
metadata and byte hashes, and extracted the printed document-number lines. It
proved that capture 3756 contains source identifier
`CHHHS-Clin-Proc-CHHHS-737-V3.1-06/27` (printed version 4.0, version conflict),
while active catalogue item 396 is V4.1. Capture 3726 contains
`CHHHS-POL-Clin-Exec-53-V3-05/27` (printed 3.0) while active item 355 is V2.
Thus both case 447 target candidates are edition-held. The published Clinical
Handover row remains `Proposed` and is held from reliance pending a controlled
correction or withdrawal decision; byte and passage parity do not prove target
identity.
The relationship key is
`ac88474cdf4395872882c72284d8cc88d256b2dbfc74ed2c7f90b1244720b768`.

## Write and native proof

The writer rechecked exact native list preimages and freshly qualified the
existing webhook effects before each mutation. It added one `Proposed`
relationship and refreshed only counts and evidence-manifest membership on the
two incomplete endpoint assessments. Both states remain `Needs relationship
review`; `AssessmentComplete` and current-authority verification remain false.
The write preserved all 41 prior relationship rows. Native after-readback
matched the created row and both assessment projections. Subsequent live capture
identity evidence puts the candidate on hold, so technical readback is not a
finding that the target edition is correct. No cleanup or relationship-state
change was made; native history is retained pending a controlled disposition.

Separate read-only replay at 05:44:20Z found the new key exactly once, matched
the complete relationship payload and two assessment after-images, retained all
41 prior rows, and sent zero mutations. Full read-only reconciliation at
05:44:42Z confirmed 987 catalogue rows, 987 assessments and 42 unique
relationships; exact parity with the publication snapshot; zero count or
incomplete-manifest membership mismatches; and no unexpected assessment
business-field changes against the prior full snapshot. All 42 relationship
rows remain `Proposed`; 30 assessments are complete, 835 need relationship
review, 100 need evidence and 22 are on source/extraction hold. Current-authority
verification remains zero and clinical acceptance remains unset.

Receipts and scripts are under
`.local/relationship-candidate-publish-20261027-r5/`, including the publication
result, full native after-readback, zero-write replay receipt and corrected
case-447 full-reconciliation receipt. The publication performed three native
writes: one relationship create and two conditional assessment projection
merges.

## Withheld candidate and remaining limits

The live native capture-list metadata and PDF agree on the retained bytes, but
both candidate targets differ from their current catalogue editions. For
Communicating for Safety, capture metadata identifies V3 while active item 355
is V2; the captured document number is also V3. For Clinical Handover, capture
metadata and text identify V3.1 while active item 396 is V4.1. Both targets are
held for edition resolution. The already-created Clinical Handover row remains
Proposed and requires a controlled disposition that preserves native history.
The live capture readback is `.local/relationship-candidate-publish-20261027-r5/capture-identity-live-readback.json`. Other named leads in case 447 remain unresolved, so the source assessment
stays incomplete. This technical relationship does not establish clinical
acceptance or authority. Whole-corpus assessment, lead, recovery and
browser-rendered navigation gates remain open.
