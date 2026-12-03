Current weekly-digest task result: [native CLI verification and review](weekly-failure-digest-cli-review-20261028.md) verifies explicit failingFlows=false twice for the bound account. No mutation or run was needed. This supersedes historical digest-uncertainty conclusions below.

# Implementation and false-completion review — 28 October 2026

## Current outcome

The track remains in progress and is not eligible for archive. This review
supersedes the dated owner-blocked and recovery-complete summaries in the
retained task history. The human user's relationship and human-edit deferrals
remain in force; they do not waive acquisition, conflict or recovery work.

FS-02.2 is complete for the user-ratified one-Capture pilot. The existing
[EC-01/02 contract](../../tracks/ppg_external_publication_catalogue_20261024/contract-reconciliation-20261025.md)
defines identity and technical writer ownership. Fresh exact CLI reads of the
three selected records match their saved JSON, SHA-256 values, Proposed state,
key relationships and page-linked URL. Source receipts are the only writable
output; catalogue fields and original Capture records stay read-only. No second
human approver is required for that ratified boundary. Broader representation
coverage remains separate and undeclared.

A new isolated recovery target is saved in the existing Default source
environment. Its entire definition matches the source snapshot after removing
only the qualified auto-injected OpenApiConnection authentication annotations.
All three connection binding tuples match and all three Standard connections
are Connected. Native readback confirms Stopped, owner failure alerts Off and
zero runs. The web flow checker shows zero errors and only the flow-Off warning.
This advances FS-09 target preparation; it does not prove activation, runtime,
replay or the completed operator path. The copied source qualification lease is
consumed, so an independent owned fixture/receipt namespace and lease are required
before any run. The earlier Developer denial and policy 403 remain scoped to
that older target.

## Findings and applied fixes

1. **High — native new-claim recovery was falsely qualified.** The fresh bounded
   M365 CLI action read places details in root `actions`. The cancelled run read
   an existing claim; observation, occurrence and commit creation were all
   Skipped. Its recovery reused an already complete association. It proves
   cancellation/resumption and duplicate-free replay, not recovery of a newly
   created incomplete claim set. FS-04.4 and FS-05.4 are partial, FS-07.4 retains
   this native gap, and the metadata qualification flags are corrected to false.
   Local partial-write/lost-ack fixtures retain their actual component scope.
2. **High — numbered technical closeout was marked complete from reconciliation.**
   Updating Conductor is a completed subdeliverable. FS-10.4 is partial until the
   technical acceptance requirements and final operating guide are complete.
   The parent track stays in progress and archive is withheld.
3. **Medium — an additional human approver was inferred from technical ownership.**
   The user ratified the one-Capture pilot, EC-01/02 already defines identity and
   receipt ownership, and current exact payloads match. FS-02.2 is closed for
   that bounded contract. This does not approve a wider catalogue denominator,
   new identity, clinical decision or relationship.
4. **Medium — CLI command absence was generalized to native API unavailability.**
   M365 CLI has no manual-start subcommand, while the existing FlowAgent native
   API exposes manual invocation. Source Default-environment context/read and
   the new recovery-target creation succeeded through their qualified routes.
   The Developer denial does not establish a denial for this Default target.
   Execution remains gated on target-specific fixture/lease preparation.
5. **Medium — read-side connector schema metadata was submitted as bindings.**
   The first create returned HTTP 400 before deserialization. Exact-name
   reconciliation found no created flow. The corrected, journaled submission
   retained only `id`, `connectionName` and `source`; it created one Stopped
   target. Exact native graph/binding comparison then passed. No blind create
   retry or duplicate was used.

## Verification and limits

Repo-local Python 3.15.1 directly verified all three current native catalogue
payload hashes, exact saved JSON, stable key joins and exact URL binding. It
also compared the complete source and target definitions and all three binding
tuples. Native preflight passed validation with three Connected Standard refs.
The supplied native graph has no physical multiline strings; the qualified
annotation rule was applied symmetrically in the comparison.

The full FlowAgent action response exceeded its size limit, so the bounded
M365 CLI `flow run get --withActions` selector supplied the action evidence.
The result's root `actions` field corrects the earlier parsing assumption that
details must be in `properties.actions`.

An explicit raw GET using the service.flow audience was denied with AADSTS65002;
that client/resource read was stopped. Ordinary qualified `flow get` continued
to read source and target. No login, consent, client or policy change occurred.
The native UI was used only to suppress the new target's owner failure alerts
and inspect its checker; subsequent CLI readback confirms alerts Off.

Private exact evidence: [native/CLI summary](../../../.local/fs09-default-isolated-20261028-9027ab6c-cfdb-4e4d-b142-1e8a375f90a8/summary.json),
[contract proof](../../../.local/fs09-default-isolated-20261028-9027ab6c-cfdb-4e4d-b142-1e8a375f90a8/contract-proof.json),
[bounded interruption actions](../../../.local/fs09-default-isolated-20261028-9027ab6c-cfdb-4e4d-b142-1e8a375f90a8/interruption-actions.json),
and [Stopped/alerts-Off screenshot](../../../.local/fs09-default-isolated-20261028-9027ab6c-cfdb-4e4d-b142-1e8a375f90a8/alerts-off-stopped.png).
No new catalogue, original-Capture or relationship record was written. Neither
source nor recovery flow was enabled or run during this increment.

## Producer reporting defect fixed — 28 October 2026

The generator used `or(occurrence existed, commit existed)` to select the
`replayed` state. An interrupted set with an occurrence but no commit could
therefore report replay even after creating its missing commit. New focused
regressions reproduced that false result and the absent creation count.

The report now selects replay only when both members existed before this run,
and reports the exact number of association members created: 2 for a new set,
1 for a resumed partial set, and 0 for a complete replay. The committed-set-with-
missing-occurrence guard still refuses corruption before any final report.
All 16 affected tests pass on Python 3.15.1. The association module is included
with its importing generator to retain source-package closure.

Version-bound previews then saved only these two fields to the owned Stopped
source and Default recovery targets. Exact full-definition readback proves the
two changes and equality between the corrected source and recovery graphs;
manual trigger, three bindings, Stopped state and per-run owner alerts Off
remain unchanged. No native flow was enabled or run. This fixes reporting and
native definition state; it does not qualify the pending recovery runtime.
Private [regression/native proof](../../../.local/fs07-report-classification-20261028-v1/summary.json) records the result.

## Separate weekly failure digest gate

Microsoft documents a weekly digest separately from per-run repair alerts in
[Understand flow failure notifications](https://learn.microsoft.com/power-automate/understand-flow-failure-notifications).
Per-run alerts on the new target are Off, but this does not prove that weekly
digest suppression is configured. A guarded, narrow Graph header read returned
403; no new login or permission was requested. The existing authenticated native
mailbox interface exposed a recent automatic digest that lists the selected
source flow and contains Microsoft's account-wide FailingFlows opt-out link.
The Power Automate settings pane exposed no digest control. This is bounded
current evidence, not proof of the present subscription value.

The human user explicitly approved the account-wide opt-out. Microsoft's native
confirmation returned HTTP 400 with “It looks like something went wrong.” The
actual DOM href matches the accessibility link used; there is no corrected input
to resubmit. No unchanged retry was made. Suppression remains unverified and the
current subscription state is unknown, so no native activation or qualification
run will occur before this prerequisite is resolved. No message was sent, composed or forwarded, and no mailbox binding
or flow mail connector was created. Private [notification review](../../../.local/fs09-default-isolated-20261028-9027ab6c-cfdb-4e4d-b142-1e8a375f90a8/notification-preference-review.json)
records the result without publishing mailbox content or the private opt-out URL.

## Remaining implementation

- Prepare independent isolated fixture/receipt bindings and an unconsumed lease
  on the new Default target, then qualify run, replay, interrupted-new-write
  recovery and native operator invocation/result inspection.
- Complete integrated signal deduplication, changed-byte/new-edition conflict
  handling and overlapping-claim qualification under FS-07.2–7.4.
- Qualify a materially changed or newly supported Standard acquisition route
  for final-URL/redirect provenance and native sitemap children. Do not retry
  the unchanged OneDrive 502 or legacy copy 400 routes.
- Complete FS-10 acceptance and operating-guide closeout, review the resulting
  evidence, then archive only when every required task is actually complete.

## CLI-only follow-up

The page comparison previously discarded any page-action authentication and any connection alias, allowing an unexpected binding change to pass. It now removes only a redundant alias matching the canonical connection; the existing parent projection handles only the qualified authentication annotation. Both refusal cases failed before the correction and pass afterward. All 14 affected tests pass.

The private integrated recovery archive contains 15 members, with verified hashes/CRC, exact runtime package/source pins and an independently executed rebuild from clean extracted dependencies. The saved native graph matches that rebuild after qualified normalization; its receipt does not contain the display name, so that field is excluded from proof. No browser, native mutation, activation or run was used for this follow-up. Weekly digest suppression and native acceptance remain unresolved.

## Current operator guide and independent fixture review

The guide mixed dated Developer-target holds with current Default-target instructions, retained an already resolved extra cohort approval gate, and incorrectly described the producer as creating the Capture claim. Replaced the current procedure with the CLI/API sequence, actual claim-read boundary and explicit new-incomplete-set interruption/recovery evidence. Dated receipts and the earlier guide remain retained; final operating acceptance is still open. All guide links resolve.

A new local qualification profile passes the existing strict validator. Its private lease is unconsumed, runAllowed=false, actual native pins absent and native preparation explicitly incomplete. The exact retained claim is copied locally only; no flow or native fixture was changed. The management connector exposes 24 operations with zero notification matches; installed CLI search/source exposes no matching digest control. Exact recovery-target API read returns Stopped. The specific opt-out HTTP 400 remains unresolved. See [CLI preparation proof](../../../.local/fs09-independent-fixture-20261028-v1/cli-preparation-proof.json).

- [x] Independent fixture namespace preflight: both exact planned stage/receipt folders returned File Not Found through CLI, and both parent folder reads returned Exists=true. No folder/file was created. These reads do not prove destination effects or mutation permissions; refresh absence before any write. See [native namespace receipt](../../../.local/fs09-independent-fixture-20261028-v1/native-namespace-readback.json).

### Native receipt fixture and candidate rebinding — 28 October 2026

- [x] FS-09 preparation: exact saved-client/principal, receipt library add permission, settings, rules/subscriptions/receivers and current-user target alerts qualified. Create the isolated receipt folder and exact retained claim once using mutation journals, no automatic mutation retries, no redirects and server-side overwrite=false. Native byte/hash/identity/ETag/version 1.0 readback passes; folder inherits access; protected catalogue/original/existing-claim preimages and destination effects remain unchanged. Two fixture writes, no flow changes or runs. See [receipt fixture proof](../../../.local/fs09-independent-fixture-20261028-v1/receipt-fixture-proof.json). This does not prove producer-created claim recovery.
- [x] FS-07.4 / FS-09 preparation: rebuild the normal candidate against the new receipt folder and actual claim pin; strict local validation passes. Add only the controlled 90-second pause after a NEW occurrence; removing it restores the exact normal graph. Native save/run is not allowed while stage and notification gates remain open. See [candidate proof](../../../.local/fs09-independent-fixture-20261028-v1/bound-candidate-proof.json).
- [x] Staging destination effects resolved for the user-selected SharePoint route, with exact effects qualification and native fixture readback. The earlier personal Documents effects remain unqualified and unused. See [current staging review](documents-staging-effects-cli-review-20261028.md).

### Native acceptance blocked audit — 28 October 2026

The [requirement-by-requirement audit](native-acceptance-blocker-audit-20261028.md) retains the commissioned scope and confirms full completion/archive are not achieved. Independent receipt preparation is complete at its bounded scope; source and recovery flows remain Stopped. Repeated unresolved digest suppression, unqualified staging effects and Standard acquisition holds prevent the remaining native acceptance actions. No repeated mutation, authentication reset or shared sync change was made. The current native sp.js contract read returned HTTP 401; this is static-resource scoped and does not invalidate working REST reads. Goal execution is blocked pending a material external-state or explicitly authorized scope change; the track remains in progress.

### Documents staging effects — CLI preparation and review, 28 October 2026

- [x] Refresh the exact Documents effects inventory and detailed current-owner alert through the retained CLI workload: one subscription, zero rules, 24 receivers, one owner-matched alert; no subscription/alert changes.
- [x] Prepare the exact three-create staging plan and verify the two retained native input files by source pins and downloaded byte/hash readback. CLI preview creates nothing.
- [x] Implement/review the permission, exact-plan/effects, freshness, create-only, one-send and reconcile-before-retry checks. Seventeen offline checks and syntax validation pass; actual unapproved apply exits before connect with zero mutation intents. See [Documents staging review](documents-staging-effects-cli-review-20261028.md).
- [x] Native staging apply completed in the user-selected SharePoint library: one folder and two files verified; no personal OneDrive writes or notification permission inferred. See [current staging review](documents-staging-effects-cli-review-20261028.md).

### SharePoint staging selected, implemented and reviewed — 28 October 2026

- [x] The user selected SharePoint instead of personal OneDrive. Retire the unexecuted OneDrive stage plan; no permission to trigger its push events was inferred.
- [x] Qualify the exact existing SharePoint evidence library: zero subscriptions/rules/current-user target alerts, the same six reviewed internal handlers, exact account/root/settings and add permission. Thirteen offline guard checks pass.
- [x] Create only one isolated stage folder and two retained-source files. Downloaded native bytes, SHA-256, stable identities/ETags, version 1.0, zero older versions, inherited access and final two-file inventory pass. Source/claim/original pins and effects remain unchanged. Three creates; zero OneDrive writes, new subscriptions or flow runs. See [staging implementation/review](documents-staging-effects-cli-review-20261028.md).
- [x] Apply the review correction: record actual SharePoint stage pins/binding and invalidate the earlier OneDrive consuming-candidate readiness for the selected provider. Keep runAllowed=false.
- [ ] Separate next integration: bind and qualify SharePoint-reading normal/interruption flow candidates. The fixture-storage task does not prove consumption, fresh acquisition or runtime acceptance.
