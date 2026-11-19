# Review Report: SharePoint staging and destination effects

## Summary

The user-selected SharePoint stage is created and natively verified. It replaces
the unused personal OneDrive staging plan. This completes the staging-effects
and fixture-storage task; flow consumption and broader sourcing acceptance remain
separate and unqualified.

## Verification Checks

- [x] **Plan Compliance**: Yes — use SharePoint instead of personal OneDrive, qualify the exact destination effects, create/read back the isolated fixtures and reconcile Conductor.
- [x] **Style Compliance**: Pass — existing library and retained CLI workload, exact private bindings, create-only writes and inherited access; no new runtime, connection, browser or permissions.
- [x] **New Tests**: Yes — 13 focused offline checks of the exact SharePoint effects gate. Earlier OneDrive preparation checks remain historical and are not substituted for this route's proof.
- [x] **Test Coverage**: Partial by design — the effects guard and actual staging output are verified; no acquisition or consuming-flow runtime is claimed.
- [x] **Test Results**: Passed — 13 offline checks and Node syntax validation; native preflight, three create/readback operations, downloaded-byte/hash checks, unchanged source/claim/original pins, unchanged destination effects, version 1.0 and zero earlier file versions.

## Selected destination and native result

The user's instruction was to use SharePoint rather than OneDrive. The selected
target is an isolated staging subfolder beneath this lane's existing recovery
receipt folder in the existing SharePoint evidence library. No personal Documents
folder/files or its sync objects were written. No OneDrive sync-event permission
was inferred from the user's request for an explanation or from automatic goal
continuation.

Before writes and between members, exact native checks verified the retained
account, library/root binding, add permission and versioning, no checkout or
moderation requirement, zero subscriptions, zero modern rules, zero current-user
target alerts, and the same six previously reviewed internal platform receivers.
Complete collection checks reject pagination or missing data. The receiver/settings
baseline remains exact; no hostname-based general allowlist was introduced.
These checks are scoped to the selected library and current owner, not tenant-wide
notification behavior or other users' accounts.

The CLI then created only the owned folder and these two files:

| Fixture | Native bytes | Verification |
|---|---:|---|
| Retained official NSQHS webpage | 324,072 | Exact source SHA-256, stable native identity/ETag/length, version 1.0 |
| Retained selected NSQHS PDF | 2,794,382 | Exact source SHA-256, stable native identity/ETag/length, version 1.0 |

Both actual stored files were downloaded through the CLI and compared byte for
byte with the prepared retained inputs. Each has zero older native versions.
The folder inherits access; no sharing or role changes occurred. Protected source,
existing Capture-claim and original-file pins still match. The final exact stage
inventory contains the two expected filenames, and the destination effects
remain unchanged.

Each create used a one-send intent journal, no automatic mutation retries or
redirects, and server-side overwrite=false for file uploads. Uncertain outcomes
would be reconciled by reads and held, never blindly retried. Three native
creates occurred; no existing files or sync settings were changed, no subscription
was created, and no flow was saved, activated or run by this task.

## CLI implementation and retained proof

```sh
# Local preview only; no authentication or network calls.
node .local/sharepoint-staging-effects-cli-20261028-v1/stage-cli.mjs
```

The three native creates are already complete and journalled. Do not rerun apply;
its prior-intent guard refuses another mutation sequence. Use the saved metadata,
actual-byte proof and source pins for subsequent read-only reconciliation.

- [Native stage proof](../../../.local/sharepoint-staging-effects-cli-20261028-v1/native-stage-proof.json)
- [Final exact effects](../../../.local/sharepoint-staging-effects-cli-20261028-v1/after-effects.json)
- [Native version-history readback](../../../.local/sharepoint-staging-effects-cli-20261028-v1/native-history-proof.json)
- [SharePoint stage binding](../../../.local/sharepoint-staging-effects-cli-20261028-v1/sharepoint-stage-binding.json)
- [Offline guard checks](../../../.local/sharepoint-staging-effects-cli-20261028-v1/offline-review-proof.json)

All detailed native identifiers, URLs and source bytes remain private. The
previous OneDrive preparation/report is retained privately and in commit 6797911;
its native apply was never invoked. Microsoft's [sync documentation](https://learn.microsoft.com/en-us/sharepoint/sync-process)
explains the earlier WNS observation but was not used to assume that the personal
Documents registrations are silent. That destination is not selected.

## Findings and applied fixes

### Medium — Personal Documents effects cannot be silently treated as safe

- **File**: current staging plan and operator guide.
- **Context**: The prior destination has unqualified push/alert effects, and the user did not approve triggering them. The user instead selected SharePoint.
- **Fix applied**: Use the already available SharePoint evidence library after its own exact effects qualification. Retire the unexecuted OneDrive stage plan, preserve its sync registrations and record no permission for OneDrive notification events.

### Medium — A changed storage provider invalidates the old consuming candidate

- **File**: `metadata.json` and private independent fixture lease.
- **Context**: The earlier normal/interruption graph candidates use OneDrive stage paths. Creating files in SharePoint does not prove those candidates can consume them.
- **Fix applied**: Record the selected SharePoint provider and actual stage pins/binding; mark current candidate preparation and final-graph restore readiness incomplete for this provider. Preserve the historical restore proof separately. Keep runAllowed=false and the consuming-flow integration unqualified. Retain the old candidate proof only at its historical OneDrive scope.

### Medium — Destination changes must not broaden the effects or retry policy

- **File**: private SharePoint effects policy and staging CLI.
- **Context**: A successful login or a generic SharePoint label does not qualify arbitrary library writes.
- **Fix applied**: Require exact native root/library/account/settings/receiver bindings, complete empty delivery collections and fresh checks before each create; keep one-send journals, no redirects, no overwrite and explicit error reconciliation. Guard tests cover wrong site/principal, subscription/alert/rule appearance, receiver/settings drift, missing add permission, stale evidence and incomplete collections.

## Closeout boundary

The staging-effects blocker is resolved for the selected SharePoint route and
its fixture files are ready. Personal OneDrive effects remain unqualified and
unused. No notification authorization, flow-run authority, fresh public-source
acquisition, native sitemap transfer or full-track acceptance is inferred.

The next integration step is to bind and qualify a SharePoint-reading normal and
interruption candidate against the actual saved stage manifest. The earlier
OneDrive candidates are not eligible to run as if that binding were complete.
The sourcing track remains in progress and is not archived by this task.
