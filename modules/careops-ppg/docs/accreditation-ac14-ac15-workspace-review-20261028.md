# Review Report: AC-14–15 views and workspace

> Historical technical evidence: observations, test results, permissions and task-state language below refer to their dated checkpoints. Later owner-only technical results supersede earlier partial-status statements; current delivery status is recorded in the [accreditation plan](../conductor/tracks/ppg_accreditation_evidence_20261024/plan.md). Other-person testing belongs to the roadmap. These records do not establish current clinical authority or production acceptance. Exact original text and operational bindings are preserved in owner-local evidence.

## Summary

The existing bounded draft views and metric snapshot reconcile; workspace/continuous-readiness acceptance remains partial.

## Verification Checks

- [x] **Plan Compliance**: Partial — seven saved views, scoped row sets, six metric values and snapshot link verified; ordinary/restricted-user access, complete workflow and continuous refresh remain open.
- [x] **Style Compliance**: Pass — existing qualified CLI routes and saved client reused; no new service, dependency, premium feature or permission.
- [x] **New Tests**: No — no implementation code changed; native evidence reconciliation and documentation corrections only.
- [x] **Test Coverage**: Partial — exact selected view/filter/key/metric scope; not a complete app or tenant inventory.
- [x] **Test Results**: Passed — seven exact set comparisons, duplicate refusals, terminal pagination and six metric comparisons; exact flow state read confirms Stopped. Prior runtime and local regression evidence is retained without rerunning unchanged suites or activating the flow.

## Findings and corrections

### Medium — dated workspace observations could be read as current (corrected)

Fresh 09:19 UTC reads supersede earlier page-version observations: the selected unpublished draft is version 0.27. It retains seven List parts and the snapshot-artifact link. The inspected static reconciliation marker still says 16:20 AEST (06:20 UTC); it predates this observation and must not be represented as this review's refresh time. A flow/page update or newer page version does not prove that all six denominators were dynamically recalculated. No marker or page was rewritten by this review.

### Medium — scoped views do not describe entire source lists (reconciled)

The seven indexed, paged views return 20 distinct keys within their respective list identities: context 1, mappings 4, assessments 4, evidence versions 4, requirements 4, requests 1 and events 2. Full source lists contain 12 mappings and 536 requirement rows; neither full list count is substituted for the four selected keys. Exact expected/matched key sets, zero duplicates, terminal pagination and inherited permissions passed. The evidence view contains four retained versions while the denominator read needs only two mapped versions; that difference is intentional and not dropped evidence.

### Medium — zero/evaluated-only denominators need explicit exclusions (verified)

| Metric | Numerator / denominator | Interpretation |
|---|---|---|
| Missing evidence candidate | 0 / 0 | No requirement explicitly Applicable in the synthetic scope; not complete coverage. |
| Stale evidence | 2 / 2 | Two evaluated PPG mappings have explicit overdue source currency; two synthetic mappings have unknown currency and are excluded. This is not evidence insufficiency or an adverse assessment. |
| Pending mappings | 4 / 4 | Four selected requirement keys have Proposed mappings; mapping-row diagnostic is four. |
| Unknown applicability | 4 / 4 | Explicit Unknown assessments, not inferred from missing rows. |
| Overdue actions | 0 / 0 | No due-date-bearing action reference; an overdue evidence request is not an action. |
| Outstanding conditions | 0 / 0 | No source-backed external decision/condition records; no cleared-condition inference. |

These are owner-read synthetic snapshot counts, not an organization score, readiness measure or accreditation decision. Restricted-row/count leakage remains unqualified.

## Workspace and refresh boundary

The snapshot link remains present in the draft; prior byte verification, rendered link and selected request-chain native recovery receipts retain their scope. Fresh AC-09 GET-only replay verified the four recovery records and exact navigation earlier today. This review does not replace that with page visibility or infer file-history recovery from a link.

The supported installed `m365 flow get` exact-target read returns `PPG | AC-14 Bounded Freshness Refresh` as Stopped. Existing bounded runtime, stale-ETag refusal and same-minute no-change replay evidence remain valid at their recorded scope. The broader weekly failure-digest/no-email boundary remains unresolved, so no activation/run is performed. No new source-record reliability, natural-schedule reliability or dynamic denominator qualification is inferred.

Private current receipts: `OWNER_LOCAL_EVIDENCE`, `denominators.json`, `flow-state.json` and `verification-receipt.json`. Verification SHA-256: `fcdb03666693d50c502698c9ef94ca7da8184017d102a6cf8ea069f86c27906e`. Native writes, messages and permission changes: zero.

## Remaining gates

Qualify ordinary-operator and explicitly authorized authenticated restricted-principal access to the selected views, counts, evidence and recovery links without exposing protected content. Resolve connected missing/inaccessible-artifact presentation and remaining workflow acceptance. Qualify the no-email/weekly-digest boundary before another refresh activation, then verify changed-data denominator refresh and schedule/recovery only within authorized scope. Existing draft state, versions, source bindings and object ownership remain intact. AC-14 and AC-15 remain partial; no publish or external assessor access was enabled.
