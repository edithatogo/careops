# AC-11 request alert-path audit — 26 October 2026

> Historical technical evidence: observations, test results, permissions and task-state language below refer to their dated checkpoints. Later owner-only technical results supersede earlier partial-status statements; current delivery status is recorded in the [accreditation plan](../conductor/tracks/ppg_accreditation_evidence_20261024/plan.md). Other-person testing belongs to the roadmap. These records do not establish current clinical authority or production acceptance. Exact original text and operational bindings are preserved in owner-local evidence.

## Scope and exact target

This is a read-only audit of the native request list and existing notification
paths. It did not create a request, trigger sign-off, send a message, change a
flow, or alter permissions.

- Site: `[private SharePoint location; see the .local receipt]`
- List: `PPG Accreditation Requests`
- List ID: `[private native identifier; see the .local receipt]`
- Fresh list read: zero items; versioning enabled; site permissions inherited;
  attachments disabled; `EnableRequestSignOff=true`.
- The signed-in technical writer was returned by the exact nested site-owner
  Entra group query filtered to Owners. No permission change was made.

## Direct SharePoint alerts

The list-scoped `m365 spo web rule list` query returned zero alerts for the
request list. A site-wide query returned two alert rules, both attached to the
`Documents` list (`[private native identifier; see the .local receipt]`; 2,706 items), not to
the request list. Their returned `AlertType`, `DeliveryChannels` and `Status`
values were retained in the native CLI result; the request list had no rule.

The SharePoint sign-off capability is enabled on the request list. It can be
invoked by a user action, but no sign-off action was requested or tested.

## Modern SharePoint Rules and Quick Steps

The exact site metadata exposes the bound `GetAllRules` function with both
`includeQuicksteps` and `includeAutomaticRules` Boolean parameters. A POST to the
request list passed both parameters as `true` and returned zero rules. The
request, flags, transport check and response hash are recorded privately under
`OWNER_LOCAL_EVIDENCE`.
This supplements the legacy alert enumeration above; it does not inspect global
platform failure-alert preferences. The raw CLI debug trace was removed after
credential material appeared in its diagnostic output; only a sanitized
transport summary and the native response remain.

## Power Automate definitions

The accessible environment inventory returned four environments. The
Queensland Health default environment contained 81 flows for the signed-in
account's `sharingStatus=all` view. Thirty-seven flow names matched the PPG,
accreditation, NSQHS, evidence or standards scope. All 37 exact flow definitions
were retrieved without admin mode.

None of those 37 definitions contained the exact request-list ID or title. No
explicit email-send, Teams-post, approval or notification operation was found
in those PPG-related definitions. A separate screening of active PPG flows
with HTTP actions also found no request-list reference and no `sendMail`, Teams,
approval or notification endpoint.

Across the default environment, six flows contained Office 365 connector
operations, including two `SendEmailV2` actions; all six were Stopped when
their exact definitions were read, and none referenced the request-list ID or
title. The three developer environments returned no SharePoint/mail connector
candidates in the initial summary screening.

Power Automate failure-alert subscription evidence is inconsistent across the
list and detail routes. Exact `flow get` reads for 15 PPG-related definitions
reported `flowFailureAlertSubscribed=true` (nine Started and six Stopped in
that read). A later `flow list` summary reported four PPG-related subscriptions,
all Stopped; exact detail reads confirmed those four. Nine exact detail reads
for the previously Started flows still returned Started and
`flowFailureAlertSubscribed=true`. These are flow-failure alerts, not
request-created notifications, and the current evidence does not reconcile the
list/detail discrepancy or identify every recipient. No subscription was
changed.

No admin flow inventory or tenant notification preference was queried. The
global platform failure-alert recipient behavior is outside this list-scoped
readback.

## Result and remaining gate

The exact request list has no SharePoint alert rule, and no retrieved PPG flow
definition references it. No notification was sent. The direct and PPG-flow
readbacks therefore found no configured request-specific alert path at this
time.

AC-11 alert-path qualification remains partial because the Power Automate
failure-alert list/detail values disagree, `EnableRequestSignOff` remains
enabled, and global notification preferences were not inspected. No request
item was created: AC-10 still lacks a source-backed local evidence expectation
and accountable operational owner to bind to the request. Any request/response
runtime, reassignment notice, or recipient access behavior remains untested.

## Fresh list/detail comparison — 27 October 2026

A current `m365 flow list --sharingStatus all` read returned 85 flows, including
37 in the PPG/accreditation/evidence/standards name scope. Four scoped flows
were listed with `flowFailureAlertSubscribed=true`; all four were Stopped, and
exact `m365 flow get` reads agreed on both state and alert flag. The other 17
scoped flows were Started and listed with the alert flag false. Exact detail
reads for those 17 returned `true` for nine and `false` for eight. The earlier
list/detail discrepancy therefore persists for the currently Started flows.
No flow was run, changed, or stopped, and no alert or message was sent. The
flow response did not independently attest the caller identity; treat this as
a current CLI observation, not identity-qualified user-access evidence. The
exact per-flow states and flags are retained in the private receipt
`OWNER_LOCAL_EVIDENCE`.

Failure-alert subscription flags concern Power Automate failure alerts; they do
not establish a request-specific notification route or recipient. AC-11 alert
qualification remains partial until the list/detail mismatch and recipient
behavior are resolved through an identity-qualified read. No changes were made.

## Identity-qualified Flow management recheck — 27 October 2026

The preceding CLI observation was repeated through the repository's qualified
M365 CLI Toolkit route. The saved connection, app, tenant and account matched
the private binding; silent SharePoint and management-resource tokens passed
the pinned-identity validator. The Flow management collection returned 85
personal flows and zero team flows. Thirty-seven rows matched the PPG,
accreditation, NSQHS, evidence or standards scope. Exact GETs for all 37 checked
the flow ID, environment and display name before comparing
`flowFailureAlertSubscribed`.

The list marked four scoped flows subscribed, all Stopped. Exact details agreed
for those four. The list marked the other 33 unsubscribed, but exact details
returned subscribed for 11 of them: nine Started and two Stopped. No reverse
mismatch occurred. The list/detail discrepancy is therefore confirmed through
the pinned client and is not explained by the earlier tool's unverified caller.
This is still failure-alert metadata, not evidence of a request-specific
notification route, recipients, or actual email delivery. No flow was run,
changed, stopped, or unsubscribed, and no message was sent. AC-11 alert
qualification remains partial. The private mode-0600 receipt contains exact
IDs and per-flow flags:
`OWNER_LOCAL_EVIDENCE`.

Using the same pinned client, exact GETs then read and processed all 37 flow
definitions in memory. The responses contained 37 definition summaries with
5,291 summary actions and 1,021 top-level definition actions; 16,830 action
signatures were inspected. None referenced the exact request-list ID or title,
and none contained a matching email, Teams, approval, or notification operation
signature. Only aggregate counts, signatures, and response hashes were retained;
definition bodies and recipient details were not saved. This qualifies the
absence of a request-specific route within this 37-flow scope, not global
Power Automate or SharePoint notification settings. Receipt:
`OWNER_LOCAL_EVIDENCE`.

## Power Automate maker Settings pane — 27 October 2026

Using a new BrowserOS neo tab in the existing signed-in Queensland Health
Power Automate session, the maker portal opened in the Default environment
without a sign-in prompt. The account Settings pane exposed language, regional
format, authoring-version and experimental-feature settings. It did not expose
an account-wide flow-failure notification preference. No setting was changed.
This is a read-only UI observation of that pane; it does not establish tenant
admin settings, per-flow recipient delivery, or the contents of other
notification surfaces. The account-wide preference question is unresolved if
it refers to a separate tenant/admin control. AC-11 remains partial because
the identity-qualified failure-alert list/detail discrepancy is unresolved,
and no recipient or delivery evidence was obtained. No flow ran or changed and
no message was sent.

## FlowAgent detail cross-check — 27 October 2026

The FlowAgent provider was read-only checked against the signed-in Queensland
Health account and tenant; environment routing resolved to the default
environment. An exact detail read of one Started PPG flow that the qualified
M365 CLI receipt marked `list=false` and `detail=true` returned
`flowFailureAlertSubscribed=true`. This independent provider agrees with the
detail value, but it does not explain why the M365 CLI collection summary
differs or identify recipients/delivery. No flow ran or changed and no message
was sent. The private exact-target receipt is
`OWNER_LOCAL_EVIDENCE`.
AC-11 remains partial.

A same-environment `FlowAgent list_flows` search returned the same flow ID and
Started state, but its list projection does not contain
`flowFailureAlertSubscribed`; it cannot reconcile the M365 list/detail flag
difference. Searching by the full display name returned no rows, while the
shorter `Generate cover` query returned the exact flow; this adds a search
behavior limitation but does not affect the exact-ID detail read. The read-only list receipt is
`OWNER_LOCAL_EVIDENCE`.

## CLI source check — 27 October 2026

Inspection of the installed `@pnp/cli-microsoft365` 12.0.0-beta.f682e10
source found that `flow list` returns raw collection rows from the OData
pagination helper, while `flow get` returns the exact entity object. Neither
command nor the helper maps or normalizes `flowFailureAlertSubscribed`. This
locates the observed false/true difference in the distinct collection and
entity response data, rather than in a CLI field transformation. The service
contract, reason for the backend difference, possible server-side caching and
actual alert enablement and delivery remain unresolved. Source hashes are retained in
`OWNER_LOCAL_EVIDENCE`.

## Owner and recipient scope — 27 October 2026

A fresh identity-qualified read of the exact flow's permissions endpoint
returned two user principals: one `Owner` and one `CanEdit`. Microsoft documents
per-run alerts for known fixable failures as going to the flow owner and
co-owners; shared owners/editors are included. Therefore, if the detail flag is
authoritative, those two principals are the candidate per-run recipients for
this flow. The conflicting collection value means the enabled state remains
unqualified, and the read does not prove any email was delivered. Microsoft
separately documents a weekly digest covering failures across the user's
environments; its recipients and settings were not inspected. No email was
sent and no flow changed. The private exact-target receipt is
`OWNER_LOCAL_EVIDENCE`.
See Microsoft's [flow failure notification guidance](https://learn.microsoft.com/en-us/power-automate/understand-flow-failure-notifications).
