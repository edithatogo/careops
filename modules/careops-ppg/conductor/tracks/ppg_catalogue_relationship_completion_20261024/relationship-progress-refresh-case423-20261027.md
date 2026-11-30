# Case 423 native relationship and progress reconciliation — 27 October 2026

This report records central validation of a retained-edition proposal already
present in the native relationship register, followed by a two-row assessment
count/manifest refresh. The relationship remains `Proposed`; no clinical
acceptance, current-authority, compliance, or applicability claim is made.

## Candidate and native row

The delegated case 423 review identifies one literal reference from
“Intravenous Fluid Management” to the retained V6 “Enteral Nutrition in Adults”
procedure (active catalogue item 428). Central checks matched the exact source
and target UIDs and document IDs to unique active catalogue rows, recomputed the
relationship key, verified both retained PDF byte hashes and extracted-text
hashes, and matched the cited passage. The proposal key is
`e1ae68f6d0a4beeb15906479edbb9897353ee65645c03f5fab0e37a278c67b12`.

The 05:28:09Z full native read contained 39 relationship rows. A later exact
read observed the matching case 423 row as native item PRIVATE-NATIVE-ROW-0004, created at
05:29:19Z, with the proposed key and exact packet fields. The 05:30:22Z full
snapshot contained 987 catalogue rows, 987 assessment rows, and 40 unique
relationship keys. The row appeared between those reads. Its creating actor and
mutation receipt were not identified in this turn. The central publication
script stopped before its create request when its effects precondition failed;
this report does not attribute native creation to the central writer.

The fresh relationship-effects check at 05:30:03Z observed one matching
first-party list-realtime subscription, 11 receivers for events 10001–10011,
zero list rules, and two alerts targeting other lists. The accessible PAC CLI
inventory returned 65 flows and all definitions were inspected; one published
manual flow references the relationship register. The accessible Default
environment inventory is not tenant-wide. No schedule, notification setting,
or webhook was enabled or changed.

## Progress correction and recovery

The new relationship left only the two incomplete endpoint assessments with
stale count and manifest projections. A separate fresh assessment-effects
qualification was completed at 05:30:58Z. After exact full-list preimage checks,
the existing conditional writer merged the outgoing count and manifest keys on
assessment 423 and the incoming count and manifest keys on assessment 428.
Assessment state, completion, current-authority fields, and other human fields
were preserved.

Exact native readback covered all 987 assessment rows and 40 relationships.
Both conditional merges matched; membership remained 987/987; relationship keys
remained unique; all counts and incomplete-manifest relationship keys now match
the relationship register. Coverage remains 30 complete, 835 needing
relationship review, 100 needing evidence, and 22 source or extraction holds.
All current-authority flags remain false; clinical acceptance is unset.

A separate read-only replay at 05:32:39Z confirmed the two saved assessment
after-images, the full 987-row assessment readback, 40 relationship rows,
unchanged assessment state/completion membership, zero remaining count or
incomplete-manifest mismatches, zero replay merges, and zero recovery mutation
sends. This is projection recovery evidence. The native relationship row's
original create operation and duplicate-free create replay remain unattributed
and unproven, even though the current native row is present exactly once.

Private packet, exact native snapshots, effects qualifications, conditional
write intents/readbacks, and replay receipts are under
`.local/relationship-assessment-delegation-20261025/agent-02/case-423-review/`,
`.local/relationship-current-native-reconciliation-20261027-r2/`,
`.local/relationship-current-native-reconciliation-20261027-r3/`,
`.local/relationship-candidate-preflight-20261027-r4/`, and
`.local/relationship-writehold-current-20261027-r3/` through `-r4/`.

Full assessment coverage, source/edition holds, 2,160 pending retrieval leads,
remaining 100 text/identity gaps and 22 edition holds, the create-operation
receipt gap, browser-rendered native navigation, broader recovery, web
navigation, and clinical acceptance remain open.
