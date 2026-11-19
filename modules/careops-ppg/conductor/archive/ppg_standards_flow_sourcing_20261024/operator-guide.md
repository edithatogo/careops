Current delivery scope — 29 October 2026: assistant-operated downloads and the existing CLI are the selected one-Capture starting point; automated website sourcing is deferred. The flow procedure below retains historical recovery evidence and does not authorize flow activation or invocation. Current assisted tasks and gates are in [FS-11](task-checklist.md#current-user-scope--assistant-operated-source-acquisition); a complete assisted operating procedure remains part of FS-11.4.

Current CLI recovery state — 29 October 2026: the maintained producer creates its own immutable processing claim separately from the read-only capture/approval claim. Native overlap, actual cancellation before observation writes, exact-owner resume and zero-write replay are qualified. A missing processing claim plus a resume ID is refused; do not fabricate a resume origin or reuse consumed qualification leases. Before resume, inspect the original run and require a terminal state, then use its exact ID. The target is Stopped with alerts Off. The current native web operator path still needs qualification. See [native recovery review](fs04-processing-claim-recovery-review-20261029.md).

# Standards sourcing operator guide — 28 October 2026

This is the historical CLI/API flow recovery procedure. Dated observations remain in
[the checklist](task-checklist.md) and [review audit](review-implementation-audit-20261028.md).
The guide is usable for preparation; final operating acceptance remains open.

## Current target and scope

Use the separate Default-environment recovery target identified in the private
[independent lease](../../../.local/fs09-independent-fixture-20261028-v1/lease.json).
Its exact API state was reread Stopped during this follow-up. The saved graph
has three matching Standard connection references; per-run alerts were verified
Off in the retained readback. Recheck all affected state before any mutation.
The older Developer target remains separately held by its permission/policy
results; that hold does not invalidate the Default target.

The user ratified one existing Capture and the receipt-only field boundary.
No additional catalogue approver is required for that bounded contract.
Relationship writes and extended navigation are deferred, as is native human-edit
preservation. Catalogue rows, original Capture bytes, review states and source
history remain protected. Do not infer clinical acceptance or promotion.

The integrated producer reads an existing capture replay claim. It can create a
run observation and association occurrence/commit. A claim prepared during fixture
setup is not a claim created by the flow. The earlier complete-association
cancellation did not prove recovery of a new partial set; later bounded
producer-created claim recovery is recorded in the review linked above.

## Notification and invocation gate

Per-run repair alerts and the account-wide weekly failure digest are separate.
Two exact-account CLI/API reads now verify the saved subscription preference
`userPreferences.emailSubscriptionSettings.failingFlows=false`. The earlier
confirmation HTTP 400 does not describe the current saved setting. No mutation
was needed. See [implementation/review and recheck command](weekly-failure-digest-cli-review-20261028.md).

The route is Microsoft's source-qualified read-only listUserDetails POST using
the retained management workload. Absence of a named CLI notification command
or connector operation does not make this API unavailable. Preserve the other
notification settings, per-run alerts Off, existing no-send controls and shared
authentication ownership. This task authorizes no flow activation or run; other
stage/source/runtime gates and the user's current scope still apply.

## CLI/API preparation

Use the existing qualified M365 workload/wrapper or purpose-built FlowAgent API;
retain its identity and resource binding. Do not use bare CLI login/status as an
authentication probe. If renewal is required, follow the existing Microsoft VS
Code workload recovery recipe and then read this exact target.

Installed command help confirms these read-only command shapes. Substitute only
values from the private lease and the returned run handle:

```text
m365 flow get --environmentName <lease.environment> --name <lease.targetFlowId>
m365 flow run get --environmentName <lease.environment> --flowName <lease.targetFlowId> --name <returned-run-id> --withActions Read_capture_claim,Create_observation,Create_association_occurrence,Create_association_commit,Report_acquisition_association
```

The installed CLI returns expanded action details at root `actions`; do not treat
an empty `properties.actions` lookup as skipped or absent actions. Retain raw
native responses privately. Use the qualified raw response/file path for exact
multiline JSON comparison instead of globally unescaping displayed strings.

For supported manual invocation use the existing FlowAgent `run_flow` operation
after the gates pass. The CLI lacking a start command does not prove that this API
route is unavailable. Preserve its existing trigger-family behavior and journal
one initial invocation. Never print or transfer callback credentials.

## Independent fixture and recovery sequence

The independent lease retains its qualification ID and receipt namespace. The
[selected SharePoint staging plan](../../../.local/sharepoint-staging-effects-cli-20261028-v1/sharepoint-stage-plan.json)
supersedes the original unexecuted OneDrive profile. Receipt
preparation has now advanced natively: the isolated folder and exact
retained claim were created once, with inherited access and stable native
byte/pin/version readback. Protected catalogue/original/claim preimages and receipt
library effects were rechecked unchanged. See [receipt proof](../../../.local/fs09-independent-fixture-20261028-v1/receipt-fixture-proof.json).
The selected stage now exists in SharePoint with both retained fixtures verified.
See the [actual SharePoint stage binding](../../../.local/sharepoint-staging-effects-cli-20261028-v1/sharepoint-stage-binding.json)
and [current staging review](documents-staging-effects-cli-review-20261028.md).
The personal OneDrive stage plan was never executed and is retired. Do not create
its folder or infer sync-event permission. The saved old normal/interruption
candidates still use OneDrive paths and are not ready for the selected SharePoint
stage. Keep runAllowed=false until that separate integration is qualified.

1. Read exact ownership, unmanaged context, full definition, three connections,
   notifications, Stopped state and active runs. Verify current protected record,
   original, source-file and script preimages.
2. Re-read the existing receipt and SharePoint stage pins. The fixture folder
   and two files are already created; do not rerun their create sequence. Use
   the saved manifest and repeat exact effects checks for any later mutation.
   Read back metadata, bytes, hashes and versions. This is retained-byte recovery
   evidence, never fresh publisher transfer or redirect provenance.
3. The isolated receipt folder/claim are already prepared: use their verified
   actual pin, never another create request. The earlier normal and single-Wait
   interruption candidates were validated for their historical OneDrive stage;
   inverse Wait removal reproduced that graph. Bind a new candidate to the
   selected SharePoint stage before final native preflight. These historical files
   are not permission to deploy or run. See [candidate proof](../../../.local/fs09-independent-fixture-20261028-v1/bound-candidate-proof.json).
4. Preview the exact target-only change and save once through the qualified
   route. Require full native graph/reference/state readback. Unexpected
   authentication or conflicting connection aliases must survive comparison
   and cause refusal.
5. Invoke once only after all gates pass. For interruption proof, observe a NEW
   occurrence write succeed and the controlled pause run. Cancel only that run,
   confirm its terminal state, then read observation/occurrence durable and
   commit absent. Reconcile uncertain outcomes before another submission.
6. Restore/read back the normal graph after the run is terminal. Resume using
   the exact interrupted origin ID; verify all member bytes/pins, protected
   preimages and commit. The partial result must report persisted/created=1.
   Replay the same origin and verify replayed/created=0 and no duplicate writes.
7. Return the target to Stopped; verify final notifications, run status and
   protected state. Record receipts at task level. Required native operator
   invocation/result inspection remains a separate acceptance check.

## Recovery export and remaining acceptance

The current [integrated package proof](../../../.local/fs09-integrated-export-20261028-v1/package-proof.json)
records 15 archive members, all-member hashes/CRC, exact runtime source/package
pins and a graph rebuild using clean extracted dependencies. Display-name parity
is excluded because the saved native receipt omits that field. This proves local
reconstruction, not native restore/runtime acceptance.

Fresh publisher acquisition/final-URL provenance, native sitemap children,
integrated signal/content/edition/conflict and overlap/new-write recovery,
isolated run/replay/operator evidence and full technical closeout remain open.
Do not retry unchanged OneDrive CopyFile 502 or legacy CopyFile_Old 400 paths.
Keep the supported CLI/manual staging fallback explicitly separate from native
acquisition. Review and archive only after the required acceptance evidence passes.

## Current SharePoint staging task

The [staging implementation/review](documents-staging-effects-cli-review-20261028.md)
records completed exact destination qualification and three native creates with
byte/pin/history readback. No OneDrive writes, new subscriptions or flow runs
occurred. SharePoint-reading candidate binding remains the next integration task.
