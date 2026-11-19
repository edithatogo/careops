# D6 legacy Crossref resolution — 6 November 2026

## Current scope — 6 November 2026

Legacy quarantine is accepted; final resolution is a deferred incident, not a core delivery gate. Both historical runs remain unresolved, not terminal. No routine polling, cancellation or support packet/contact is required. Resume on observed continuing effects or a specifically selected service-resolution need; then use the existing incident record.

The [minimal completion decision](REMAINING_WORK_RESOURCE_ALIGNMENT_20261106.md#minimal-completion-scope--user-direction-6-november-2026) supersedes broader finish lines below; prior receipts remain valid only at their stated scope.

D6 remains incomplete. A fresh bounded exact-target investigation confirms the
accepted Stopped quarantine and two unresolved historical run handles. No restart,
repeated cancellation, bulk cancellation, deletion, flow edit, authentication
change or external contact was performed. No new job was submitted.

## Current native evidence

The selected legacy flow is Stopped with one manual Request trigger. Its exact
identity, connection references and full definition match the accepted
[T7 quarantine snapshot](T7_LEGACY_CROSSREF_20261106.md#native-quarantine-enforced--6-november-2026).
The comparison excludes only authentication annotations exactly equal to
`@parameters('$authentication')`, following the already accepted T7 boundary;
no other authentication field or definition difference is ignored.

| Exact historical handle, identified privately | Current status | isAborted | endTime | Returned action metadata |
|---|---|---|---|---|
| Run beginning 26 October 2026 09:51 Brisbane | Cancelling | true | absent | Empty array |
| Run beginning 25 October 2026 03:30 Brisbane | Cancelling | true | absent | Empty array |

The same retained run identities were read, not replacement executions.
Neither is terminal. The aborted flag does not change the status to Cancelled,
and empty returned action arrays do not prove that no work remains. Historical
Recurrence metadata does not establish a present recurrence on the manual flow.
No request targeted the separate canonical incremental collector.

## Supported-operation assessment

The exposed MCP server provides both single-run cancellation and bulk
cancel_all_runs. The earlier T7 statement that only ordinary cancellation was
exposed is therefore narrowed by this current inspection. No separate force-terminal
operation is exposed by these inspected cancellation paths.

The retained installed source shows:

- cancelRun submits the ordinary per-run POST and returns an acknowledgement;
  its cancelled=true field is not terminal readback.
- cancelAllRuns tries Dataverse CancelAllCloudFlowRuns for a workflow record.
  Its fallback selects only Running/Waiting runs and issues ordinary per-run
  cancellation. It does not select the present Cancelling handles in that fallback.
- A bulk acknowledgement or attempted/cancelled count therefore cannot establish
  a final status for this pair. No cancellation call was issued during D6.

[Microsoft's bulk-cancellation guidance](https://learn.microsoft.com/en-us/power-automate/how-tos-bulk-resubmit)
describes Running/Waiting cancellation, asynchronous state transitions and final
canceled-state verification. Its conditional descriptions of off-flow queues do
not establish the cause of this incident or authorise turning on the quarantined
flow. [Stopping a flow](https://learn.microsoft.com/en-us/power-automate/disable-flow)
is a distinct control from completion of existing runs. No changed state, capacity,
licence or tenant setting is selected to force a different result.

## Completion requirements and exact unblock condition

| Requirement | Evidence / disposition |
|---|---|
| Retain enforced quarantine without changing the current collector | Proved at the selected legacy target: Stopped, manual-only, definition/references preserved. No canonical collector request or mutation. |
| Resolve both exact historical executions | Unproved: both still Cancelling/isAborted=true/no endTime. |
| Supported incident disposition if normal terminal receipts are unavailable | Missing: no authoritative service-resolution record or newly supported operation for this exact state was supplied. Tool acknowledgements, local labels, deletion and recreation are not substitutes. |
| Preserve evidence, scope and handover | Private current snapshots, action-metadata responses, source excerpt/fingerprint and hashed incident handoff retained. No external message or support case created. |

Resume only on a relevant service-state change for the same handles or a supported
service-resolution record/operation covering this incident. Consume that evidence
once and retain the exact outcome. Do not repeatedly poll unchanged receipts,
re-cancel the already-aborted pair, activate the legacy flow, or submit another
provider crawl merely to manufacture a terminal result. No monitoring job or
future observation schedule was created.

## Ownership and terminal source handoff

Current D6 evidence owner: chat `01a1b0e1-ed96-7002-afaf-d16d0893be8a`, managed
worktree `<workspace>/.codex/worktrees/rims-d4-recovery/chhhs-research-publications`,
branch `codex/rims-d6-legacy-crossref-20261106`. Native scope is the exact read-only
legacy flow/two-run investigation. Previous T7 mutations remain with their native
owner; no existing one-send journal was reopened. The current D6 reads returned
successfully. The historical service handles remain unresolved; this does not
create a local process or a newly submitted operation to poll.

D5 is superseded as the active assignment. Its terminal source/documentation
checkpoint is d47c675b; its private bindings/journals remain here, its digest
remains Stopped/send gate false at that accepted checkpoint, and its delivery,
genuine-event and Loop-policy boundaries remain unresolved. No missing business
input is assigned a new owner by this handoff. Other native/authentication scopes
and existing schedules are preserved. RMD-05 remains pending for 1 December.

Private evidence: private/ops/d6-legacy-crossref-20261106/, including
incident-handoff.json and verification.json with seven input hashes. Raw native
IDs, run handles and snapshots are excluded from tracked documentation. This is
a scoped source packet for the existing integrator, not main integration.
Documentation-only changes use Conductor/link/diff validation and reuse accepted
runtime checks; no native terminal recovery or whole-track acceptance is claimed.
