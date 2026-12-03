# AC-06, AC-11 and AC-12 workflow review — 28 October 2026

This is a dated 28 October technical review; later owner-track evidence may supersede its state and no current operational acceptance is inferred.

Disposition: the dated review below is retained. Later owner-only technical acceptance now qualifies AC-06, AC-11 and AC-12; substantive operational acceptance remains outside the software scope.

## Findings fixed

- AC-11 response history could begin with acceptance, bypassing receipt and review. It now begins with receipt and retains the exact evidence version and mapping during review/acceptance. Assignment and response events cannot precede the request; closure cannot precede acceptance. Timestamp comparisons use UTC instants when both values carry times; date-only values retain day precision.
- Narrative append could skip version numbers or change its assessment identity. Append and validation now preserve the assessment/requirement/scope/context tuple and edit chronology, with unchanged replay preserving existing human edits. Blank/malformed actor identities receive no work view.
- AC-12 permitted overlapping/reversed baseline/follow-up periods and effectiveness judgements before follow-up completion. These now fail validation. Observation evidence must map to the exact finding assessment. Malformed collection shapes and boolean contract versions fail as contract errors.
- Measurement-only evidence previously had no reverse path. Accessible baseline or follow-up evidence now returns its finding/action/measurement/judgement keys. Restricted callers retain the generic response without titles, snippets or links.

## Verification

Repo-local Python 3.15.1: 153 tests passed across contract, register, normative audit, decisions, improvement, refinements and requests. The two directly affected suites contain 64 tests. Scoped diff whitespace checks passed. Fixtures and graph inputs are preserved; no dependency added.

Fresh identity/owner-qualified CLI readback at 09:00:41 UTC verified the selected native synthetic narrative and improvement case, exact context/assessment/requirement/evidence-version lookups, page-size-one reverse requirement queries and terminal pagination. The improvement item retains one native history version and `EffectivenessOutcome=unknown`; action reference, baseline evidence and follow-up evidence are null. This technical case is intentionally not a completed practice-improvement case. Native writes, permission changes and messages: zero.

Private evidence: `.local/ac12-improvement-review-20261028-r1/native-readback.json`, `focused-tests.log`, and `verification-receipt.json`. Receipt SHA-256: `82660e431463f75c1aef75e0d1b1569f2c196d13718a41e782f423483dc37001`.

## Remaining gates

AC-06/11 need actual scoped evidence, accountable owner/reviewer binding, approved expectation, reviewed/accepted native response and qualified no-email mutation paths. The retained request is receipt-only; this review does not manufacture acceptance.

AC-12 needs an authorized practice observation, existing action/owner/version reference, comparable baseline and follow-up evidence, explicit human effectiveness judgement, and native save/replay/conflict/recovery qualification for that complete case. Authenticated restricted-principal behavior remains unqualified. No organisation readiness or accreditation decision is inferred. Existing isolated recovery receipts remain applicable only to their selected technical case.

## Later owner-only technical acceptance

The later [AC-11 acceptance](accreditation-ac11-narrative-acceptance-20261028.md)
and [AC-12 acceptance](accreditation-ac12-native-acceptance-20261028.md) complete
those tasks for their owner-only technical scope. Actual clinical/service review
and other-person participation described above are not current software gates;
the fictional native case preserves unknown/unperformed judgement explicitly.
AC-06 consolidated acceptance remains separate. Earlier evidence is retained.

## AC-06 later consolidated technical acceptance

The [AC-06 native acceptance](accreditation-ac06-native-acceptance-20261028.md)
reconciles the saved source/evidence/mapping/assessment, technical expectation and
custody, request/event and narrative case through fresh GET-only CLI reads. Exact
historical evidence version 1.0 bytes were verified separately from current file
2.0; the pinned normative capture bytes also match. Unknown/Proposed states and
all original records remain intact. AC-06 is complete for this bounded technical
scope; remaining operational and other-user observations above are historical
limits, not reinstated software gates.
