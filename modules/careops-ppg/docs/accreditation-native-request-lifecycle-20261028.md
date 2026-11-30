# Review Report: AC-11 technical request lifecycle — 28 October 2026

## Summary

A separate synthetic request now exercises native assignment, receipt, technical
review, technical acceptance and conditional closure. Its complete chain is
restored in the existing isolated targets and passes exact replay/navigation and
stale-write checks. AC-11 remains partial for the legacy narrative contract bridge;
no substantive clinical acceptance, human review or requirement-met state is claimed.

## Verification Checks

- [x] **Plan Compliance**: Bounded owner-only technical request proof; preserves
  the original request/receipt-only chain and its v1 expectation association.
- [x] **Style Compliance**: Pure Node planner/replay checks, retained qualified
  Microsoft CLI SDK, existing typed lists and existing permissions. No new service,
  connector, dependency or generic graph layer.
- [x] **New Tests**: Separate fixture identity, exact source/graph checks, ordered
  states, no outcome promotion, replay, duplicate/edit conflicts, JSON fidelity,
  UTC time and owner-reference validation.
- [x] **Test Coverage**: 34 Node checks across request/custody/expectation/effects;
  30 request/narrative unittest checks using repo-local Python 3.15.1.
- [x] **Test Results**: All selected checks pass. Shared request-contract validation
  also accepts the exact prepared technical package with assessment changes=false.

## Saved native chain

The new request has its own stable key and dedupe identity, refers to the synthetic
v2 expectation, and uses the verified owner's already-qualified technical custody.
No People assignment field, delivery or substantive service appointment is used.
Source context, assessment, requirement, mapping and evidence-version identities
were read afresh and reconciled before each stage. The exact requirement source
edition/capture/hash and the evidence's exact-version identity remain pinned.

A unique request row and four unique events were created: assignment, received,
reviewed and accepted. Each event retains its predecessor, actual technical-agent
actor, exact mapping/evidence version, time and rationale. Typed event fields and
both retained JSON projections agree. Review/acceptance explicitly concern the
synthetic representation and link checks only; HumanReviewClaimed=false is retained
in response/closure payloads. These are synthetic event timestamps, distinct from
SharePoint's actual save timestamps and native version identity.

Only after the full accepted technical chain existed was the request conditionally
closed using its captured ETag. The request retains native versions 1.0 (open) and
2.0 (completed), including exact closure provenance. The original request and its
two events remain unchanged. The existing mapping is still Proposed; assessment
applicability and outcome remain Unknown. No evidence-presence or response-state
promotion writes an assessment, score or accreditation decision.

## Isolated recovery and replay

Six isolated parents were resolved through stable keys. Exact edition/capture/hash
and original source/evidence identities match. The request's four parent lookup IDs,
the response's two evidence/mapping lookup IDs and each event's request lookup are
remapped to those isolated records. Saved schemas confirm the intended targets,
show fields and indexes. Existing isolated records were preserved.

The isolated request was recreated open, followed by its four events and a
conditional technical closure. Both open/completed native history states and every
planned field match the corresponding source states. Original and recovery
platform IDs/timestamps remain distinct and are retained in the export; originals
are not impersonated. Source and recovery exact-key replays send zero mutations.
A separate conditional proposal using the isolated request's actual pre-closure
ETag returned HTTP 412 and preserved current text, ETag and complete history.

Forward navigation resolves event to request/mapping/evidence and request to
context/assessment/requirement/expectation. Reverse queries using indexed
RequestLinkId return all four expected event keys in four page-size-one pages in
each target. Terminal pagination, complete key sets, planned fields and exact source
associations are checked together; counts alone are not the proof.

## Effects and recovery observations

Fresh inspection covered 95 accessible Default flow definitions and found no active
SharePoint trigger. All four request/event targets were independently qualified
for their existing first-party realtime subscription and eleven Microsoft receivers,
with no rules/target alerts. Exact native socket reads refreshed the existing
isolated subscriptions' endpoint tokens/expiry and corresponding receiver URLs;
private before/current observations retain those changes. Stable rereads and exact
socket/client/marker/receiver verification qualify the current effects; old tokens
are not treated as valid. No subscription was removed or custom destination added.
This remains current-access coverage, not tenant-wide/all-environment assurance.

Every item mutation used operation-specific Add/Edit permission and target/schema
checks, exclusive one-send journals, no redirects or mutation retries, and readback.
One local cache-persistence failure occurred before the acceptance preflight made
any native request. The same-client read-only preflight subsequently passed; no
cache reset, alternate client, login or repeated write was used. Initial positive
unit fixtures also omitted AssessmentKey; the fixture was corrected without
relaxing the exact-source guard. Failed observations are retained privately.

This increment made ten successful creates, two conditional updates and one refused
stale request. No schema field, ACL, flow activation, source document, original
narrative, mapping or assessment was changed. No message was sent.

## Retained evidence and next gap

Private live evidence is under `.local/accreditation-request-lifecycle-20261028-r1/`;
isolated evidence is under `.local/accreditation-request-recovery-20261028-r1/`.
The selected request-chain export SHA-256 is
`2e94a8d308c8bf8dfa760f9eca2ab4de5dd474ebf01c42786e7c467a0dc46428`.
The verification receipt hashes the export, histories, replay, conflict,
navigation, common-contract check and selected test logs. The export retains the
full exact pre-change state and stable source/recovery bindings needed for this
addition; earlier selected-case exports remain historical and intact.

The fresh legacy narrative read found its body/citations and three native versions
present, with the retained HumanEdited flag. ContractNarrativeJSON is empty. The
next operation must reconcile that legacy representation to the complete narrative
contract and qualify append/replay/recovery while preserving the existing body,
citations and history. It must not fill the field with an invented reviewer act.
AC-06/11 and the full goal remain active. Atomic field-schema conflict remains
unqualified; no field operation was needed here. Other-person tests and recurring
or optional surfaces keep their existing roadmap dispositions.

The later [AC-11 narrative acceptance](accreditation-ac11-narrative-acceptance-20261028.md)
resolves the remaining legacy contract/append/recovery gap described above. AC-11
is now complete for owner-only technical scope; the full track remains active.
