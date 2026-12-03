# Proposed relationship batch and version hold — 27 October 2026

This report records one additional version-pinned `Proposed` reference and one
central edition hold. Publication is technical metadata work and does not imply
current authority, clinical applicability, compliance or acceptance.

## Published item 831 reference

Assessment item 831, “Arterial Catheter (Adult): Insertion, Management, Removal &
Arterial Blood Gas Sampling”, explicitly lists the captured Aseptic Technique
procedure (item 687). Central checks confirmed both endpoint UIDs and source IDs
against unique active catalogue rows, verified both retained PDF and extracted
text hashes, and matched the cited passages after PDF whitespace normalization.
The source remains incomplete because three other named leads lack target pins.

Relationship key `52262f5e4042a229923870445afd1f665c67bd58ca46e3f7ccff1896008d29bd`
was created as a `Proposed` `references` row. The writer preserved the prior 38
relationship rows and conditionally updated the count and manifest keys for
assessment items 831 and 687 only. Both assessments remain `Needs relationship
review`, incomplete, with current-authority false. Their native versions advanced
from 2.0 to 3.0.

A separate zero-write replay read all 39 relationship rows, found the new key
exactly once, and matched the two assessment after-images. A subsequent full
native reconciliation verified 987 catalogue rows, 987 assessment rows and 39
unique relationship rows, with zero count or incomplete-manifest mismatches and
no unexpected assessment business-field changes. Current states remain 30
complete, 835 needing relationship review, 100 needing evidence and 22 source or
extraction holds. Relationship states are 39 Proposed and zero Accepted.

Private candidate, effects, write, readback and replay evidence is under
`.local/relationship-candidate-publish-20261027-r2/`.

## Item 906/910 retained-version hold

The item 906 and item 910 packets support reciprocal documentary references
between retained V5 captures. A fresh active-catalogue read shows item 906 at V6
(`CHHHS-CoC-CBH-255-V6-05/26`), while both candidate packets pin item 906 to V5
(`CHHHS-CoC-CBH-255-V5-09/26`). No relationship was created for either packet.
The retained V5 assertions remain distinct from active V6 until a central,
version-specific resolution demonstrates how the proposed references should be
represented without implying they apply to V6.

The 865-case review population and remaining identity, source, edition, replay,
recovery, web-navigation and clinical acceptance gates remain open. The
assessment-to-catalogue UID path is proven through CLI native records; browser
rendering and accessibility were not checked in this batch.
