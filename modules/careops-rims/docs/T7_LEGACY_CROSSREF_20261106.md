# T7 legacy Crossref terminal disposition — 6 November 2026

T7 selects the existing quarantined Crossref notice incident: finish with exact
terminal receipts or a supported disposition. No restart/replacement is selected.
The canonical incremental collector and its accepted evidence remain separate.

Explicit T7 selection authorised a bounded exact read. Both retained historical
runs still return Cancelling with isAborted=true and no terminal end time. Their
October Recurrence metadata is historical. Current exact definition readback is
Started with a manual Request trigger and no current recurrence. Quarantine is
a retained usage/disposition constraint, not a claim that the native state is
Stopped. No flow state, trigger, schedule, definition or connection changed.

At that T7 checkpoint, the inspected single-run tooling exposed normal cancel_run, not a force-terminal operation. The later D6 inspection below also identifies a bulk-cancel path; neither establishes terminal completion.
Repeating cancellation of already-aborted runs would not establish terminal
disposition and is not selected. Do not delete/recreate the flow, restart runs,
fabricate an end time or relabel Cancelling as Cancelled. The incident remains
open pending genuine service terminal state or a separately evidenced supported
resolution. No native job is newly submitted by this lane.

Private exact current flow and run receipts: private/ops/t7-crossref-disposition-20261106/.
Current source owner is chat 01a1a944-3a20-75a1-b8a1-7da8910be886 in
<workspace>/GitHub/RIMS/flow-conductor-reconciliation-20261105. T6 remains
held on its separately recorded 429 condition; T7 does not progress that queue.
Recheck only after a relevant service-state/input change or explicit disposition
investigation. Existing schedules preserved; **RMD-05 pending 1 December**.


## Native quarantine enforced — 6 November 2026

The explicit T7 implementation selected the supported stop operation for the
retired manual-only entry point. Exact preimage verified its identity, Started
state, Request trigger and absence of recurrence. One disable_flow call succeeded;
subsequent exact readback verifies **Stopped**. No run was started, cancelled
again, resubmitted or deleted. The canonical incremental collector was untouched.

The saved definition is equal after excluding only service-generated
`authentication: "@parameters('$authentication')"` annotations (33 in preimage,
absent in stopped readback). Connection references are exactly equal. The
installed operation issues only POST to the existing flow's stop endpoint;
no definition update was submitted. Initial strict comparison detected those
annotation differences; focused comparison resolved them without another mutation.

Both historical runs were read after stopping: still Cancelling, isAborted=true,
with no endTime. **Stopping enforces quarantine; it does not prove terminal run
resolution.** Microsoft documents that turning off a flow prevents new runs but
pending runs continue separately: [supported flow controls](https://learn.microsoft.com/en-us/power-automate/disable-flow).
The installed cancellation operation is the ordinary run cancel endpoint, not a
force-terminal operation; its response is an acknowledgement, not terminal proof.
No repeated cancellation, deletion, restart, client change or external contact
is selected. T7 remains incomplete pending genuine terminal receipts or a
supported resolution of the retained historical incident. Recheck on a relevant
service-state/input change; do not repeatedly poll unchanged receipts.

Private preimage, stop acknowledgement, final definition and two post-stop run
receipts are retained beside quarantine-acceptance.json in the existing T7 private
directory. This is a native progress checkpoint, superseding the earlier Started
observation above. Current source/native owner remains this chat and checkout;
no submitted operation remains in flight. Existing schedules are unchanged;
**RMD-05 remains pending the natural 1 December event**.

## D6 exact incident investigation — 6 November 2026

[Current D6 evidence and capability correction](D6_LEGACY_CROSSREF_RESOLUTION_20261106.md)
confirm the same Stopped/manual quarantine, definition and connection references.
Both exact historical runs remain Cancelling/isAborted=true with no endTime;
each action-metadata read returns an empty array, which is not terminal proof.
The exposed server also supplies cancel_all_runs through Dataverse with a
Running/Waiting per-run fallback. It is not an inspected force-terminal operation
for the present already-aborted pair, and no repeat cancellation was submitted.
Private incident snapshots/hashes are retained; no external case/contact, restart,
flow edit or new monitor occurred. D6 remains incomplete pending genuine terminal
readback or an authoritative supported service-resolution record.
