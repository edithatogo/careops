# CR-05 relationship publication increment — 25 October 2026, 10:16 UTC

The central writer published the reviewed item 22 reference proposal as native
relationship item 30, `Proposed`, under deterministic key
`4cdf2e9abe2538feb0c608960087565e5ef16a058a037d5a25e59a1e81817f9a`. The
pre-write relationship list had 29 versioned rows; the guarded writer qualified
the exact relationship-list effects, checked the full preimage, wrote one row,
read it back field-for-field, and replayed with zero creates. A separate exact
native reread returned 30 rows, exactly one matching key and payload, no missing
or changed prior rows, and native ID 30. The proposal retains
`CurrentAuthorityVerified=false` and `establishesCompliance=false`; it is not an
accepted relationship or a clinical finding.

The initial guarded request was rejected with HTTP 400 because the local packet
wrapper's `validationBoundary` object was included in the SharePoint item body.
An exact post-rejection read returned the unchanged 29-row list and zero matches
for the key. The publication copy was then restricted to the ten actual list
columns; no wrapper or source packet was changed. The retry used a fresh
29-row preimage and the same deterministic key. Private qualification, write,
readback and replay evidence is retained under
`.local/relationship-assessment-delegation-20261025/central-relationship-effects-20261025T101114Z/`
and `.local/relationship-assessment-item22-publish-20261025-r2/`. Independent
source/target hash and quote-offset validation remains at
`.local/relationship-assessment-delegation-20261025/central-item22-proposal-validation/`.

The assessment list was not written. Its current 09:30 UTC effects check had a
10:25:18 UTC expiry and qualified only its exact list and recorded accessible
automation scope; refresh it immediately before any assessment-row write. The
latest full assessment snapshot before this relationship publication contained
987 assessment rows: 30 complete, 835 needing relationship review, 100 evidence-
held and 22 source/extraction-held. The 2,160 pending leads remain open. Reconcile
relationship-count/evidence-manifest effects and item 22's assessment packet
before publishing any assessment transition. No schedule, notification, or
subscription was changed. Clinical acceptance remains unset.
