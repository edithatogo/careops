# Relationship write-hold and native progress refresh — 28 October 2026

## Exact assessment-list effects

A new read-only exact-target effects read at 23:01:42 UTC returned one
SharePoint list subscription for `PPG Relationship Assessments`, 11 first-party
event receivers covering event types 10001–10011, zero list rules and two alerts
both targeting list `PRIVATE-NATIVE-BINDING-0051` (not the assessment
list). The accessible Power Automate inventory contains 65 definitions, 32
active, and no assessment-list references; this inventory was read at 22:18 UTC
and covers only the accessible Default environment.

The effects qualification failed closed with `UNQUALIFIED_SUBSCRIPTION`: the
subscription expired at 22:47:27 UTC, while the exact live socket endpoint now
reports a different expiry and notification endpoint. The 11 receivers still
point at the expired subscription endpoint. Email was not allowed and there
were zero native writes. Do not use the assessment-row writer until the existing
service binding/effects validate again. Do not renew, replace or remove the
subscription as part of this evidence pass. Sanitized diagnostic and exact
private readback are in
`.local/relationship-writehold-current-20261028-r15/`.

## Current native progress read

M365 CLI re-read the exact Catalogue, Assessment and Relationship lists at
23:02 UTC. The result matches prior R29 payload hashes; the complete result is
saved as R30 under
`.local/relationship-current-native-reconciliation-20261028-r30/`.

- Catalogue: 987 rows, 987 unique DocumentUIDs.
- Assessment: 987 rows, 987 unique DocumentUIDs; exact UID membership matches
  Catalogue 987/987. Source membership is 985 active and 2 retained outside.
- Relationships: 48 rows and 48 unique keys, all Proposed.
- Assessment state: 11 `Assessed with candidates`, 33 `Assessed with no
  finding`, 821 `Needs relationship review`, 100 `Needs evidence`, and 22
  `Source or extraction hold`. No row verifies current authority.
- A read-only projection audit found zero incoming/outgoing count or relationship
  manifest-key mismatches across all 987 rows. Each `SourceCount` also equals
  its manifest's source-entry count. Of the 79 historical reviewed state deltas,
  76 now equal their evidence-derived state; the other three are complete
  assessments saved later. There are no remaining incomplete state mismatches.
- The only source-membership digest differing from the reviewed baseline is
  assessment item 922. It remains `Assessed with no finding`, complete, and its
  distinct completion manifest is preserved as the documented human edit from
  the prior progress refresh. Do not normalize it to the incomplete-row digest.

These exact reads confirm existing progress corrections and current membership;
they do not provide a fresh source workbook read or authorize another merge.
Coverage remains technical: 821 reviewable cases still need relationship
assessment, 100 text/identity gaps and 22 edition holds remain, and 2,160 leads
remain pending. No clinical acceptance is inferred. Relationship batch
publication and recovery remain separate from this assessment-list effects
hold.
