# FS-04.3–4.5 runtime attempt — 25 October 2026

Current review — 28 October 2026: [implementation audit](review-implementation-audit-20261028.md). The one-Capture contract is ratified and exactly reconciled. Native cancellation/replay of a complete association does not prove recovery of a new incomplete write set. A new Default-environment isolated graph is saved/read back with three matching Connected bindings, Stopped, alerts Off, zero runs and no checker errors. Prepare an independent fixture/receipt namespace and lease before activation/run; the copied source lease is consumed. The older Developer policy block is target-scoped. Full FS-10 closeout and archive remain open.

## Result

The selected existing flow was freshly read through its assigned CLI/native
route before the browser attempt. The flow definition was the cloud-observation
graph, with exact graph bindings and creator verified, actual owner failure
alerts Off, and seven prior terminal runs preserved. The guarded flow enable
completed; exact native readback confirmed Started before opening the Power
Automate Run form.

The manual Run form exposed the selected source key and optional
`resumeRunId`. Selecting the source-key option did not complete within the
browser operation bound. A fresh snapshot showed the option still expanded and
the form unchanged. The final Run action was not submitted, so this attempt
created no new run or receipt and supplies no new runtime, replay, or human-edit
preservation evidence.

The flow was returned to Stopped through the existing one-send guarded CLI
route. Exact post-stop readback confirmed the same cloud graph, bindings and
creator; actual owner alerts remained Off; and the same seven prior runs and
their terminal statuses were preserved. Private preflight and mutation receipts
are retained under `.local/fs04-integrated-20261025/native/run3/`.

## Acceptance limits

- FS-04.3 remains partial: this attempt did not execute the selected acquisition.
  The saved cloud-observation graph persists one observation receipt but does
  not capture/extract the authoritative HTML page, acquire its document in the
  same producer run, or persist the three-member association commit/checkpoint.
- FS-04.4 remains partial: prior cloud-observation evidence includes explicit
  resume and source-record guards, but this attempt did not replay an input or
  perform a before/after native human-edit comparison. No human-edited record was
  changed or simulated.
- FS-04.5 remains partial: the browser Run form was reachable, but this attempt
  did not submit it or navigate to a new result. Existing web-resume evidence in
  [cloud source observation](../../../docs/cloud-source-observation.md) is scoped
  to the cloud-observation graph and does not qualify an integrated producer.
- The exact source-key selection stalled. Do not treat this unchanged UI action
  as a successful invocation. Resolve the form/control issue or use a materially
  improved supported invocation route after the integrated producer definition
  is available.

FS-03.2–3 and catalogue-owner confirmation in FS-02.2 remain prerequisites to
calling this the first complete acquisition. The flow is left Stopped, with no
schedule or alert enabled.

## Updated native on-demand attempt — 27 October 2026

After the selected-page branch was integrated and exact native readback passed,
one manual invocation of the existing flow was submitted through FlowAgent. The
page stage probe returned `NotFound`; the
standard OneDrive `CopyFile` then returned HTTP 200, and bounded polling found
the staged page. Native content readback and the supplied-byte hash script
matched the retained page's 324,072-byte SHA-256 pin. Stable `Id`, `ETag`, size
and file-kind metadata were verified before and after hashing.

The run deliberately terminated at `PageLinkOrRequestedURLMismatch`: the unique
page href contains `/additional//`, while the selected fixed-source request
contains `/additional/`. The PDF transport, association transaction, catalogue
write and relationship handoff were not reached. This qualifies the page URL
copy/read/hash route and its fail-closed binding guard; it does not pass
FS-04.3's full page-plus-document/association requirement or FS-04.4 replay and
human-edit preservation. The browser operator path and result navigation have
not been exercised for this augmented graph, so FS-04.5 remains open. The flow
was stopped after the run; exact current state is Stopped, owner failure alerts
Off, and its saved definition still matches the candidate. Receipts:
[`native run`](../../../.local/fs03-page-native-20261027/native-run-receipt.json),
[`native readback summary`](../../../.local/fs03-page-native-20261027/native-readback-summary.json).


### Exact-target state recheck — 27 October 2026

The same flow and last run were re-read through FlowAgent at 05:33:10Z. The
flow remains Stopped and owner failure alerts remain Off. Action history confirms
page copy, content read and hashing succeeded; the URL-binding hold was reached;
the PDF transport and all association/observation persistence actions were not
reached, and no catalogue or relationship write occurred. This is a fresh
state/history reconciliation, not new acceptance evidence or permission to
repeat the unchanged invocation. See the private
[`native state recheck`](../../../.local/fs03-page-native-20261027/live-native-state-recheck-20261027T053310Z.json).

### In-app browser navigation attempt — 27 October 2026

A direct in-app browser navigation to the exact flow details URL timed out
before the page loaded. The Run form was not reached and no invocation was
submitted. This adds no runtime or operator evidence; the supported browser
route remains unqualified. No native flow state changed.

## Updated graph native persistence and browser replay — 27 October 2026, 11:13–11:28 UTC

After rereading the selected Publication/Edition/Capture rows and the current
original/staged file pins, the updated graph ran once through FlowAgent. Run
`PRIVATE-NATIVE-RUN-0005` completed Succeeded and created the
deterministic observation plus create-only association claim, occurrence and
commit. Stable native metadata/content/metadata reads verified the claim,
observation, occurrence and commit pins and hashes; the original capture and
catalogue/relationship rows were not changed. The staged page and PDF already
existed, so their copy actions did not fetch new bytes. The producer report
keeps `fullAcquisitionQualified=false` and `checkpointAdvanced=false`.

Direct replay `PRIVATE-NATIVE-RUN-0006` completed Succeeded. Its
observation/association create actions were skipped and the existing commit
was verified. The later web replay used the native Power Automate Run form with
the same selected source key and origin run ID. The UI confirmed submission;
after refreshing the flow details page, run
`PRIVATE-NATIVE-RUN-0007` displayed `Succeeded` (11:24:52–11:26:23Z).
Its producer report says `created=false`, `resumed=true`, zero catalogue rows
changed, zero original captures created and checkpoint not advanced. The
association report says `state=replayed`, `associationCommitVerified=true`,
and zero catalogue/original-capture writes. A final native read returned the
source flow to Stopped with failure alerts Off; the browser page reloaded to
show Status Off and the successful run in history. Private sanitized receipt:
[`web replay readback`](../../../.local/fs03-selected-url-20261027-r1/web-replay-readback-20261027.json).

FS-04.5 is complete for bounded web replay and result navigation. FS-04.3
remains partial because the successful runs reused existing stage files and
prove no fresh PDF acquisition. FS-04.4 remains partial because no native
human-edit before/after comparison or interrupted-claim run was made. This
evidence does not qualify broader catalogue coverage, owner field-boundary
acceptance, checkpoint advancement or clinical applicability.

## No-resume manual run — 27 October 2026, 11:53–11:54 UTC

After enabling the existing source-owned manual-only flow for one bounded
invocation, run `PRIVATE-NATIVE-RUN-0008` completed Succeeded with
`sourceKey=nsqhs-second-edition-2021` and no resume ID. The page output confirms
the requested PDF URL exactly equals the link on the page, but uses the existing
page stage from 05:20Z. It records `uploadAttempted=false`,
`nativeAcquisitionQualified=false`, no final source URL and unverified redirects;
the PDF upload action was skipped. The new run-specific observation was saved,
the existing association commit was verified, and the report records zero
catalogue changes, zero original-capture creations and no checkpoint advance.
The flow was stopped immediately after the run and native readback confirms
Stopped with alerts Off. This narrows the remaining URL-binding issue but does
not qualify a fresh page/PDF transfer, provenance, human-edit preservation or
interrupted-claim recovery. Private sanitized receipt:
`.local/fs03-selected-url-20261027-r1/no-resume-run-readback-20261027.json`.

### Current in-app operator and native-state recheck — 27 October 2026, 12:07 UTC

The existing Codex in-app Power Automate details tab was read without changing
the flow. It showed the exact source flow `PRIVATE-NATIVE-BINDING-0081`
as `Off`, with the Run button disabled, and displayed the four current successful
run-history entries plus the earlier `PageLinkOrRequestedURLMismatch` failure.
The bounded FlowAgent reads independently returned native state `Stopped`, the
three existing Standard connection references, and the same newest run
`PRIVATE-NATIVE-RUN-0008` as `Succeeded`. The exact browser replay
`PRIVATE-NATIVE-RUN-0007` remains visible as `Succeeded` in the
history. This refresh confirms the manual-only flow remains stopped and that
FS-04.5's prior web replay evidence is still visible; it does not change the
FS-04.3 acquisition or FS-04.4 human-edit/interruption gaps. Failure-alert
subscription state was not part of this refresh. Sanitized private receipt:
`.local/fs04-ui-current-20261027-v1/source-flow-current-ui-readback.json`.

## M365 CLI native acquisition and replay — 27 October 2026, 12:32–12:58 UTC

The M365 CLI run list exposed failed run
`PRIVATE-NATIVE-RUN-0004`. Its page and PDF `CopyFile` actions both
succeeded and their native supplied-byte hashes matched the exact pins, but the
run stopped before persistence because the staged OneDrive ID/ETag guard was
bound to the prior stage object. The local defect was that the builder compared
the OneDrive stage ETag with a separate SharePoint source-occurrence ETag. The
source occurrence has its own exact SharePoint version read and remains guarded.

After the seven targeted guard expressions were updated and exactly read back
through the M365 CLI, `m365 flow run resubmit` succeeded as
`PRIVATE-NATIVE-RUN-0009`. It reused and verified the newly acquired
page and PDF stage bytes, saved the run observation and association receipts,
verified the selected record/source/claim context and left catalogue rows and
checkpoint state unchanged. A second CLI resubmission completed as
`PRIVATE-NATIVE-RUN-0010`. Both runs use the same replay key; each
has its own run-specific observation and occurrence/commit receipt. Their
occurrence keys differ because the event identity includes the run ID.

The follow-up CLI readback confirms all three selected catalogue rows are
unchanged and Proposed, both run receipts set `checkpointAdvanced=false` and
`fullAcquisitionQualified=false`, and the source flow is again Stopped with
failure alerts Off. The two success receipts still report
`nativeAcquisitionQualified=false`, `finalSourceURL=null`, unverified redirects
and unauthenticated source provenance. No human edit was injected or compared,
and interruption after a durable claim was not simulated. Thus the staged
transfer/hash, producer save, manual execution and same-key replay are evidenced;
full source qualification and FS-04.4's remaining human-state/recovery checks
stay partial. No schedule or email was enabled. Private exact CLI receipt:
`.local/fs03-fresh-transfer-20261027-v1/native-acquisition-cli-readback-20261027.json`.

## CLI resumed observation replay — 27 October 2026, 13:00 UTC

The exact M365 CLI run readback for `PRIVATE-NATIVE-RUN-0011`
shows a Succeeded run with 282 action entries and no failed actions (73 were
Skipped). `Report_persisted_observation` says `created=false`, `resumed=true`,
with origin `PRIVATE-NATIVE-RUN-0010`. The association report says
`state=replayed`, verifies the existing commit, and records zero catalogue
changes, zero original captures and `checkpointAdvanced=false`. M365 CLI reads
after the run of all three bound catalogue items matched their RecordJSON
SHA-256 preimages and PayloadSHA256 values; every row remains Proposed.

The flow is currently Stopped with alerts Off, the existing manual trigger and
three existing Standard references. The resume transport report still records
`finalSourceURL=null`, unverified redirects, no native/full acquisition
qualification and no authenticated provenance. This closes the duplicate-free
same-observation resume evidence only. It does not prove a controlled
interruption after durable claim or preservation of human edits. No schedule,
email, catalogue update, original-capture creation or checkpoint advance
occurred. Sanitized exact CLI evidence: `.local/fs04-cli-resume-replay-20261027-v1/native-run-replay-cli-readback.json.


## Fresh page transfer and probe visibility — 28 October 2026

The one-invocation qualification `PRIVATE-NATIVE-BINDING-0004` copied the page and completed its bounded poll, copied and hashed the PDF, then evaluated `Require_context_initial` false. The initial 404 was the expected pre-copy probe, not the failure cause; association persistence was skipped. Exact CLI post-run readback confirmed zero catalogue changes, no capture creation, no checkpoint advancement and the source flow safely Stopped with alerts Off. The qualification lease is consumed. FS-04.3 remains partial: the corrected path is saved/read back, but the second isolated run failed at OneDrive CopyFile HTTP 502 before page polling or PDF acquisition. Both leases are consumed. Replay/human-edit acceptance remains separately open. See [task-level probe hold](fs03-fresh-transfer-probe-hold-20261028.md) and private [sanitized run summary](../../../.local/fs03-fresh-transfer-20261028-v1/failed-run-sanitized-summary.json).


## Corrected context guard, second isolated runtime — 28 October 2026

The M365 CLI readback confirmed the corrected report metadata path in the exact flow and all five initial/association context guards. The one manual invocation `PRIVATE-NATIVE-RUN-0003` failed before that guard: OneDrive `CopyFile` returned HTTP 502/inner 500 `BadGateway: Failed to download file from source URL`. The initial 404 was the expected absent pre-copy stage. Page copy did not complete; readiness poll, PDF acquisition/hash and association persistence were not reached. Exact post-run M365 CLI readback confirms no stage object, catalogue change, original capture or checkpoint; source flow Stopped, alerts Off. The one-use lease is consumed. FS-04.3 remains partial pending a materially justified Standard source-transfer route qualification, then a new unique target and preflight. The guard correction itself is saved/read back but not runtime exercised past the page-copy step. See [context hold](fs03-fresh-transfer-probe-hold-20261028.md) and private [sanitized run summary](../../../.local/fs03-native-context-fix-20261028-v1/native-run-sanitized-summary.json).

## Later manual retained-stage run — 28 October 2026

Exact M365 CLI `flow run get` verifies manual run `PRIVATE-NATIVE-RUN-0012` Succeeded. It exercised the integrated producer against an isolated stage containing copies of the already retained page/PDF bytes, persisted its observation/association and passed exact native readback. The same-key replay verified the existing commit and made zero writes. This adds on-demand stage-reuse and replay evidence. It does not close FS-04.3 because no fresh source request or redirect/provenance evidence was obtained (`uploadAttempted=false`, `finalSourceURL=null`, `redirectsVerified=false`, `fullAcquisitionQualified=false`). The separate fresh transfer attempt failed at OneDrive `CopyFile` with HTTP 502/inner 500 before page/PDF acquisition. FS-04.4 human-edit preservation remains untested, and the operator web path is still a separate qualification. See [task-level result](fs03-stage-reuse-replay-result-20261028.md) and [fresh-transfer hold](fs03-fresh-transfer-probe-hold-20261028.md).

## Direct source availability check — 28 October 2026, 23:10Z

The exact selected Capture assertion URLs were fetched by a read-only CLI HTTP
route. The page and exact double-slash PDF each returned HTTP 200 with no
redirects; both current hashes and byte counts match the retained pins. This
isolates the observed OneDrive `CopyFile` 502 from a general source URL
availability failure, but it does not establish the connector's cause or
qualify native flow acquisition. No files were saved or uploaded. FS-04.3
remains partial, with native provenance/full acquisition flags false. See the
[private sanitized receipt](../../../.local/fs03-direct-source-read-20261028-v1/summary.json).

## Source-route eligibility refresh — 28 October 2026, 03:10–03:11Z

Exact environment metadata confirms the existing Standard OneDrive and SharePoint connections. Targeted URL-operation discovery found no new connected Standard fetch route; the existing OneDrive `CopyFile` transfer failure remains unresolved, and the Standard Plumsail candidate has no connection. This provides no basis for another native invocation or a changed source route. FS-04.3 stays partial; previously qualified retained-stage replay and web invocation do not establish fresh acquisition. See private [route recheck](../../../.local/fs03-connected-standard-route-recheck-20261028-v1/summary.json).

## FS-04.4 interruption and recovery reconciliation — 28 October 2026, 03:22Z

The later durable-claim interruption evidence is separate from the older stage-reuse notes above. Exact M365 CLI reads confirm interrupted run `PRIVATE-NATIVE-RUN-0013` is Cancelled and recovery run `PRIVATE-NATIVE-RUN-0014` is Succeeded. The retained action-level receipt shows claim read/guard succeeded, new observation/occurrence/commit were skipped, and recovery reused the existing observation/commit with zero catalogue/original-capture/checkpoint writes. Same-key replay and this bounded recovery subcriterion are evidenced. Native human-edit preservation is still untested, so FS-04.4 remains partial; fresh page/PDF acquisition remains separately partial under FS-04.3. See the [current status recheck](../../../.local/fs04-interruption-recheck-20261028-v1/summary.json) and [action-level receipt](../../../.local/fs04-interrupted-claim-20261027-v1/native-interruption-recovery-cli-readback.json).
