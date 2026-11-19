# Review Report: Weekly failure-digest preference

## Summary

The account-wide Power Automate failure-digest preference is already disabled;
two successful exact-account CLI/API reads verify the requested state. No native
mutation or test message was needed. This completes the weekly-digest task only.

## Verification Checks

- [x] **Plan Compliance**: Yes — verify/disable the existing account preference through the CLI, then review and reconcile Conductor.
- [x] **Style Compliance**: Pass — retained workload identity, private evidence, task-level status and no unrelated source or native changes.
- [x] **New Tests**: Yes — eight focused offline checks of the actual CLI result-classification and nonzero failure-exit logic, using fictional inputs and no authentication/network calls.
- [x] **Test Coverage**: Partial by design — covers explicit false/true, missing/null/string settings, account mismatch and error exit behavior. Native evidence consists of two successful service reads, not a simulated email-delivery test.
- [x] **Test Results**: Passed — eight offline checks, Node syntax validation, two HTTP 200 native reads with the exact account bound. One intermediate read timed out and is retained; one bounded read-only recovery succeeded. No native mutation retry occurred.

## Native result and CLI route

Microsoft's current portal source identifies the read operation as:

```text
POST https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/listUserDetails
api-version=2016-11-01
exclude=licenseInfo,userFeatures
```

The existing M365 SDK workload, saved client/account/tenant and silently acquired
management-resource token were reused. The request used the source-qualified
read-only POST directly, with no automatic transport retries or redirects. Token
claims and the response homeObjectId both match the private bound account.
No login, consent, new connection, credential transfer or browser was used.

Both successful responses contain the explicit Boolean value:

```text
userPreferences.emailSubscriptionSettings.failingFlows = false
```

This verifies the saved subscription preference for the account. The portal
separately names `FailingFlows`, `WeeklyDigest` and `NotifyFlowEdit`; this task
concerns the failure category from the previously inspected service digest.
No marketing, admin digest or other notification preference was changed.

The earlier opt-out confirmation's HTTP 400 remains historical evidence. Its
cause and when/how the current false value was saved are unknown. Do not infer
that the earlier request had no effect, or claim this task performed a successful
mutation. The evidence does not test already queued or historical email delivery.

Current private proof: [native preference verification](../../../.local/weekly-failure-digest-cli-20261028-v1/native-preference-verification-summary.json).
Actual native responses and the intermediate timeout remain in that same private
folder. [Offline review checks](../../../.local/weekly-failure-digest-cli-20261028-v1/review-offline-checks.json)
retain their narrower scope.

To recheck through the already-qualified retained workload from the repo root,
use a new evidence tag; the helper refuses existing output paths and exits
nonzero on errors, missing/non-Boolean preferences or a non-disabled setting:

```sh
node .local/weekly-failure-digest-cli-20261028-v1/read-user-details.mjs --tag=new-owned-tag
```

Source qualification used Microsoft's published [portal entry point](https://make.powerautomate.com/)
and its current [application service bundle](https://content.powerapps.com/resource/makerx/static/js/module/61.3a4d7aaa.chunk.js).
The retained source hashes/version bind this observation; it is not a promise
that an undocumented portal API will remain unchanged. A stock CLI command's
absence is not a general API-access denial.

## Findings and applied fixes

### Medium — Confirmation error was treated as continuing preference uncertainty

- **File**: `metadata.json` and current operator/checklist status.
- **Context**: Earlier HTTP 400 did not establish the saved account preference. Current exact native readback is stronger evidence.
- **Fix applied**: Mark only this weekly-digest task complete and native suppression preference verified; retain the 400 and all unrelated unfinished tasks.

### Medium — CLI command discovery did not exhaust the existing API route

- **File**: `operator-guide.md`.
- **Context**: No named notification command or connector operation was found, but the published portal's read-only listUserDetails operation works through the retained management workload.
- **Fix applied**: Document the source-qualified CLI readback route and exact-account proof. Do not reuse the denied flow-resource/Graph operations or change clients to defeat them.

### Low — Private CLI error receipts could still exit successfully

- **File**: private `read-user-details.mjs`.
- **Context**: A recorded error alone could be misread as success by a shell caller.
- **Fix applied**: Nonzero exit for errors or anything except HTTP 200 with a verified explicit false setting. Missing, string/null settings and mismatched accounts never qualify.

## Closeout boundary

This closes the commissioned weekly failure-digest preference task. It does not
authorize activation, native flow runs, other notifications or changing Documents
sync objects. The sourcing track remains in progress with its other stated gates;
it is not archived by this task.
