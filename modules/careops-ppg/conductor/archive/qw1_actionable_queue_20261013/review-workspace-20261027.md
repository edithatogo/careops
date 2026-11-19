# Review Report: Workspace

## Summary

The delivered base workspace passes scoped review; two local status-validation defects and the live owner-alert subscription are fixed, with completion recorded in the existing QW1 archive.

## Verification Checks

- [x] **Plan Compliance**: Yes — QW1 system tasks, delivered Teams workspace contract and archived guided-navigation scope remain delivered. The user's17October acceptance closed the desktop walkthrough requirement.
- [x] **Style Compliance**: Pass — existing native owners, pages, canonical resources, separate status row and source/local boundaries are preserved. No new track or framework is created.
- [x] **New Tests**: Yes — boolean readback-count refusal and missing/unrecognised display-health fallback.
- [x] **Test Coverage**: Yes for this bounded change — nine focused workspace tests, manifest validation, current native page/status/flow readback and UI subscription verification.
- [x] **Test Results**: Passed — nine tests on actual repo-local Python3.15.1 and workspace manifest valid. Live alert subscription independently reads false; definition/connections/Started state preserved.

## Findings

### Medium — Local status accepted a boolean record count and invalid display states (fixed)

- **File**: `scripts/ppg_workspace.py`, project_status and display_status.
- **Context**: Python treats True as an int, so a malformed completed checkpoint could project healthy. A fresh display record with absent/unknown health could return an invalid value or raise KeyError. New regressions reproduced both problems before the fix.
- **Suggestion**: Applied exact integer-type validation and a closed display-state set with unknown fallback. Existing healthy/held/failed/stale behavior remains covered. These Python helpers run locally; no revised native definition was deployed.

```diff
- isinstance(readbackCount, int)
+ type(readbackCount) is int
- return status['status']
+ return recognised_health_or_unknown
```

### High — Live status flow retained owner failure alerts (fixed)

- **File**: Bound native workspace-status flow; private pre/post readbacks.
- **Context**: Fresh readback found flowFailureAlertSubscribed=true despite the project's no-email direction. Definition actions only read evidence and update the bound presentation row; service-level repair alerts were a separate enabled path.
- **Suggestion**: The initial minimal PATCH returned HTTP500. A separate GET established that no change had applied, so the mutation was not blindly resent. The supported in-app Power Automate menu then exposed Repair tips off → Stop flow alerts → Confirm. After that one UI update the menu offers Repair tips on, and independent same-client GET confirms flowFailureAlertSubscribed=false. Definition, connection bindings, Started state and recurrence remain unchanged. No native run or email was submitted. Screenshot and raw receipts remain private. This verifies this flow's subscription, not all account-wide notification preferences.

### Medium — Inventory and operating guidance retained obsolete limitations (fixed)

- **File**: `docs/flow-master-register.json`, workspace record; `docs/teams-workspace.md`; `docs/teams-workspace-delivery.md`.
- **Context**: A generic partial label depended on ordinary-user testing while the existing user acceptance already closed the workspace walkthrough. Old archive counts and active Python instructions also needed explicit dated/repo-local scope.
- **Suggestion**: Bind workspace completion to this existing archive/review, retain separate adoption/authority limits and source-refresh hold, label the original533-file corpus as historical, and use the qualified repo-local interpreter. Preserve manifest lifecycle labels and hosted manifest/page ownership; technical completion does not promote every capability to production. Inventory becomes14 completed /13 provisional partial /zero not started.

## Current native evidence and limits

Eight initial GETs verified Start Here32.0 and five task labels, stable page pins,
a Started15-minute projection with concurrency one, one connection, inherited
status-List access/versioning, and only two native write actions, both targeting
the same existing presentation item. Its latest five returned run statuses were
Succeeded; that page has continuation and is not a complete run-history audit.
The row displayed held with committed count985. A successful projection does not
clear the independent source-refresh hold or establish current policy authority.

Alert preimage/reconciliation/final GETs supplement those initial eight reads.
The failed PATCH is retained as an attempted mutation with no observed effect;
the successful UI change is independently read back. No flow definition, source,
checkpoint, review case, permission, Teams tab or SharePoint page was changed.
The browser inspected flow details/alerts only, not Teams desktop or another
user's access. Existing Teams/web and user-acceptance receipts remain dated.
The UI's simulated savings panel is not measured benefit.

## Verification and archive disposition

- `PYTHONPATH=scripts .venv/bin/python -m unittest tests.test_ppg_workspace` — nine pass on Python3.15.1.
- `.venv/bin/python scripts/ppg_workspace.py` — workspace manifest valid.

Retain the existing QW1 archive and append this workspace component review. Its
original catalogue review, plan history, source/native ownership and the archived
guided-workspace/evidence-navigation tracks remain intact. Workspace remains a
technically delivered system with operational decisions and deferred adoption
separate. Detailed receipts, failed PATCH intent, final subscription proof and
screenshot remain private under `.local/workspace-review-20261027/`.
