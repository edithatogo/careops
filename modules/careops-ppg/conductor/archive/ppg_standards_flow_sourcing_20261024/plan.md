> **Archived closeout — 29 October 2026:** The user accepted completion of the bounded one-Capture assisted no-write pilot. Existing source and native evidence remains dated. Future-write qualification and automated website sourcing are unimplemented follow-on work on the [roadmap](../../../docs/roadmap.md#power-automate-sourcing-follow-on--deferred). Already-uploaded PDFs are assumed correct at this stage without website comparison; this is not clinical or source-authority acceptance. The original task statuses below are preserved as historical evidence.

# Executable plan — Power Automate standards sourcing

## Current delivery decision — 29 October 2026

The user selected assistant-operated source downloads and the existing CLI as
the practical starting point, deferring automated website sourcing to the
roadmap. This decision supersedes earlier mandatory native website-download
acceptance in the historical phases below. Do not mark those automated tasks
implemented: retain their exact partial evidence and holds as deferred follow-on.
The current deliverable is the bounded FS-11 assisted acquisition/handoff below,
followed by reconciliation and review of its actual outcomes.

The user subsequently directed that PDFs already uploaded be assumed correct at
this stage, without checking them against publisher websites. Remove that
comparison and its fresh-page snapshot from the current plan; retain prior dated
evidence and failed reads as history. This is an operational assumption, not a
new verification, acceptance of clinical applicability, or permission for new
native writes. Future write safeguards remain separate.

- [x] **FS-11.1 — Scope and source:** retain the ratified one-Capture pilot and
  its dated evidence. Under the user's direction, already uploaded PDFs are
  assumed correct at this stage without website comparison. No new source check
  or fresh webpage snapshot is required for that assumption.
- [~] **FS-11.2 — Destination and effects:** with the existing native-file and
  catalogue owners, qualify the exact existing SharePoint destination, current
  permissions and notification effects, create-only behavior, collision handling
  and recovery. Existing catalogue mutation and authentication holds remain.
- [x] **FS-11.3 — Assisted acquisition and handoff:** the selected PDF was
  downloaded and matched to the already retained SharePoint original. Exact
  identity/version/byte readback, selected Capture records and viewer handoff
  are evidenced in the [task checklist](task-checklist.md); no new save was
  necessary. Any future write still requires its operation-specific gates.
  Preserve existing files, records, human state and prior versions; do not retry
  an uncertain mutation blindly.
- [x] **FS-11.4 — Bounded no-write pilot closeout:** demonstrate duplicate-free replay or
  verify reuse of the existing exact capture, reconcile the catalogue consumer,
  document the assistant-operated procedure and limitations, and review/fix the
  bounded result. No schedule, email, native website flow or broader cohort is
  implied. Record any unresolved destination/write issue rather than closing it.

Historical review: [28 October implementation audit](review-implementation-audit-20261028.md). The Developer policy hold applies to its own target. Cancellation/replay of complete state alone did not qualify incomplete-new-write recovery; the later [bounded producer-created claim recovery](fs04-processing-claim-recovery-review-20261029.md) is separately qualified. The subsequent accepted closeout is limited to the no-write pilot; broader technical qualification remains deferred.

Execution boundary: [CLI first, internal browser fallback, existing permissions,
standard connectors only; no premium licence or Copilot dependency](../../workflow.md#current-execution-constraints--25-october-2026).

Local setup FS-00, the bounded FS-02 contract and FS-05 RSS recovery are complete.
FS-01, FS-03–04, FS-06–07 and FS-09–10 remain partial. FS-08 is complete as
explicit optional-channel disposition, not adapter implementation. The
[task-level continuation checklist](task-checklist.md) records numbered completed
increments, remaining acceptance tasks, evidence and CLI execution order. Follow
[workflow](../../workflow.md) and the
[cross-track delivery order](delivery-order.md). Existing object owners retain
their targets. Every task records exact invocation, private receipts and outcome.

## Phase 0 — CLI bootstrap and focused harness

- [x] Task FS-00: Prepare standard-only execution. Output: reproducible preflight and [bootstrap runbook](bootstrap-and-harness.md).
  - [x] Verify actual repo-local Python 3.15.1 and existing CLI availability without replacing environments.
  - [x] Reuse the established browser-authenticated Agents Toolkit CLI connection; prove a bounded workbench site read without another login.
  - [x] Add and execute offline definition checks rejecting unsupported connectors, indirect actions, automatic triggers and unsafe overwrite settings.
  - [x] Record standard-only acquisition candidate, failure fallback and distinct local/native acceptance gates.

## Phase 1 — Minimal contract and exact capability

On 29 October the user confirmed there is no Power Automate Premium entitlement
for this workload. Power BI Premium is a separate product entitlement and does
not provide Premium Power Automate connectors. The scoped Premium HTTP option is
therefore unavailable under the current licence; do not treat a policy check,
draft, trial prompt or Power BI entitlement as permission to use it. The exact
HTTP/SharePoint policy remains unverified. No purchase, licence assignment,
trial activation or policy change is implied; see FS-01.4 in the task checklist.

- [~] Task FS-01: Reconcile source and native capabilities. Input: discovery report and existing definitions. Output: exact route/ownership matrix.
  - [x] Re-read the bounded RSS, sitemap and selected NSQHS publication/page inputs with source/time/hash evidence; see [FS-01.1–1.2](task-checklist.md), [discovery qualification](../../../docs/nsqhs-discovery-qualification-20261025.md) and the [direct source-byte recheck](../../../.local/fs03-direct-source-read-20261028-v1/summary.json). Full publisher-catalogue coverage remains outside this bounded task.
  - [x] Read the selected flow definitions/connections, native registers and surveillance helpers; distinguish flow acquisition from existing-capture reuse and stored-record validation. The exact source and target boundaries are recorded in the [task checklist](task-checklist.md) and [FS-03 status](fs03-producer-status.md).
  - [~] Verify account/resource access and operation-specific connector behavior without changing shared auth. The retained CLI account and source-flow read work; native OneDrive `CopyFile` failed 502, the alternate connected Standard route search is bounded, and isolated Developer access/DLP remains held. Full connector enumeration was `ResponseTooLarge` with no partial result; do not claim blanket entitlement or route coverage. See the [route audit](../../../.local/fs03-connector-route-audit-20261028-v1/summary.json) and [FS-09 review](fs09-native-restore-web-review-20261025.md).
  - [x] Record existing-flow ownership, operation-specific blockers and supported fallback boundaries. Under the historical automated-flow scope, direct CLI source reads did not qualify native flow acquisition. The user's 29 October decision instead selects assisted downloads and the existing CLI for the current [FS-11 delivery](#current-delivery-decision--29-october-2026); its operation-specific gates still apply. No unchanged URL-copy retry, new connection, premium connector or alternate-client permission probe is authorized.
- [x] Task FS-02: Agree the minimal consumer contract for the human user-ratified one-Capture pilot. Existing EC-01/02 identity/field ownership and fresh exact three-record readback match; broader representation coverage is separate. See [contract](fs02-contract.md) and [review audit](review-implementation-audit-20261028.md).
  - [x] Ratify the selected one-Capture cohort, exact double-slash URL and source-receipt-only field boundary. The human user has ratified the pilot; the EC-01/02 contract and fresh native key/hash readback resolve technical ownership. No additional human approver or full-T1 denominator is required for this bounded contract.
  - [x] Map observation, deterministic claim, run occurrence, commit, checkpoint hold, human-edit protection and read-before-resume. Native creation/replay verifies the existing observation and association commit. A 27 October exact M365 CLI test also cancelled a run after durable claim read/guard, confirmed observation/occurrence/commit actions skipped, then resumed successfully from the existing observation/commit. Native human-edit preservation is user-deferred; incomplete-new-write recovery remains open FS-04/07 work. See [FS-02 contract](fs02-contract.md).
  - [x] Bind the existing selected-capture handoff as the only reuse-only proof candidate and verify deterministic receipt output. Do not substitute the partial N12 cohort or select a new item. This does not approve broader catalogue population or clinical applicability. See [FS-02 contract](fs02-contract.md).
  - [x] Reconcile existing focused fixtures for unknown edition, duplicate identity, relative links, redirect non-inference, malformed metadata, error-page-as-200 refusal and conflicting human state. See the test map in [FS-02 contract](fs02-contract.md); this does not prove integrated producer behavior.

## Phase 2 — First useful acquisition flow

- [~] Task FS-03: Prepare bounded on-demand flow acquisition. Input: FS-01/02. Output: reviewed deployable definition and needed parsers.
  - [x] FS-03.1: Retain the implemented combined transport/hash graph and exact native readback. See [integrated acquisition](../../../docs/integrated-acquisition.md). Remaining original requirements below close through FS-03.2–4 in the task checklist.
  - [~] FS-03.2–3: The claim/occurrence/commit graph is integrated. Failed run `PRIVATE-NATIVE-RUN-0004` transferred and hashed both stage files, then held on an incorrect cross-service ETag comparison. Seven stage-identity expressions were corrected and exactly read back through CLI. Resubmissions `PRIVATE-NATIVE-RUN-0009` and `PRIVATE-NATIVE-RUN-0010` succeeded; resume run `PRIVATE-NATIVE-RUN-0011` reused the existing observation, verified the existing association commit and wrote no duplicate catalogue row, original capture or checkpoint. Exact post-run CLI reads confirm all three rows match their bound RecordJSON hashes and remain Proposed. The later 13:25Z run `PRIVATE-NATIVE-RUN-0014` separately proved read-before-resume after a durable-claim interruption, with exact catalogue preimage checks and no duplicate writes. Native human-edit preservation is user-deferred; native incomplete-new-write recovery remains open. The selected URL/hash pins match; `finalSourceURL=null`, redirects/source provenance remain unverified and `fullAcquisitionQualified=false`; FS-03.3 stays partial. FS-02.2 is complete for the user-ratified pilot. See [FS-03 status](fs03-producer-status.md), [resume replay readback](fs03-resume-replay-readback-20261027.md) and private [exact CLI readback](../../../.local/fs04-cli-resume-replay-20261027-v1/native-run-replay-cli-readback.json).
  - [x] FS-03.4: The integrated candidate passed focused checks and was saved/read back on the source-owned flow. The seven-expression stage-identity correction was previewed and applied through the qualified targeted edit route because M365 CLI has no flow-definition update command; exact CLI readback matched all seven values, with owner, trigger and three connection references preserved. The current-pin candidate is also applied and exactly read back on the isolated restore, including 199 bounded paths through its formerly oversized nested source branch. Source flow is Stopped with alerts Off; isolated target remains Stopped. See [FS-03 status](fs03-producer-status.md) and [FS-09 review](fs09-native-restore-web-review-20261025.md).
- [~] Task FS-04: Qualify the first native end-to-end acquisition. Input: FS-03 definition. Output: usable native run, replay and readback receipt.
  - [x] FS-04.1–2: Selected combined transport/hash and association persistence/replay components are qualified; the integrated graph now also created and read back its observation/claim/occurrence/commit. It intentionally does not advance a checkpoint.
  - [x] Save through the supported owned route; read back exact definition, identity, connection references and stopped/manual state before running. The isolated current-pin restore is also fully read back through bounded native paths; see [FS-09 review](fs09-native-restore-web-review-20261025.md).
  - [~] Run the selected real NSQHS case; verify metadata/provenance, item versions, links and downloaded-byte parity. Failed run `PRIVATE-NATIVE-RUN-0004` completed page/PDF copy and matching hashes, then held before persistence. After the targeted ETag guard correction, CLI resubmissions `PRIVATE-NATIVE-RUN-0009` and `PRIVATE-NATIVE-RUN-0010` succeeded. Resume run `PRIVATE-NATIVE-RUN-0011` reused the same observation and verified the same association commit; its fresh post-run reads matched all three selected catalogue row preimages exactly. The row states remain Proposed. Still partial: the resume report says `nativeAcquisitionQualified=false`, `fullAcquisitionQualified=false`, `finalSourceURL=null`, redirects and source provenance unverified, and `checkpointAdvanced=false`. See [FS-04 runtime attempt](fs04-web-invocation-status.md), [resume replay readback](fs03-resume-replay-readback-20261027.md) and private [exact CLI receipt](../../../.local/fs04-cli-resume-replay-20261027-v1/native-run-replay-cli-readback.json).
  - [x] FS-04.4: native producer-created processing claim, competing-origin hold, cancellation before observation/association writes, exact-owner missing-write recovery and five-file zero-write replay are qualified. Human edits remain user-deferred. See [native recovery review](fs04-processing-claim-recovery-review-20261029.md).
  - [x] Hand the selected Capture file/evidence to the existing catalogue consumer and reconcile exact consumption through its owner. The exact native file bytes and identity match the selected Capture and the catalogue owner documents the related-records view/PDF-link opening. Capture remains Proposed. The user deferred PPG relationship navigation from this lane to roadmap work; no relationship link is inferred or written. Broader catalogue population stays independent of optional adapters.

## Phase 3 — Discovery and reconciliation adapters

- [x] Task FS-05: Qualify bounded RSS discovery, including native interrupted-new-claim recovery. Input: FS-02 event contract and feed. Output: persistent deduplicated observations with explicit native/fixture boundaries.
  - [x] Retrieve/list actual feed items and retain GUID, URLs, dates, content fingerprint and source receipt.
  - [x] Invoke one retained-snapshot resume with the exact verified key; confirm native pin/content read and successful terminal state.
  - [x] Filter candidate scope, validate official target URLs and deduplicate without assuming pubDate order or full feed history. Native snapshot readback/replay is stable; URL and occurrence behavior is fixture-tested.
  - [x] Test changed old-dated item, duplicate/reordered/conflicting-GUID observations and truncated/empty feed. Exact native observation remains 10 items/46,242 bytes with stable identity/ETag/version; chronology and incomplete-history cases are fixture evidence only.
  - [x] Native snapshot edit hold and RSS-specific newly created claim interruption/resume/replay are qualified. Lost-ack and concurrent-origin fault injection remain fixture-only. See [RSS native recovery review](fs05-native-recovery-review-20261029.md).
- [~] Task FS-06: Qualify sitemap and authoritative-index reconciliation. Input: FS-02 scope and FS-05 signals. Output: complete selected-scope inventory/delta.
  - [x] Read back and safely parse the native sitemap index; confirm eight declared child URLs.
  - [~] Acquire and verify required child maps through the native flow with namespace/pagination/count accounting; checkpoint only complete scope. Held on FS-01.4 after the latest route returned `TransferNotVerified`; no unchanged request was retried.
  - [x] Reconcile scoped HTML resource/advisory indexes and selected publication URLs; preserve occurrences and report pagination incompleteness without inferring omissions as withdrawals.
  - [x] Test failed child retrieval, parser/layout change and missing RSS backstop; refuse false removal/withdrawal or complete-coverage claims. Failure branches use fixtures.
- [~] Task FS-07: Qualify merged change and capture processing. Input: FS-04/05/06. Output: deduplicated changes and resumable native updates. The focused local review is recorded in [FS-07 evidence and review](fs07-merge-recovery-review-20261025.md).
  - [~] Merge signals by stable identity while retaining source provenance; verify authoritative page/content before applying metadata changes. Local occurrence-preserving merge/bridge and focused fixtures pass; retained official page/PDF content and selected-capture byte consistency are corroborated. The user-selected exact double-slash page-linked PDF URL is bound and exercised for the bounded pilot in the source flow. The pilot identity/field boundary is ratified and verified; broader cohort acceptance remains open; exact URL matching does not imply redirects or catalogue identity. See the [FS-07 review](fs07-merge-recovery-review-20261025.md).
  - [~] Exercise changed bytes at the same URL, new-edition claim, conflicting human edit and interrupted write; preserve earlier bytes/assertions. Existing component fixtures cover identity/edition, human-state conflict and association interruption cases; integrated producer and native before/after evidence remain open.
  - [~] Verify overlapping-run claim/conflict handling and resume from uncertain outcomes by reading current native state first. Component fixtures cover atomic overlap, uncertain response and explicit reconcile; native overlapping-run and incomplete-new-write recovery remain open; the retained CLI receipt proves cancellation/replay of already complete state only.
  - [x] Record the current-lane relationship scope disposition. The user selected no relationship write in this sourcing lane and deferred extended relationship functionality to the roadmap. This does not claim CR-owner approval that no substantive relationship applies; it closes this lane's decision not to create or navigate a PPG edge. Existing fictional relationship versioning/history/recovery qualification is separate. Future relationship functionality requires the CR owner's exact decision and mapping before any write. No relationship write occurred.
  - [x] Defer feeding proposed affected-PPG leads through version-bound relationships. The user moved extended relationship functionality to the roadmap; accepted baselines and clinical states remain untouched. This is a scope disposition, not implemented relationship processing.

## Phase 4 — Optional channel decisions and core closeout

- [x] Task FS-08: Disposition optional channels. Input: current endpoint/permission evidence. Output: per-channel implementation or explicit deferral decision.
  - [x] Evaluate public newsletter archives as an additional signal without subscribing or opening a mailbox.
  - [x] Record incoming-email prerequisites and API/CSV/XML-export availability. Mark unavailable/unselected options deferred with reasons, not implemented.
  - [x] Add an optional adapter only if the exact supported endpoint and necessary user scope are present; otherwise retain the qualified core route.
- [~] Task FS-09: Qualify recovery and web operation. Input: native definitions, manifests and receipts. Output: recoverable package and exercised operator guide.
  - [~] Refresh the recovery export for the selected SharePoint stage/workbook graph. Older source/component exports remain verified historical evidence; current definition/binding/package pins must be regenerated before closeout.
  - [x] Verify recovery-export ZIP CRC and manifest hashes, and verify every hash again after local isolated extraction.
  - [~] Both retained SharePoint recovery variants and native processing-claim overlap/cancel/resume/replay are qualified; final normal target is Stopped, alerts Off. The final fresh-acquisition graph remains unqualified. See [native recovery review](fs04-processing-claim-recovery-review-20261029.md).
  - [~] Exercise the native web operator path. UI invocation, result navigation and zero-write replay now pass for the retained-byte SharePoint recovery graph; operator proof for the final fresh-acquisition graph remains open. See the [task checklist](task-checklist.md) and [operator guide](operator-guide.md).
- [~] Task FS-10: Close core flow qualification and integrate consumers. Input: FS-01–09 evidence. Output: accepted technical closeout and dependency handoff.
  - [x] Trace all eight core acceptance criteria to bounded evidence; record pass/partial/hold/unmet states without changing acceptance in [FS-10 review](fs10-acceptance-consumer-review-20261025.md).
  - [x] Produce a read-only, occurrence-preserving exact-URL candidate handoff to the catalogue from the prior merge plus fresh sitemap captures.
  - [x] Reconcile the selected existing EC-07/08 Capture and its current consumer path. Exact CLI reads match RecordJSON/PayloadSHA256; the retained 2,794,382-byte file matches the selected source hash, and the catalogue owner documents related-records/PDF-link navigation. The Capture remains Proposed. The user deferred local PPG relationship navigation to the roadmap; no edge is inferred or written. This closes current Capture/file consumption only and does not qualify fresh flow provenance; the bounded FS-02 contract is ratified. See [FS-10 review](fs10-acceptance-consumer-review-20261025.md) and private [current exact CLI receipt](../../../.local/fs-final-recheck-20261028-v2/summary.json).
  - [x] Record optional-channel deferrals and activation state separately; no email or recurring job was enabled in this work.
  - [x] Reconcile plan, metadata, registry, track index, operator guide and handoff to the actual partial state; final FS-10 acceptance and final operator-guide closeout remain open. Records include the resubmitted transfer/replay, the 13:32Z exact target status read, the 13:38Z exact native catalogue export, the 13:40Z exact relationship read, the 13:27Z durable-claim interruption/recovery, exact post-run reads matching all three bound row preimages, the seven-expression stage-identity correction, and the isolated-target policy hold. Source provenance and native incomplete-new-write recovery remain incomplete. Bounded contract and current Capture/file navigation checks are complete; human-edit preservation is user-deferred. Full technical closeout remains open; scheduling, wider catalogue coverage and human applicability remain separate.

Implementation sequencing and harness requirements: [24 October readiness review](../../implementation-readiness-20261024.md).



## Selected native transport replay — 24 October 2026

[Terminal qualification and exact limits](../../../docs/nsqhs-on-demand-replay-20261024.md):
original URL acquisition plus one unchanged-input manual replay succeeded; upload
was skipped and independent native bytes/file ID/version/history remained unchanged.
Flow Stopped, actual alerts Off, graph and bindings preserved. Separate native hash
proof remains valid in its recorded scope. Full FS-04 stays open for integrated
hash/persistence, source URL observability, durable claims and recovery. Original
source owner retains association persistence; This is historical scope; the 25 October discovery increment below is separately commissioned.

## Discovery/persistence increment — 25 October 2026

[Qualification, operator runbook and exact remaining gates](../../../docs/nsqhs-discovery-qualification-20261025.md).
Standard RSS → supplied-data native SHA-256 → create-only native snapshot and
unchanged fresh replay pass: 10 items, 46,242 bytes, one then zero creates, same
ID/ETag/version. Controlled collision refused; separate native copy recovery
passes. These do not close the full FS-04 page/PDF acquisition/association or
FS-09 isolated restore requirements. Native RSS retained-snapshot resume has
succeeded once with the verified snapshot key; missing-snapshot and edited-content/hash-mismatch
holds are now separately qualified in the continuation below. At the time this
dated note was written, the native version/ETag edit and interruption cases were
still open; the subsequent FS-05 continuation below records their outcomes.
Sitemap index readback and parsing succeeded, but native child
acquisition stops at page 1 with the OneDrive connector's 502 download failure.
Fresh bounded CLI captures are retained separately and are not represented as
native connector acquisition. Local 28 focused Python checks pass for sourcing
and the catalogue bridge; earlier 25 Python/16 Node results remain separate.
FS-08 is complete as explicit channel disposition, not adapter implementation.
Both owned flows are Stopped with actual alerts Off. No schedule or mail enabled.

## Task-level reconciliation — 25 October 2026

[Numbered continuation](task-checklist.md) is the current execution map. FS-01.3
is reconciled for the selected RSS target, and native missing-snapshot plus
edited-content/hash-mismatch holds are qualified. FS-01.4 is complete as a
specific hold on native sitemap child transfer after the OneDrive URL-copy 502;
the CLI captures do not qualify flow acquisition. FS-05.3c–5.5 are now reconciled
in the numbered task checklist: native version hold passed, while interrupted
claim/resume is fixture evidence and native interruption remains open. Next:
existing producer persistence/web integration (FS-03.2–4/FS-04.3–5). Keep FS-06.3 deferred while
the sitemap route hold remains; do not rerun the unchanged failing download.
Finish merged
processing, isolated native restore and acceptance traceability under FS-07/09/10.
This is one track with capability areas, not a fixed count of three new flows.
The bootstrap remains complete and component proofs are reused; native receipts
for this continuation are recorded below and in the private run directory.

The retained-snapshot RSS resume run `PRIVATE-NATIVE-RUN-0017` read
the verified pin and saved content and completed the exact-snapshot checks. The
RSS flow was returned to Stopped and its state read back through the CLI. The
sitemap flow's latest failed run `PRIVATE-NATIVE-RUN-0018` received
502 from `S01_Upload_fixed_source` for `sitemap.xml?page=1`; its preceding
`S01_Probe_stage` 404 confirmed that destination was absent. Fresh no-redirect
CLI captures returned all eight child maps, but only page 1 matches the current
flow's pinned bytes/hash. No mismatched bytes were staged and no native catalogue
writes or checkpoints were made. A local isolated extraction verifies every
recovery-manifest digest before and after restore; a native isolated flow restore
and execution remain unqualified. FS-01.4 is recorded as a specific route hold:
the current standard OneDrive URL-copy action returned BadGateway/502 for page 1,
with an inner source-download 500; the stage probe returned NotFound before
transfer. The bounded CLI route retrieves children for discovery only; seven of
eight current pages do not match the flow's fixed hash pins, and CLI output is not
native flow acquisition. No alternative standard external-download route is
currently qualified in this lane. Revisit only after a material route/source
change and reviewed target-specific qualification.

### Sourcing recovery continuation — 25 October 2026

FS-01.3 is now reconciled for the selected RSS target. Repo-local Python 3.15.1,
the retained same-client principal read, exact RSS graph/connection/creator/alert
readback, initial five-run terminal history, personal-library receiver baseline,
destination checks and protected snapshot/script/workbook pins were verified.
Two separate fictional native resume runs exercised the missing-snapshot and
edited-content/stale-key holds. The runs ended Failed by design with
`Hold_RetainedSnapshotUnavailable` and `Hold_FingerprintOrResumeMismatch`
respectively; both skipped snapshot save/report. The fixture pins remained stable,
the protected assets were byte/pin identical, and the RSS flow was returned to
Stopped with exact graph/bindings/creator and seven terminal runs. This does not
exercise the native version/ETag `Hold_SnapshotEdited` branch or interruption
recovery. See FS-05.3a–d in the numbered checklist; private run receipts remain in
the ignored `.local/sourcing-recovery-20261025-v1/` directory.

## Standard URL-source connector index check — 27 October 2026

A fresh read-only FlowAgent connector-index review confirms the selected OneDrive
`CopyFile` / “Upload file from URL” operation is the indexed URL-source action in
that connector; its other matched copy operations take existing drive files. The
SharePoint `HttpRequest` operation requires a SharePoint site dataset. The broader
operation search timed out, so this is bounded capability evidence, not a complete
tenant connector inventory and not proof that no other standard connector exists.
No alternative route was identified or qualified. FS-01.4 remains complete as a
specific hold and FS-06.3 remains deferred; no unchanged 502 request was retried.
See `.local/fs01-standard-route-capabilities-20261027-v1/connector-capability-read.json`.

## Legacy OneDrive URL-copy candidate test — 27 October 2026

The bounded connector-index review surfaced `CopyFile_Old`, an older OneDrive
operation on `/api/blob/copyFile`. A one-run test used the existing manual
source flow, exact page-1 source and assigned stage path, `overwrite=false`,
no connector retry, a fail-closed check if the destination already existed,
and a stop after page 1. The stage probe returned 404. `CopyFile_Old` returned
HTTP 400: its backend interpreted the external sitemap URL as a OneDrive file ID.
The file transfer, hash/parse checks for page 1 and later source scopes were not
reached. The failed action made no successful create request. Page 0 reused an
already-existing staged file.

The flow was temporarily enabled for this single manual Request/Button run, then
returned to Stopped. Exact native readback confirms the original `CopyFile`
action and `S01_Existing_stage` behavior, removal of the test-only stop action,
unchanged trigger/connection references, and alerts Off. No schedule or notification
was enabled. The legacy candidate is not a qualified URL route. FS-01.4 remains
complete as a specific hold on the existing URL-copy 502; FS-06.3 remains deferred.
Do not repeat the rejected legacy request or retry the unchanged 502 route. Evidence:
`.local/fs01-standard-route-capabilities-20261027-v1/connector-capability-read-v2.json`
and `legacy-copyfile-old-route-test.json`.

## Integrated producer replay and isolated-target policy hold — 27 October 2026

The user-selected one-capture exact double-slash URL binding is saved, and the
integrated source flow has one successful native observation/association
creation, a direct replay and a web Run-form replay. The latter
(`PRIVATE-NATIVE-RUN-0007`) completed Succeeded and its exact report
readback verified `resumed=true`, `associationCommitVerified=true`, zero
catalogue/original-capture writes and no checkpoint advancement. These runs
reuse existing staged page/PDF files; the flow explicitly reports
`fullAcquisitionQualified=false`. The source-owned flow is Stopped with alerts
Off.

The current-pin definition was also applied to the isolated Developer restore,
preserving its target connection refs, trigger and Stopped state. Validation
passed; target preflight found 3/3 Standard refs Connected. The initial path
readback matched 11 of 12 root action nodes, so the remaining source-selection
branch was decomposed into 199 bounded native paths. All 199 match the saved
candidate exactly; the other root actions, root fields, trigger and connection
references also match. Publish returned 403 because the target environment
policy blocks SharePoint `HttpRequest`; no run exists. Its failure-alert
subscription reads enabled, so retain Stopped state. No policy or notification
workaround was attempted. Current private receipts:
`.local/fs03-selected-url-20261027-r1/web-replay-readback-20261027.json` and
`.local/fs09-native-restore-20261027-v1/update-and-policy-hold-20261027.json`.

The next eligible work is a qualified Standard fresh page/PDF transfer route,
the catalogue owner's destination/field-boundary confirmation, and exact
relationship evidence navigation through its existing owner. Do not repeat the
unchanged replay or bypass the Developer policy. FS-10 remains partial until
those core evidence gaps are resolved; schedule, broad catalogue coverage and
human applicability remain separate.

## Exact stage reuse recheck — 28 October 2026

The qualified M365 CLI exact-path read confirms the PDF stage object remains
present (UniqueId `private-native-id-in-retained-receipt`, 2,794,382 bytes,
version 1). The source flow is Stopped with failure alerts Off. The existing
lease allows one native invocation and that invocation already occurred, so do
not replay or reuse the qualification ID. FS-03.3/FS-04.3 remain partial. A
future acquisition requires a new unique stage binding and reviewed producer /
persistence preconditions; this read itself adds no acquisition or provenance
evidence. See [stage hold](fs03-stage-reuse-hold-20261028.md) and private
[CLI receipt](../../../.local/fs03-stage-reuse-recheck-20261028-v1/receipt.json).


### Successful stage reuse and replay — 28 October 2026

The exact M365 CLI `flow run get` read confirms manual run
`PRIVATE-NATIVE-RUN-0012` succeeded. It copied already retained
page/PDF bytes into the isolated stage, persisted an observation and association,
and passed exact byte/catalogue readback. A separate same-key run
`PRIVATE-NATIVE-RUN-0011` reported `replayed`, verified the existing
commit, and wrote zero catalogue/capture/checkpoint records. This qualifies
retained-stage reuse and duplicate-free replay only. It does not qualify fresh
public transfer: `uploadAttempted=false`, `finalSourceURL=null`, redirects and
provenance are unverified. Fresh transfer remains held by the later OneDrive
`CopyFile` 502/inner 500 run; the lease is consumed. FS-03.3/FS-04.3 remain
partial. See [task-level result](fs03-stage-reuse-replay-result-20261028.md).

### Fresh transfer probe hold — 28 October 2026

A new isolated one-invocation qualification copied the page and completed its bounded poll, copied and hashed the PDF, then evaluated `Require_context_initial` false. The initial page 404 was the expected pre-copy probe, not the failure cause. Association writes were skipped. M365 CLI readback verified the run failure and the flow Stopped with failure alerts Off. Zero catalogue changes, zero original captures and no checkpoint advancement. The lease is consumed. FS-03.3 / FS-04.3 remain partial until the false guard term is isolated, fixture-tested and reviewed under a fresh unique qualification. See [task-level probe hold](fs03-fresh-transfer-probe-hold-20261028.md).


### 28 October corrected guard and source transfer route hold

The native context comparator has been corrected and exact M365 CLI readback confirms the top-level `metadataAfterHash` path across five guards. Local focused tests passed (20, Python 3.15.1). The corrected isolated run then failed before page readiness: OneDrive CopyFile returned HTTP 502/inner 500 BadGateway for the external source URL. No PDF/hash/persistence occurred; no catalogue/capture/checkpoint mutation. The flow is Stopped, alerts Off; qualification consumed. Do not retry without a materially justified Standard transfer-route requalification and a fresh unique target. See [FS-03/04 route hold](fs03-fresh-transfer-probe-hold-20261028.md).

### 28 October exact CLI access and relationship-owner read

M365 CLI lists the source-owned flow identity in its Default environment; this
response does not refresh state. The exact isolated Developer environment list
is denied for maker permission, as recorded in the [FS-09 review](fs09-native-restore-web-review-20261025.md#exact-m365-cli-access-recheck--28-october-2026-2250z).
The latest relationship read remains 48 unique Proposed rows, without an
owner-approved DocumentUID/edge mapping. Keep FS-02 cohort/field boundary,
FS-04 human-edit preservation, FS-07 exact handoff, FS-09 runtime and FS-10
technical closeout partial. Resume a native run only after the relevant exact
owner, permission and route preconditions are met; keep the source flow stopped.

## Exact CLI flow-read and isolated run-history refresh — 28 October 2026

At 23:03Z exact M365 CLI `flow get` reads succeeded for both the source flow and
isolated restore. Both were Stopped and exposed the expected three Standard
connection references. Source failure alerts were Off; isolated failure-alert
subscription was On. The isolated M365 CLI `flow run list` request failed
locally at its `flowName: Invalid UUID` validator; exact native run history
returned no runs. At 23:29Z a later exact isolated `flow get` attempt returned
maker-permission denied for that environment, while source `flow get` continued
to succeed. Keep the read outcomes scoped to their times and operations. The
Developer Advanced Connector Policy 403 still blocks publish/run. Keep FS-09.3–4
partial and do not attempt another client, `--asAdmin`, or an identifier
workaround. See [latest FS-09 review](fs09-native-restore-web-review-20261025.md#later-exact-cli-access-recheck--28-october-2026-2329z)
and earlier sanitized [CLI receipt](../../../.local/fs09-cli-operation-readback-20261028-v1/summary.json).

## Relationship-owner handoff clarification and exact read — 28 October 2026

The exact CLI refresh at 23:06Z reconfirmed the selected Capture's matching
RecordJSON/PayloadSHA256, Proposed state and empty `ReferringDocumentUID`; all 48
relationship rows are Proposed, with no selected Capture hash match. The
unresolved mapping is a decision for the existing catalogue and relationship
owners: approve an edition-level candidate, specify an exact Capture-level edge
and field, or record a no-link/hold rationale. It is not for the Workbench user
to guess. No native writes or owner contact. See [FS-02 contract](fs02-contract.md#plain-language-owner-decision-needed), [FS-07 review](fs07-merge-recovery-review-20261025.md#relationship-handoff-in-plain-language--28-october-2026), and the private [readback receipt](../../../.local/fs10-owner-map-refresh-20261028-v3/native-readback-summary.json).

## Direct selected-source reachability and byte parity — 28 October 2026

The exact page URL from the selected Capture assertion and the exact double-slash
PDF URL were fetched through a read-only CLI HTTP route. Both returned HTTP 200
with no redirects and matched the retained page/PDF byte hashes and lengths. The
bodies were streamed through repo-local Python 3.15.1 for hash/count only; no
files were saved or uploaded. This confirms current source reachability and
retained-byte parity but does not qualify the Power Automate OneDrive
`CopyFile` route, native acquisition or producer provenance. Do not retry the
consumed connector lease unchanged. See [FS-03 producer status](fs03-producer-status.md)
and private [source-read receipt](../../../.local/fs03-direct-source-read-20261028-v1/summary.json).


## 28 October catalogue-consumer evidence reconciliation

The existing external-catalogue owner track documents exact source-to-native byte parity for the selected NSQHS PDF, the Proposed Capture row, a filtered related-records view, and successful opening of the retained PDF link. This satisfies a bounded catalogue-consumption/navigation component only. The acquisition flow's successful run reused stage bytes; fresh native flow acquisition/provenance remains partial. The CR-owned local relationship route remains unqualified: Capture `ReferringDocumentUID` is null, all 48 relationships remain Proposed, and no owner-approved mapping is present. Keep FS-02.2, FS-03.3/FS-04.3, FS-07.5 and FS-10.3 partial. See [source-owner evidence](../../tracks/ppg_external_publication_catalogue_20261024/implementation.md#one-exact-nsqhs-source-to-native-capture-sample--28-october-2026), [exact CLI refresh](../../../.local/fs10-cli-recheck-20261028-v1/summary.json), and [FS-10 trace](fs10-acceptance-consumer-review-20261025.md).


## FS-10.4 task reconciliation completion — 28 October 2026

The plan, metadata, task checklist, track index, operator guide, acceptance trace, registry, root index, handoff and execution queue now agree on the latest catalogue-owner navigation sample and the remaining separate FS-02/03/04/07/09/10 gates. FS-10.4's partial-status reconciliation deliverable is complete. This does not close FS-10.2 acceptance, FS-10.3 owner-backed source/relationship consumption, or final operator-guide acceptance.


## Exact native Capture file consumer verification — 28 October 2026

The qualified M365 CLI downloaded the existing selected Capture file with `spo file get --asFile`. Before/after reads show stable UniqueId, ETag, version 2.0, byte length and path; downloaded bytes are 2,794,382 and hash-match the selected Capture. The same-window Capture row remains Proposed with null `ReferringDocumentUID`; all 48 CR relationships remain Proposed and contain no selected-Capture hash. This verifies exact catalogue file/content navigation. It does not qualify fresh Power Automate acquisition or a CR-approved PPG relationship. Keep FS-03/04 and FS-07 partial. See the private [exact CLI receipt](../../../.local/fs10-capture-file-recheck-20261028-v1/consolidated-summary.json) and [FS-10 trace](fs10-acceptance-consumer-review-20261025.md).


## Standard URL-transfer route inventory — 28 October 2026, 23:22Z

Exact source-environment connector discovery confirms the existing OneDrive `CopyFile` route is the only already-connected Standard URL transfer identified. Plumsail Forms has a Standard `DownloadAttachment(fileUrl)` operation but zero connections; it was not invoked or connected. HTTP with Microsoft Entra ID is Premium. The full environment connector listing was too large and returned no partial result, so the route search remains targeted. No new connector or connection is qualified. Do not retry the consumed CopyFile lease unchanged. Private [route-audit receipt](../../../.local/fs03-connector-route-audit-20261028-v1/summary.json).


## Exact CLI task and owner-state reconciliation — 28 October 2026, 23:30Z

The source flow remains Stopped. Exact current SharePoint reads show Capture item PRIVATE-SELECTED-CAPTURE-ROW Proposed/unlinked and 48/48 relationship keys Proposed with zero selected-Capture hash edges. A later isolated Developer `flow get` attempt returned a maker-permission denial for that exact environment, despite the earlier successful isolated read; this does not qualify run/replay or override the Developer DLP hold. No writes occurred. FS-02.2, fresh FS-03/04 acquisition and human-edit proof, FS-07.5, FS-09.3–9.4 and FS-10 remain partial. See the [task checklist](task-checklist.md), [FS-09 review](fs09-native-restore-web-review-20261025.md), and private [exact CLI receipt](../../../.local/fs10-cli-readback-20261028-v2/summary.json).


## Exact native read refresh — 28 October 2026, 23:37Z

The source flow's latest completed exact CLI read remains Stopped; Capture item PRIVATE-SELECTED-CAPTURE-ROW remains Proposed/unlinked and the relationship list remains 48 unique Proposed rows with zero selected-Capture edges. A subsequent compact flow read timed out at the network layer and was not retried. The successful completed read and later timeout are both retained in the [current summary](../../../.local/fs10-cli-readback-20261028-v3/summary.json); no native state change or acceptance pass is inferred.


## Current exact CLI refresh — 28 October 2026, 02:55–02:56Z

The qualified M365 CLI exact source-flow read completed after the prior network
timeout and still reports Stopped, failure alerts Off, and no modification since
`2026-10-27T22:54:41.9838239Z`. The exact Capture item remains Proposed and
unlinked; the exact relationship projection remains 48/48 unique, all Proposed,
with zero selected-Capture hash matches. The same CLI's exact isolated Developer
flow read again returns a maker-permission denial for that environment. This
does not change the separate Advanced Connector Policy runtime hold. No native
writes occurred; FS-02.2, FS-03/04 fresh acquisition, FS-07.5, FS-09 runtime,
and FS-10.3 remain partial. See the private [current CLI receipt](../../../.local/fs10-cli-refresh-20261028-v1/summary.json).


## Current relationship evidence read — 28 October 2026, 03:03Z

Exact M365 CLI schema confirms the PPG Document Relationships list has
`Rationale` and `EvidenceRef`, not `RecordJSON`. The exact 48-row read returns
48 unique Proposed rows with both evidence fields populated, but no exact
selected-Capture key, SHA-256 or source-URL reference. Four rows contain generic NSQHS mentions; none matches the selected Capture key, hash or exact source URL. This strengthens the evidence for the current
FS-07.5 / FS-10.3 navigation gap. It does not establish an approved edge or
owner decision; no relationship was written. Keep FS-02.2, FS-07.5 and FS-10.3
partial. Private [schema/readback receipt](../../../.local/fs10-cli-refresh-20261028-v2/relationship-evidence-summary.json).

### Exact native refresh — 28 October 2026, 03:08–03:09Z

The filtered M365 CLI read shows the source flow Stopped and no run newer than the retained-stage replay. Capture item PRIVATE-SELECTED-CAPTURE-ROW remains Proposed/unlinked; 48 relationship rows remain Proposed. The isolated Developer flow read is denied for that exact environment. No native writes or acceptance gates changed; preserve the fresh-transfer, owner-decision and isolated-runtime holds. See private [exact CLI receipt](../../../.local/fs10-cli-refresh-20261028-v3/summary.json).

### Source-route recheck — 28 October 2026, 03:10–03:11Z

The exact environment connection read and targeted URL-operation search found no new connected Standard public-URL transfer route. OneDrive `CopyFile` remains failed for the fresh transfer; Plumsail Forms is Standard but unconnected. Other surfaced URL-fetch actions are Premium. No connection or action was created, and no retry was made. Keep FS-03.3/FS-04.3 partial. Private [route recheck](../../../.local/fs03-connected-standard-route-recheck-20261028-v1/summary.json).

### HTTP-like operation scope check — 28 October 2026

Targeted discovery found only service-scoped Graph/Teams/SharePoint/Azure DevOps HTTP actions, not a general public URL-fetch operation. The recorded SharePoint policy block remains in force. No action invocation or connection change occurred; fresh native acquisition remains partial. See the updated private [route receipt](../../../.local/fs03-connected-standard-route-recheck-20261028-v1/summary.json).

### Isolated restore native state refresh — 28 October 2026, 03:19Z

The prequalified FlowAgent reader confirms the exact Developer restore remains Stopped with no run history. The M365 CLI denial remains client/operation scoped; no auth change, alternate setup, run or publish occurred. The Advanced Connector Policy runtime hold remains, so FS-09.3–9.4 stay partial. Private [readback receipt](../../../.local/fs09-flowagent-current-20261028-v1/summary.json).

### FS-02.4 fixture verification — 28 October 2026

Nineteen focused local fixture selectors passed on Python 3.15.1 and Node. This completes the local matrix only; FS-02.2 remains partial pending catalogue-owner cohort/field-boundary agreement. See private [selector receipt](../../../.local/fs02-fixture-recheck-20261028-v1/summary.json).

### FS-04.4 recovery status — 28 October 2026, 03:22Z

Exact M365 CLI reads reconfirm the integrated interruption run Cancelled and its recovery run Succeeded; action-level evidence shows safe resume with zero catalogue/original-capture/checkpoint writes. Human-edit preservation remains untested, so FS-04.4 stays partial. See private [status receipt](../../../.local/fs04-interruption-recheck-20261028-v1/summary.json).

### Current exact native consumer state — 28 October 2026, 03:23–03:24Z

The exact M365 CLI refresh confirms the source flow Stopped, Capture item PRIVATE-SELECTED-CAPTURE-ROW Proposed/unlinked and 48 unique relationship rows all Proposed with no exact selected-Capture evidence reference. The isolated Developer read remains denied through M365 CLI; the existing FlowAgent read confirms Stopped/empty history. No owner-approved edge, fresh source acquisition or isolated runtime evidence has appeared. See private [current readback](../../../.local/fs10-cli-refresh-20261028-v4/summary.json).

### Exact owner/native record search — 28 October 2026, 03:42Z

The latest exact M365 CLI read confirms the source flow is Stopped with no run
newer than retained-stage success `PRIVATE-NATIVE-RUN-0012`. Capture
item PRIVATE-SELECTED-CAPTURE-ROW remains Proposed with null `ReferringDocumentUID`; all 48 relationship
rows are unique and Proposed, with no selected-Capture key/hash in their
evidence fields. Site-path-constrained SharePoint searches returned no indexed
cohort/destination or Capture-mapping records; this is bounded search evidence,
not proof of absence outside those queries. No native writes occurred. Keep
FS-02.2, FS-07.5 and FS-10.3 partial. See private [receipt](../../../.local/fs10-owner-native-search-20261028-v1/summary.json).

## Phase: Review fixes — 28 October 2026

- [x] Apply the current evidence review: ratify the one-Capture receipt-only contract against the human decision and exact native records; reopen native interrupted-new-write recovery and numbered technical closeout; distinguish root CLI action details and target-specific denials. See [review audit](review-implementation-audit-20261028.md).
- [x] Restore the exact current graph into a separate Default target, verify complete definition and binding parity, and suppress its per-run owner alerts. It remains Stopped with three Connected refs, zero runs and zero checker errors. This is target preparation only.
- [x] Resolve account-wide weekly failure-digest suppression: two later exact-account native CLI reads verify Boolean failingFlows=false. No mutation was required. The earlier confirmation HTTP 400 remains historical; see [CLI implementation/review](weekly-failure-digest-cli-review-20261028.md).
- [ ] Complete outstanding acquisition/provenance, native child transfer, integrated processing/recovery, restored-target run/replay and operator acceptance, then perform final review and archive.

### Association reporting correction — 28 October 2026

- [x] Reproduce and fix the partial-association false replay label (`636d4eb`); add an explicit association-member creation count. The affected 16-test module passes, including new/partial/replay regression cases and committed-set corruption refusal.
- [x] Save only the reviewed report state/count fields to the Stopped recovery and source graphs through version-bound previews. Full definition comparison proves exactly the two changes, source/recovery graph equality and unchanged bindings/trigger/Stopped/per-run-alert state. See the [private native proof](../../../.local/fs07-report-classification-20261028-v1/summary.json).
- [ ] Prove the new incomplete-write recovery and zero-write replay reports in an actual qualified native run after notification and fixture/lease gates are resolved. FS-07.4 stays partial.

### CLI verification and recovery package — 28 October 2026

- [x] Tighten page native comparison (`b70f39f`): preserve unexpected authentication and conflicting connection aliases; reject both in regression tests. All 14 affected page acquisition/link-guard tests pass on Python 3.15.1.
- [x] Build the current integrated private recovery package, verify all member hashes/ZIP CRC and runtime pins, and reproduce the saved native graph using only clean extracted source/configuration. Display-name parity is excluded because the saved native receipt omits that field. See [package proof](../../../.local/fs09-integrated-export-20261028-v1/package-proof.json). This proves offline recovery only; FS-09.2–9.4 native restore/run/replay/operator acceptance remain open.

### Independent recovery preparation and operator review — 28 October 2026

- [x] Validate an independent local staging profile and retain an unconsumed lease/claim/fixture plan. Native destination absence/effects and actual claim/stage pins are still required before final candidate validation or invocation.
- [x] Correct the current operator guide: Default recovery target, ratified pilot, read-only capture claim, new-incomplete-set recovery proof and qualified CLI/API routes. Reconcile FS-09.1 with the current integrated package without claiming native runtime acceptance.
- [x] Resolve weekly digest suppression through the existing management CLI/API route: source-qualified listUserDetails returned failingFlows=false twice for the exact bound account. No named command was needed; no activation or mutation. See [CLI implementation/review](weekly-failure-digest-cli-review-20261028.md).

- [x] Independent fixture namespace preflight: both exact planned stage/receipt folders returned File Not Found through CLI, and both parent folder reads returned Exists=true. No folder/file was created. These reads do not prove destination effects or mutation permissions; refresh absence before any write. See [native namespace receipt](../../../.local/fs09-independent-fixture-20261028-v1/native-namespace-readback.json).

### Native receipt fixture and candidate rebinding — 28 October 2026

- [x] FS-09 preparation: exact saved-client/principal, receipt library add permission, settings, rules/subscriptions/receivers and current-user target alerts qualified. Create the isolated receipt folder and exact retained claim once using mutation journals, no automatic mutation retries, no redirects and server-side overwrite=false. Native byte/hash/identity/ETag/version 1.0 readback passes; folder inherits access; protected catalogue/original/existing-claim preimages and destination effects remain unchanged. Two fixture writes, no flow changes or runs. See [receipt fixture proof](../../../.local/fs09-independent-fixture-20261028-v1/receipt-fixture-proof.json). This does not prove producer-created claim recovery.
- [x] FS-07.4 / FS-09 preparation: rebuild the normal candidate against the new receipt folder and actual claim pin; strict local validation passes. Add only the controlled 90-second pause after a NEW occurrence; removing it restores the exact normal graph. Native save/run is not allowed while stage and notification gates remain open. See [candidate proof](../../../.local/fs09-independent-fixture-20261028-v1/bound-candidate-proof.json).
- [x] Staging destination effects resolved for the user-selected SharePoint route, with exact effects qualification and native fixture readback. The earlier personal Documents effects remain unqualified and unused. See [current staging review](documents-staging-effects-cli-review-20261028.md).

### Native acceptance blocked audit — 28 October 2026

The [requirement-by-requirement audit](native-acceptance-blocker-audit-20261028.md) retains the commissioned scope and confirms full completion/archive are not achieved. Independent receipt preparation is complete at its bounded scope; source and recovery flows remain Stopped. Repeated unresolved digest suppression, unqualified staging effects and Standard acquisition holds prevent the remaining native acceptance actions. No repeated mutation, authentication reset or shared sync change was made. The current native sp.js contract read returned HTTP 401; this is static-resource scoped and does not invalidate working REST reads. Goal execution is blocked pending a material external-state or explicitly authorized scope change; the track remains in progress.

### Weekly failure-digest CLI implementation and review — 28 October 2026

- [x] Discover Microsoft's current portal subscription/readback contract and qualify the existing management-workload listUserDetails read without a new client, consent, login or browser.
- [x] Verify the explicit Boolean failingFlows=false in two HTTP 200 responses whose home account matches the retained binding. Desired preference was already saved; do not write or toggle unnecessarily. Preserve the intermediate read timeout and earlier confirmation HTTP 400.
- [x] Apply review fixes: fail closed on missing/non-Boolean settings, identity mismatch or errors; return a nonzero CLI exit on failure. Eight offline checks and syntax validation pass; exact native verification is retained separately.
- [x] Reconcile metadata, checklist, operator guide and blocker audit for this task only. See [review and proof](weekly-failure-digest-cli-review-20261028.md). No flow run, notification, new mail connection or other preference change occurred.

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

- [~] FS-09.2 selected-provider correction: retain historical OneDrive graph restore proof but reopen current final-graph readiness for the newly selected SharePoint stage. Actual stage storage is complete; provider binding/save/readback is not.

## Fresh acquisition and sitemap children — current implementation/review, 28 October 2026

- [x] Refresh all eight declared child maps through bounded CLI GETs and reconcile occurrences: 9,016 unique URLs, 15,831 occurrences; all 103 selected scoped URLs unchanged. Diagnostic only.
- [x] Qualify the exact fresh PDF through CLI: representation and retained digest match; record and reject the landing page's HTTP 200 anti-bot interstitial. No fresh page/PDF linkage claim.
- [x] Apply Conductor review: seven evidence checks and seven focused tests pass; fix the private runner's expected-title argument without replaying requests.
- [x] Retain the user's explicit native Power Automate download completion requirement; do not replace it with CLI-to-SharePoint operation.
- [~] FS-01.4 / FS-03.3 / FS-04.3 / FS-06.3: native fresh acquisition remains held pending a materially changed qualified Standard public-source download route. Existing SharePoint staging does not close this requirement. See [current evidence and review](fresh-acquisition-sitemap-review-20261028.md).

- [x] Final supported-route review: distinguish Graph supplied-byte upload and retired consumer URL upload from the failed Business connector; Plumsail has no qualified existing connection. Record exact resume condition; no pending native job or unchanged retry.
- [~] Fresh-acquisition execution blocked on the same native download capability. Preserve native acceptance requirements and SharePoint staging; CLI fallback was declined.

## FS-09.2 SharePoint retained recovery binding — 28 October 2026

- [x] Build normal and interruption candidates with SharePoint metadata/content reads, exact native file guards and hold-only missing-stage branches; preserve source records, hash helper and existing connections.
- [x] Native preflight, journaled save and whole-definition readback of the normal recovery graph on the owned Stopped target; trigger/creator/references/alerts-Off preserved.
- [x] Conductor review fixes: reject mismatched native file URLs, preserve optional profile shape and correct two stale report paths; 12 targeted tests and eight native readback checks pass.
- [x] Save/read back the interruption candidate before the independent first invocation; SharePoint-only preflight passes. Full runtime preflight still requires the SharePoint hash-workbook work below.
- [~] FS-09.2 final fresh-acquisition graph and FS-09.3/4 runtime/operator qualification remain open. The saved retained-byte graph does not close native downloading. See [binding implementation/review](fs09-sharepoint-binding-review-20261028.md).

- [x] FS-09.2 retained recovery follow-through: interruption graph saved/read back; both candidate variants have native proof, with the target Stopped, alerts Off and empty run history.
- [x] Refresh SharePoint destination effects, protected records/files, stage hashes and unused receipt namespace; native digest preference remains false.
- [ ] Before FS-09.3 invocation, move the hash runtime workbook binding to an isolated qualified SharePoint workbook. Excel previously saved a normalised workbook revision; personal OneDrive push effects are unapproved. Existing Excel connection resolves the exact SharePoint evidence library; create/readback/rebind/runtime qualification remain. Keep runAllowed=false.

## FS-09 SharePoint hash workbook and retained runtime — 28 October 2026

- [x] Create/reconcile one isolated SharePoint runtime workbook; retain changed native bytes separately, validate its empty XLSX package and preserve old workbook/script ownership.
- [x] Bind all seven hash calls, save/read back interruption and normal variants, and remove the qualification pause from the final Stopped graph.
- [x] Qualify native retained-page/PDF hashing, new observation/association persistence and same-origin zero-write replay; all four receipt file pins/hashes and protected sources remain unchanged.
- [x] Apply Conductor review fixes for viewing/file URL distinction and full seven-call coverage; 16 targeted tests pass.
- [ ] FS-04.4 / FS-05.4 / FS-07.4: fresh incomplete-write interruption/recovery scenario. The 90-second pause elapsed before cancellation; both actual runs Succeeded. Use a fresh owned receipt namespace/lease, 15-minute pause and the qualified exact-action CLI polling route.
- [ ] FS-09.1: refresh the selected-provider recovery export after the graph/workbook changes; historical package verification does not qualify the current graph.
- [~] FS-09.3 retained run/replay subcriteria pass; new incomplete-write recovery remains open. FS-09.4 web operation and fresh native downloading remain unqualified. See [runtime implementation/review](fs09-sharepoint-hash-runtime-review-20261028.md).

## Native producer processing-claim recovery — 29 October 2026

- [x] FS-04.4: create a processing claim in the producer, verify a competing origin holds without receipt changes, cancel the owner before observation/association writes, resume that exact origin and verify zero-write replay with all five file pins/hashes stable.
- [x] Integrate the claim stage into the maintained page/PDF builder; fix missing-observation recovery without permitting fabricated resume claims. Twenty-three tests and exact native normal readback pass.
- [~] FS-05.4 / FS-07.4 shared claim/overlap/recovery components are now qualified. Separate RSS and merged-signal integration still require their own acceptance; do not close those adapters from this scenario.
- [~] Final fresh graph, native child downloading, current export, web operator path and closeout remain open. See [native recovery implementation/review](fs04-processing-claim-recovery-review-20261029.md).

## Current-provider recovery snapshot and review — 29 October 2026

- [x] FS-09.1 subdeliverable: refresh private graph/dependency/retained-asset snapshot and verify clean extraction/rebuild, manifest hashes and frozen native definition parity.
- [x] Apply review corrections to superseded stage/workbook/producer-recovery preparation entries without closing RSS/merged adapter or web acceptance.
- [~] Full FS-09.1 recovery remains partial: different-target IDs/connections/pins and native restore are unqualified; no run permission follows from the archive. See [review and ownership handoff](fs09-current-export-review-20261029.md).
