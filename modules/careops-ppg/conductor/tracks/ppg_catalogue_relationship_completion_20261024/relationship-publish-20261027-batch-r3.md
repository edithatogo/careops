# Proposed relationship batch and progress reconciliation — 27 October 2026

This report records a centrally validated two-link batch. It proves technical
retained-source/capture linkage and native persistence only. The links remain
`Proposed`; no authority, clinical applicability, compliance or clinical
acceptance is inferred.

## Candidate and endpoint evidence

- Assessment item 791, “Refeeding Syndrome Identification and Management in
  Adults”, has an explicit reference to the captured Thiamine Use procedure
  (item 799). The source and target captures (IDs 4042 and 4049) were independently
  byte-hash and extracted-text-hash checked; the cited text passage was confirmed
  after whitespace normalization for PDF line wrapping. Four additional named
  leads remain unresolved in the private review, so the assessment remains
  `Needs relationship review` and incomplete.
- Assessment item 827, “Q-Global and Q-Interactive Clinical Assessment - Pearson
  Business Rules”, explicitly refers to the captured Test Security Guidelines
  procedure (item 844). Both captures (IDs 4074 and 4092) passed byte, text-hash
  and passage checks. The assessment remains `Needs relationship review` and
  incomplete.
- Fresh reads confirmed all four endpoint UIDs bind uniquely to the active
  catalogue records. Target edition identities remain recorded as qualified
  variants where the source packets say so. No current-authority assertion was
  added.

The two stable relationship keys are
`6e6628b975333ff2759ab979994cfdd879f6f9a25c22b70753bfee9fb3751351` and
`b3edc086b93fc2be159817bafe22ebbeafcabb2a162cdb243dd369e58d8fcc34`.
Both rows were created as `Proposed` `references` relationships.

## Native effects and writes

Immediately before publication, the relationship list was qualified with one
matching system-managed subscription, 11 matching first-party event receivers,
zero list rules, and two alerts targeting other lists. The current PAC CLI read
returned 65 accessible flows; all definitions were inspected, with 33 published.
One existing on-demand manual flow references the relationship register; no
assessment-list flow reference or relevant file trigger was found. Qualification
scope is the accessible Default environment inventory, not tenant-wide.
Assessment-list effects were separately qualified against its exact list before
progress updates. No schedule or notification setting was enabled or changed.

The writer created two Proposed rows after checking exact list metadata, all 36
existing rows, catalogue identities and relationship-key uniqueness. It then
conditionally refreshed only the four affected assessment rows' outgoing or
incoming counts and manifest relationship-key arrays. Exact after-readback
confirmed 38 relationship rows, preservation of all 36 prior rows, unchanged
assessment state/completion/authority fields, and four assessment versions
advancing from 2.0 to 3.0. A separate zero-write replay confirmed each new key
exactly once and exact saved assessment projections.

A subsequent full read reconciled 987 catalogue rows, 987 assessment rows and
38 relationship rows with unique identities; every assessment count and every
incomplete manifest relationship-key array matched native relationships. There
were zero count or manifest mismatches and no unexpected assessment business
field changes. Relationship states were 38 Proposed and zero Accepted. Current
coverage remained 30 complete, 835 needing relationship review, 100 needing
evidence, and 22 source/extraction holds. All 987 current-authority flags remain
false; clinical acceptance remains unset.

Private candidate, effects, write, readback and replay receipts are under
`.local/relationship-candidate-publish-20261027-r1/`. The source candidate packets
remain under `.local/relationship-assessment-delegation-20261025/agent-03/`.
The batch proves native catalogue endpoint identity/navigation through the
relationship UIDs; a browser rendering/accessibility check was not part of this
batch. Full corpus assessment, unresolved lead and edition work, external web
navigation, recovery/coverage closeout and clinical acceptance remain open.
