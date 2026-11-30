# Case 484 relationship publication and replay — 27 October 2026

The full retained source for assessment item 484 explicitly names Standard 5,
Comprehensive Care as an authorising policy/standard. Its source capture is
item 3814, SHA256
`636ddfb6fca0be8988d4b24b2b1fd712faf8494aea10201ce4160edba7b80189`, printed
edition 4.0 and active source identifier `CHHHS-Clin-Proc-MedIm-1007-V4-11/27`.
The exact target is catalogue item 216, capture 3626, SHA256
`b37f3921ee0bd1b54763d9e7b447944fe54e06ed5a58013170568c643168e206`, edition
2.1. Both live capture associations, stable file metadata, original-byte hashes,
extracted-text hashes and cited passages matched the prepared packet and active
catalogue rows. The technical link does not establish current approval,
compliance or clinical applicability.

## Native publication

Before writing, the relationship and assessment list effects were each read and
qualified against the current subscription/socket, event receivers, rules,
alerts and accessible PAC flow definitions. The candidate relationship key was
absent from the 43-row relationship preimage. The writer created one `Proposed`
`governed_by` row as item 44, then conditionally refreshed the count and
evidence-manifest membership fields on assessments 484 and 216. Exact native
readback preserved all prior relationship rows and both assessment states;
the assessments remain incomplete and `CurrentAuthorityVerified` remains false.

Native history reads show assessment 484 versions 1.0–3.0, assessment 216
versions 1.0–4.0, and relationship item 44 version 1.0. Earlier versions remain
available. Private effect, capture, preimage, save, readback and history receipts
are under `.local/relationship-candidate-publish-20261027-r10/` and
`.local/relationship-projection-history-20261027-r3/`.

## Separate replay and coverage

A separate read-only two-pass replay found the case 484 key exactly once and
matched all catalogue, relationship and assessment projections. It reconciled
987 unique catalogue identities, 987 assessment identities, 44 unique
relationships and all 987 assessment count/manifest memberships; both passes
were stable and sent zero writes. All 44 relationships remain Proposed; zero
are Accepted. Replay evidence is under
`.local/relationship-projection-replay-20261027-r3/`.

Native assessment coverage remains 30 complete, 835 needing relationship review,
100 needing evidence and 22 source or extraction holds. All 987 authority flags
remain false, and clinical acceptance remains unset. The 2,160 retrieval leads,
100 text/identity gaps and 22 edition holds remain open. Case 424 remains the
complete assessment-to-native-navigation sample. This case adds a separately
verified publication and projection sample, not a clinical decision. No native
failure was injected; recovery evidence is the exact after-image, preserved
version history and zero-write replay, not a lost-acknowledgement simulation.
