# Case 292 relationship and projection reconciliation — 27 October 2026

The retained assessment packet supports one `governed_by` proposal from
Thoracentesis Procedure (catalogue item 292, capture 3680, source capture SHA256
`c3851fbaea9483caf49b02c1b2e73fc3064c60cc868ecf199dae1e44ef63a470`, captured
identifier V6) to Comprehensive Care (item 216, capture 3626, SHA256
`b37f3921ee0bd1b54763d9e7b447944fe54e06ed5a58013170568c643168e206`, printed
edition V2.1). The source capture retains a qualified edition-variant association
to register V5; the target is bound to V2.1. The source's authorising-policy
reference supports the proposed link. It does not establish current authority,
compliance, or clinical acceptance. The relationship remains `Proposed`.

## Existing write and safe progress refresh

The private r6 writer receipt already contained a relationship-create intent and
an exact 43-row after-snapshot containing candidate key
`d03363196ddb807ead92d944afccc8fe1c0b41eba4ab8e5b5e960a03a6514fa5` as native
item 43. A later run failed its assessment-effects check after the relationship
after-snapshot. The discrepancy with the earlier checkpoint was resolved by
treating item 43 as an existing write, verifying the exact live after-image, and
not sending a second create. The exact receipt and current readback are under
`.local/relationship-candidate-publish-20261027-r6/`.

The assessment webhook was freshly qualified at 06:02:29 UTC. The system-managed
subscription and list resource were unchanged; the provider notification host
had rolled from the `australiaeast1-0` to `australiaeast1-1` endpoint. The
current HTTPS notification binding, 11 receivers, zero rules, two alerts on
other lists, socket binding, and 65 accessible flow definitions were checked
against the exact assessment list. The accessible CLI flow inventory contained
34 published flows; no assessment-list flow references or file triggers were
found. This is current accessible-environment scope, not tenant-wide coverage.
The earlier strict endpoint comparison failed closed; the refreshed
qualification verified the current managed endpoint before assessment writes.

Conditional assessment merges updated only the count and evidence-manifest
membership fields for items 292 and 216. A full audit then found six older
completed assessment rows (1, 228, 538, 940, 957, 985) whose outgoing counts
already matched the relationship register but whose manifest key arrays were
empty. Conditional merges populated those arrays from the exact 43-row native
relationship list. ETags were checked immediately before each write; exact
after-images preserved assessment state, completion, authority flags and all
other content fields. A separate native version-history read confirmed items
1, 216, 228, 292, 538, 940, 957 and 985 retain versions 1.0 through 3.0 or 4.0;
the new versions were added without removing earlier versions. Receipts are under
`.local/relationship-projection-refresh-20261027-r2/` and
`.local/relationship-projection-refresh-20261027-r3/`.

## Readback, replay, recovery and remaining coverage

A separate read-only two-pass replay reconciled 987 catalogue identities, 987
assessment rows and 43 unique relationship rows. The case 292 relationship key
appears exactly once. All 43 relationships remain Proposed and zero are
Accepted. Every assessment's outgoing/incoming counts and manifest membership
now match the relationship register. Both passes had stable catalogue,
relationship and assessment projections; replay sent zero writes. Full receipts
are under `.local/relationship-projection-replay-20261027-r1/`.

Native assessment totals remain 30 complete, 835 needing relationship review,
100 needing evidence and 22 source or extraction holds. Current-authority flags
remain false and clinical acceptance remains unset. The 2,160 retrieval leads,
100 text/identity gaps and 22 edition holds remain separate open denominators.
This publication and projection refresh do not complete the 865-case review
population or the full catalogue relationship lane. The existing case 424
assessment-to-native-navigation sample remains the completed navigation proof;
case 292 adds an exact source-to-target relationship and projection sample.

Recovery for this case consists of resolving the existing row from its exact
after-snapshot and current native readback, then repairing the missing
assessment projections without replaying the create. No native transport
failure was injected, so an induced lost-acknowledgement recovery remains a
separate unproven scenario.
