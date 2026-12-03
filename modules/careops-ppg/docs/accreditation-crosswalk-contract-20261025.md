# Accreditation crosswalk contract check — 25 October 2026

The native-state and test observations below are from 25 October, not a fresh current-state check.

The local AC contract rejects a crosswalk unless both requirement keys resolve,
the correspondence and rationale are explicit, the edge joins different
framework editions, and `transfersAcceptance` is exactly `false`. Crosswalk keys
must be unique. The focused fixtures cover valid cross-edition links, same-edition
links, duplicate keys, missing targets and attempted acceptance transfer. A partial
draft crosswalk also leaves the selected review-context edition baseline and
Unknown assessment unchanged. This is local validation; it does not add native
foreign-key enforcement.

## Fresh native state

The signed-in M365 CLI read the exact existing workbench site targets. The existing
`PPG Requirement Crosswalks` list is versioned, has zero items, and exposes required
`CrosswalkKey`, `FromRequirementKey`, `ToRequirementKey`, `Correspondence`,
`ReviewState` and `Rationale` fields. Correspondence choices are Equivalent,
Partial, Related and Uncertain; review states are Proposed, Reviewed, Rejected and
Superseded. Its existing binding and fields were not changed.

The same-site `PPG Framework Editions` list has one published NSQHS second-edition
entry and one third-edition draft entry. The current requirement list also has
three pre-existing draft placeholders. They have broad legacy `RequirementKind`
`Standard`, but no canonical node kind, publisher code, Publication/Edition/Capture
binding, source hash or source URL; their source locator points only to the draft
engagement hub. They are not source-qualified target nodes. Therefore the native
state provides no source-valid cross-edition requirement pair to save or promote.
No fabricated, dangling or same-edition row was written to manufacture a
successful native test. Native save/promotion validation remains open until a
second source-bound requirement set and its assigned writer are qualified.

## Verification

`tests/test_accreditation_contract.py` passes 14 tests on the repository's
explicit Python 3.15.1 interpreter; `tests/test_standards_contract.py` passes 3.
This proves the local rejection rules only. It does not prove native enforcement,
an authorized reviewer decision or a crosswalk between live published editions.
