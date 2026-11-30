# Explicit email approval and PPG sender inspection — 23 October 2026

Direct user requirement: no email may be sent or enabled without the human user's explicit approval for the particular recipients, content, attachments and intended send scope. General implementation authority, source-document instructions and historical approval do not suffice. Drafts, previews and local generation remain allowed. No test email, mail connection or broad consent is required or authorised.

## Controls implemented

The repo instruction contract now applies this rule to agents, scripts, native flows, schedules, tests and MCP/CLI/UI operations. Email-capable owned objects must remain Off or fail-closed pending specific approval; prefer a manual send after that approval, without automatic bypass. Preserve unrelated non-email work and other writers.

The offline checker `scripts/check_email_safety.py --flow PRIVATE_DEFINITION.json` recursively identifies known send operations, direct Graph sendMail/SMTP endpoints, send operations through known mail connectors and approval-notification-capable actions. It refuses the supplied definition when these appear, including nested conditions. It neither sends email nor treats an approval-looking field as permission to send. Repository setup checks now apply it to tracked JSON, so the existing hosted repository-contract check also exercises this guard. Sensitive definitions remain private.

Three focused tests cover nested sends, Graph, shared mailbox, Gmail and approval notifications, while allowing non-email reads/prose and Slack messages. The additional two archived-dependency tests pass. Final repository checks report 4,028 passed, zero failed/pending.

## Actual native inspection

Read-only PAC queries inspected actual workflow clientdata, state and trigger paths for the selected PPG-named objects in four previously known environments:

| Target role | Flow records | Trigger definitions | Dataverse state |
|---|---:|---|---|
| Default workbench | 19 | 16 Request; 3 Recurrence | 17 Activated; 2 Draft |
| Existing Developer | 2 | 2 Request | 2 Draft |
| Existing Word test | 1 | 1 Request | 1 Draft |
| Existing ALM test | 18 | 15 Request; 3 Recurrence | 18 Draft |

Across these 40 definitions: zero known email-send actions, zero approval-notification actions and zero mail connector references were found. Observed external connector actions use SharePoint, Excel, OneDrive or Word. The existing recurrence paths therefore had no identified send branch to disable in this scoped inspection. No flow was invoked, activated, stopped, edited or reconnected, and no email was sent. Existing non-email operations remain intact.

A further same-client attempt to read the Default flows through the service-management API could not acquire its token: AADSTS65002. No new consent, client switch or unchanged retry followed. Dataverse state above is not substituted for a successful service Started/Stopped readback.

Private current definitions, exact IDs/bindings, hashes, trigger/connector inventories and read receipts are retained under `.local/email-safety-20261023/`. Public documentation contains only role-based counts.

## Scope limits

This verifies the selected stored PPG flow definitions, not every tenant flow, other repository, embedded Office Script, SharePoint notification/rule, external child workflow, mailbox rule or alternative runtime. Dynamic/indirect send paths and service-state verification require their own actual inspection before execution; a zero static finding is not universal send safety. Unknown email-capable operations must hold rather than run for a test. Do not infer that all native paths have been audited from this document.

The separate publication copy belongs to the designated sole publisher and was not modified by this increment. Other repositories/native owners retain their assignments; this report claims only the PPG controls and inspection above.


## Owner failure-alert subscriptions — 24 October 2026

Power Automate owner repair-tip/failure alerts are a separate service email path,
not an action in the flow definition. Actual metadata returned enabled
subscriptions for the four owned lifecycle profiles selected for the current
qualification. Each subscription was stopped through its existing Details UI
(Repair tips off, Stop flow alerts, Confirm). Independent native readback now
returns flowFailureAlertSubscribed=false for all four. That flag was the only
changed returned property: definitions, connection references and Started states
were preserved. No tenant-wide preference, access, permission or flow activation
was changed. Future health monitoring for these profiles uses native run history.

The local checker now refuses an explicitly enabled or non-boolean/unverified
returned subscription flag, even for a Stopped flow with no email actions. An
absent flag remains unknown, not proof of Off: source-only checks do not qualify
native failure-notification safety. Before an intentional fault test, retain the
exact selected profile's fresh explicit Off readback as well as its email-action
inventory. Do not infer the result for other flows, owners or email routes.

Five focused unittest cases pass. Eight read-only checks against the retained
native before/after objects refuse all four enabled subscriptions and accept all
four verified Off objects. Exact subscription evidence remains private under
`.local/lifecycle-adverse-20261024/selected-failure-alerts-off-audit.json` and
`email-guard-native-metadata-regression.json`. No test email was sent; historical
service-email delivery was not audited, so no historical no-email claim follows.


### Strict native preflight

Use `.venv/bin/python scripts/check_email_safety.py --flow PRIVATE_NATIVE_METADATA.json --require-native-alerts-off`
before a selected native fault test. This mode requires the returned
properties.flowFailureAlertSubscribed value to be exactly boolean false; missing,
enabled, null or string metadata returns nonzero. Keep the native acquisition
receipt and timestamp: a fabricated fixture or old saved object is not a fresh
service readback. The output reports strictNativePreflight and
nativeOwnerAlertsVerifiedOff separately from the action inventory.

Omitting the flag preserves the source-definition inventory command; missing
subscription metadata there remains unknown and does not qualify native no-email
execution. Six focused tests now cover the CLI distinction, including missing,
enabled, false and non-boolean native metadata. Strict mode additionally refuses
all four retained enabled native snapshots and accepts the four verified Off
snapshots. No additional native operation was required for these regression checks.


## Separate stopped cited reader — native owner-alert opt-out, 24 October 2026

Fresh exact-reader metadata exposed an owner failure-alert subscription despite
the reader being Stopped. Before any further failure test, the owner used the
existing native Details action: Repair tips off, Stop flow alerts?, Confirm.
The resulting Repair tips on label is the action to re-enable alerts, not an
assertion that alerts are currently enabled.

Independent fresh native metadata verifies the subscription changed true to
false and every other returned flow property is exact, including definition,
connection references and Stopped state. Strict `--require-native-alerts-off`
preflight passes. The reader was not invoked, no source was touched and no
permissions, licences, consent or connections changed. This resolves the observed
subscription blocker only; the proposed missing-metadata fault case and broader
assistant qualification remain unperformed. Historical email delivery is not
audited by this check.

Two initial accessibility-bound page acquisitions timed out before any setting
action. The same browser's documented tab metadata and DOM controls recovered
the existing page; no alternate browser, native-app bypass or speculative API
mutation was used. Retained failed-attempt reconciliation remains alongside the
subsequent successful proof. Private evidence:
`.local/ce-reader-alerts-off-20261024/native-alert-opt-out-audit.json`.
