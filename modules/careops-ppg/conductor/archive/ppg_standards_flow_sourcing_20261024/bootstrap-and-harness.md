# CLI bootstrap and harness — standard connectors only

## Current continuation, reconciled 25 October 2026

Bootstrap is complete. Reuse existing tools, retained workload login and qualified
components; follow the [numbered task checklist](task-checklist.md) for remaining
native integration, source-specific failures and recovery. Combined transport/hash
execution followed by CLI association persistence is qualified for the selected
capture; RSS retained-snapshot resume has passed once. Full producer/cloud/web
acceptance and isolated native restore remain open. Do not install a new framework
or repeat setup solely to continue this track.

## Verified setup baseline, 24 October 2026

The existing repo-local interpreter reports Python 3.15.1. The offline bootstrap
passed eight focused tests with no package installation, login or native writes.
M365 CLI reports v12.0.0-beta.f682e10. A separate preflight matched the existing
browser-authenticated Agents Toolkit connection against the private route receipt
and successfully read the configured workbench site's web ID. This proves that
bounded read, not flow management, write scope or a connector runtime.
At this initial bootstrap checkpoint native acquisition was unstarted. That dated
status is superseded by the [current plan](plan.md) and its task-level checklist.

Run from the repository root:

```sh
.venv/bin/python -m scripts.ppg_sourcing_preflight bootstrap
.venv/bin/python -m scripts.ppg_sourcing_preflight check-flow --flow .local/sourcing/flow.json
.venv/bin/python -m scripts.check_email_safety --flow .local/sourcing/native-readback.json --require-native-alerts-off
```

The latter two inputs are produced during implementation, not bundled synthetic
native evidence. Bootstrap checks the pinned, actual repo-local runtime and CLI
presence and runs only the affected harness. It does not install tools or replace
an active environment. Missing prerequisites are explicit failures: use existing
repository setup instructions to prepare an isolated qualified environment and
repeat bootstrap. No new runtime/framework or premium dependency is introduced.

## Authentication and native CLI execution

Follow [operating context](../../../docs/operating-context.md) and the existing
private `.local/maturity-priority-20261018/connection-route.json` and
`.local/deployment.json` bindings. Inspect `m365 status --output json` privately;
match connection, application, auth type and intended identity before a bounded
`m365 request --method get` to the configured site `/_api/web?$select=Id`.
Do not print raw identity/token output into public evidence. The current saved
connection works: no login, logout, profile switch or new app is required.

If renewal becomes necessary, coordinate with the existing auth owner and follow
the [working authentication routes](../../../docs/microsoft-authentication.md),
reusing the selected workload's retained client and documented same-client
browser/MSAL form_post renewal and normal CLI token
persistence. User-entered password/MFA/consent stays with the user. Do not regress
to the previously denied device-code route, cycle client IDs, import browser/editor
tokens or introduce PAC/Azure authentication for this track. Record resource-specific
expiry/access: a Graph status alone does not prove SharePoint/flow API access.
Use the existing qualified CLI flow-management route only after exact ownership and
bounded read proof; retain definition IDs and connection references. CLI management
requests are not Power Automate premium HTTP connector actions.

## Connector and acquisition decision

| Capability | Initial route | Qualification still required |
|---|---|---|
| Feed discovery | Standard RSS ListFeedItems | Actual feed contents, truncation and durable deduplication |
| Public page/XML/PDF acquisition | Standard OneDrive for Business Upload file from URL (CopyFile) | Publisher URL support, staging access, limits, completion and actual bytes |
| Catalogue/evidence persistence | Existing standard SharePoint operations | Exact scope, concurrency, create/reconcile and readback |
| Parsing/integrity | Built-in operations where sufficient; separately qualify a standard helper on supplied data if needed | HTML tolerance, digest parity, size/encoding and native invocation |
| API/CSV/email | Deferred until verified and selected | Supported endpoint and standard-only capability; no incidental subscription/mailbox setup |

Microsoft lists [OneDrive for Business](https://learn.microsoft.com/en-us/connectors/onedriveforbusiness/),
[RSS](https://learn.microsoft.com/en-us/connectors/rss/) and
[SharePoint](https://learn.microsoft.com/en-us/connectors/sharepointonline/) as standard
connectors. This is not evidence of this tenant's entitlement, DLP or source success.
OneDrive URL upload can return success after 20 seconds regardless of outcome.
Use unique staging paths, overwrite=false, bounded metadata/content polling and
actual representation/byte verification before any promotion/checkpoint. Missing or
wrong bytes remain held; uncertain writes are read back before retry.

Exclude generic HTTP, HTTP with Entra ID, custom connectors, premium Dataverse flow
actions, AI Builder, Copilot and indirect child-flow workarounds. Do not use SharePoint
HTTP as an arbitrary public URL proxy. [Office Scripts invoked through Power Automate
cannot fetch external URLs](https://learn.microsoft.com/en-us/office/dev/scripts/testing/platform-limits).
If URL upload or parsing cannot meet requirements using standard capabilities,
record the exact failed source/action and hold that adapter. Existing CLI/manual
staging can advance catalogue work, but does not satisfy cloud acquisition acceptance.
No purchase, licence assignment, new consent or tenant setting change is assumed.

## Harness and acceptance ladder

1. **Local gate (implemented):** eight tests cover accepted RSS, premium/AI/unknown
   references, nested/indirect HTTP actions, dynamic connections, overwrite refusal,
   SharePoint HTTP refusal, automatic triggers/owner alerts and malformed definitions.
   The allowlist is deliberately narrow. Unsupported operation IDs fail closed and
   require review, not automatic broadening. This gate inspects supplied definitions;
   it cannot prove licence entitlement, source bindings or absence of omitted metadata.
2. **Acquisition fixtures (FS-02/03):** FS-02's local cases are mapped in
   [the contract](fs02-contract.md): unknown edition, duplicate identity, relative
   links, redirect non-inference, malformed/error-as-200 content and conflicting
   human state. Truncated-feed/map and source-specific extraction boundaries remain
   under FS-05/06. Network stays outside unit tests. Pin parsers; run exact affected
   selectors.
3. **Native proof (FS-04):** inspect native definition and owner-alert state, run one
   manual selected NSQHS source, then read metadata and original bytes back. Compare
   byte integrity, provenance, links and expected records. Preserve every earlier
   edition/capture. Run identical input again and prove no duplicate/lost human edit.
4. **Recovery (FS-07/09):** exercise conflicts, incomplete acquisition and bounded
   resumption; read uncertain writes before another mutation. Export non-secret
   definitions/binding references/manifests and reconstruct the selected cohort in
   an isolated qualified destination. Track local, native-save, runtime and operational
   acceptance separately. No test-runner retries of native mutations.

No full-suite rerun is required for unchanged evidence. Current tests use unittest;
future pytest checks retain cacheprovider and the repository's targeted selectors.
Zero retries by default. Scheduling, subscriptions and email remain outside this setup.
Generated Word outputs are optional: evaluate the preferred SharePoint route only
within the explicit no-Copilot/no-premium constraint and retain qualified existing
outputs if the preferred capability fails that constraint.
