# Case 494 relationship publication and replay — 27 October 2026

The retained full text for assessment item 494, Patients Own Medication (POM),
lists “Medication Administration procedure.” Its source capture is item 3823,
printed edition 3.0, SHA-256
`4e4767ceb3136ca2b2845007ec243640e014065d4fbf0c93162b0dc2c68d7205`. The
packet preserves source identifier `CHHHS-Clin-Proc-Pharm-968-V3.0-11/27`; the
current catalogue row retains `CHHHS-Clin-Proc-Pharm-968-V3-11/27`. The native
capture explicitly qualifies that identifier relationship as
`qualified_edition_variant`. Both strings remain in the published evidence;
neither was normalized or overwritten.

The target is catalogue item 361, Medication Administration Procedure, capture
3731, printed edition 3.1, SHA-256
`4b75af5310c36991a78b5552472ed3a585aff932fd0acc66905efb4274d3375f`. Its
source identifier matches the active catalogue row exactly. Current native
capture metadata, stable file metadata, original-byte hashes, extracted-text
hashes and the cited passages matched for both endpoints. The source identifier
variant is retained as provenance; it is not evidence of current approval or
clinical applicability.

## Native publication

Before the write, the candidate key was absent from the 44-row relationship
preimage. The current relationship-list and assessment-list effects were
re-read and qualified against the subscriptions, socket bindings, event
receivers, rules, alerts and accessible PAC flow definitions. The relationship
list had one stable realtime subscription, 11 matching receivers, no rules and
two alerts targeting other lists. The assessment list effects were separately
qualified. The accessible PAC snapshot contained 65 flows, 35 active, with no
file-trigger effects in scope. This is bounded to the accessible Default
environment inventory, not a tenant-wide claim.

The central writer created exactly one `Proposed` `references` relationship as
item 45. It conditionally refreshed only count and evidence-manifest membership
fields on assessments 494 and 361. Exact readback confirms both remain in
`Needs relationship review`, incomplete, with `CurrentAuthorityVerified=false`.
No clinical acceptance was made. Existing human fields and relationship rows
were preserved.

Native history readback shows assessment 494 versions 1.0–3.0, assessment 361
versions 1.0–4.0, and relationship item 45 version 1.0. The exact preimages,
save intents, effects checks, endpoint readbacks and native after-images are in
`.local/relationship-candidate-publish-20261027-r14/`; effect snapshots are in
`.local/relationship-effects-live-20261027-r1/` and
`.local/relationship-effects-live-assessments-20261027-r1/`.

## Separate replay, coverage and recovery evidence

A separate read-only two-pass replay found the case 494 key exactly once and
verified all 987 catalogue identities, all 45 unique relationship keys, all 987
assessment identities, every relationship endpoint, and every assessment count
and evidence-manifest membership. Both projections were stable across the two
passes. All 45 relationships remain Proposed; zero are Accepted. The replay
receipt is `.local/relationship-projection-replay-20261027-r4/summary.json`.

Native coverage remains 30 complete, 835 needing relationship review, 100
needing evidence, and 22 source or extraction holds; all 987 authority flags
remain false. The 2,160 retrieval leads and remaining text/identity and edition
holds remain open. The central relationship and assessment after-images,
version history, and duplicate-free zero-write replay provide recovery evidence
for this batch. No failure was injected, so this does not claim a lost-acknowled-
gement simulation or an exercised rollback. Clinical acceptance remains
separate from technical/native completion.
