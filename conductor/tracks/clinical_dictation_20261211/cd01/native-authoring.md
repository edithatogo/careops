# CD-01 native authoring candidate — one app, one list, one library

Status: offline contract and maker instructions only. No Studio app, exported flow, solution ZIP, connector execution, or tenant authorization. G0 and G1 HOLD. No additional production service or dependency. Reuse the qualified CareOps PAC/CLI, existing private deployment profile and normal solution-aware authoring. The logical schema in `storage-contract.json` is not a provisioning export; use actual provisioned internal names and connector metadata. Use fictional data only until approvals and native gates pass.

## 1. Provision privately

1. Confirm G0 test results, qualified maker session, entitlement, actual client recording MIME, supported bounds, identity and playback. Create a new isolated restricted site or approved equivalent. No broad Team membership grants. Use the approved writer connection and custodians; ordinary users initially have no direct list/library rights. Enable versioning. Configure one unique indexed JobKey, indexed service and state. Use an opaque Title if required; verify actual field and type readback. Configure the existing approved role/scope source; do not create an enterprise directory replica. No real identifiers, connection refs or URLs in Git.
2. Create a solution in the approved dev environment, then a Canvas personal app and two run-only flows (`SubmitDictation`, `GetDictationStatus`); CD-01 recipient playback may use a third restricted read flow if required. Standard SharePoint and Office 365 Users only, with privately qualified connection references. Use an invoker-owned identity connection; resolve the invoker's immutable directory identity from `Get my profile (V2)` and recheck allowed services. Do not accept actor/role/path/state from request. Verify direct invocation as two ordinary users before use. Secure trigger and all actions that handle audio/metadata; inspect actual run history and logging. A connector being Standard does not establish tenant entitlement.
3. Enforce data-source authorization independently. The default broker route has no direct list/library access for ordinary users. Status and audio read commands check identity and exact job scope. If a native authenticated player requires direct access, qualify restricted per-file read grants and readback/revocation separately; no broad links, public sharing or unmanaged downloads. If neither brokered playback nor properly scoped authenticated native playback works, stop G1 and qualify the smallest supported component. Do not grant all clinicians access to the library.

## 2. Submission command

The Power Apps (V2) trigger has seven text inputs in the order specified by the contract; capture the actual generated names/connection references in the private maker export. Do not invent triggerBody field names. Response outputs are text `jobKey`, `outcome`, `submittedAt`. Use `json()` to parse the JSON-encoded Power Fx media string exactly once. Only allow native-qualified media types and byte bounds; reject URL, missing or malformed audio, invalid UUID/path characters, invalid field lengths, document types, priorities or unapproved service. The model uses a restrictive fictional reference pattern and 1 MiB fixture cap; the tenant owner must qualify actual identifier format and payload ceiling. Validate patient/encounter confirmation and approved identifier rules before freezing; never infer a patient from speech. Do not use an unrestricted or user-provided OData query. No sensitive content in error/receipt.

| Step | Native operation and invariant |
|---|---|
| A | Resolve invoker; authorize service. Use fixed trusted list/library bindings. Reject unknown fields and unauthorised invocation before side effects. |
| B | Decode validated data URI with `dataUriToBinary()` (use designer-supported expressions). Determine actual extension from the qualified MIME, not the client filename. Establish exact incoming decoded length and canonical base64 for readback. Verify actual connector representation, type and size in native test. |
| C | Read job by validated unique JobKey. If absent, create Staging with server owner and immutable metadata, MIME/size and opaque filename. If unique constraint rejects concurrent create, read the winning row. Existing row must match owner, service, subject/encounter, type, priority, MIME and size. Reuse same key; do not create duplicates. |
| D | Create audio only if absent. Prefer Create file only if native collision test proves no overwrite. Otherwise qualify standard SharePoint HTTP REST `Files/add(...,overwrite=false)` with binary body. Read existing file after duplicate or ambiguous response, never overwrite/delete to resolve retry. If expected bytes differ, hold conflict. First successful file write binds bytes. |
| E | Independently read metadata and file content. Compare full original decoded bytes (canonical base64 equality in the actual connector envelope) and file length; capture immutable file unique ID and version. Reject missing, mismatched or unqualified readback. Full codec/decodability and correct audio-only capture are separately qualified at G0/G1; header checks alone are not proof. |
| F | Re-read owner, current Staging row, exact ETag and role/service eligibility. Verify recipient access route is qualified. Write Submitted, file ID/version and server UTC time using conditional MERGE with exact If-Match; no wildcard. Handle 412 as conflict/re-read; bounded transient retry only after readback. Never blindly overwrite. |
| G | Read row and file identity/version/size again; return Submitted only if the immutable receipt matches. On an already committed row (Submitted or the explicitly enumerated CD-02/CD-03 successor states), verify the original stored metadata and actual audio bytes; return its original receipt without changing timestamp. On missing or mismatched committed file, Hold; no automatic recreation of a committed recording. |

A flow timeout or lost network response is unknown, not failure/success. Use status command by original key; retry same frozen payload only if Pending/Unavailable and the caller still possesses the original recording. If identity or integrity changes, Hold and escalate. If no recording remains, do not invent bytes or rebind the old job; use approved support/continuity route. Before first file creation no durable audio bytes exist; same-length same-MIME substitution cannot be detected solely from metadata. Freeze client inputs/audio before initial submit and native-test direct invocation. If policy requires immutable byte identity from the first staging operation, qualify an atomic immutable envelope or an approved digest primitive before G1; do not claim a standard flow computes SHA-256. The offline oracle's SHA-256 checks are a test-store integrity aid, not a proposed connector capability.

## 3. Status and recipient read

Status resolves the invoker again and restricts read to the original authorized owner. The public response maps absent or inaccessible keys to `Unavailable` (no existence oracle). Pending means Staging, not queued. Submitted needs matching stored file ID, version and size; Hold when inconsistent. The source oracle exposes separate internal diagnostic outcomes (`NotFound`/`denied`) solely in synthetic tests. Read audio only after durable submission and independently authorized job scope. A recipient's allowed queue is defined by clinical governance, not by a client role flag. Return only permitted audio bytes or launch a pre-qualified authenticated file; no arbitrary requested paths or public links. CD-02 owns claim/assignment, not CD-01. The standalone CD-01 G1 rehearsal may allow an explicitly authorized recipient to replay without claiming. In the integrated CD-02 route, require the current assignee or original authorized clinician; use the CD-02 read contract and the [CD-03 final-stage access restrictions](../cd03/native-authoring.md) instead. No email or Teams message is sent.

## 4. Canvas maker formulas (illustrative US-English authoring syntax)

Create one screen with `txtSubject`, `txtEncounter`, approved service/document/priority dropdowns (`ddService`, `ddDocument`, `ddPriority`), `chkConfirm`, `Mic` (Microphone), `Preview` (Audio), submit/retry and status buttons, clear/new action, and accessible status/receipt labels. Give every interactive control an AccessibleLabel; ensure keyboard and screen-reader testing. Formulas must be validated in Studio against actual generated flow signatures and control versions; not a supported importable app. Do not store recordings using SaveData, browser storage or a local disk. Use a new UUID for a new recording only. Retain frozen metadata and encoded audio in session on ambiguous outcomes; close/navigation may lose in-session draft, so give a visible warning and approved fallback. A submitted receipt can be recovered from the authenticated own-job route proposed in CD-02; a lost in-session key currently needs support reconciliation. Do not advertise offline recording or recovery after closing the app.

`App.OnStart` (candidate):
```powerfx
Set(varBusy, false); Set(varState, "Editing"); Set(varFrozen, Blank()); Set(varClip, Blank()); Set(varKey, Blank())
```
`Mic.OnStop`:
```powerfx
If(!varBusy && IsBlank(varKey), Set(varClip, Mic.Audio); Set(varState, "Ready"))
```
`Preview.Media`: `varClip`.
`Mic.DisplayMode` and metadata inputs: disable while `varBusy || !IsBlank(varKey)`; the submit action is disabled until preview exists and patient/encounter confirmation is explicit. Once a key exists, inputs are locked. A deliberate new job is available only after a confirmed receipt or a supported cancellation/reconciliation decision. `varState` controls explicit editing/ready/pending/hold/submitted labels; never treat a flow call itself as success.

Submit/retry `OnSelect` candidate (flow response names/signature to be generated and checked in Studio):
```powerfx
If(!varBusy && !IsBlank(varClip) && (IsBlank(varKey) || varState = "Pending") && chkConfirm.Value,
  Set(varBusy, true);
  IfError(
    If(IsBlank(varKey),
      Set(varFrozen, {subject: Trim(txtSubject.Text), encounter: Trim(txtEncounter.Text),
        service: ddService.Selected.Value, document: ddDocument.Selected.Value,
        priority: ddPriority.Selected.Value, audio: JSON(varClip, JSONFormat.IncludeBinaryData)});
      Set(varKey, Lower(Text(GUID())))
    );
    Set(varState, "Pending");
    Set(varReply, SubmitDictation.Run(varKey, varFrozen.service, varFrozen.subject,
      varFrozen.encounter, varFrozen.document, varFrozen.priority, varFrozen.audio));
    If(varReply.outcome = "Submitted" && varReply.jobKey = varKey && !IsBlank(varReply.submittedAt),
      Set(varReceipt, varReply); Set(varState, "Submitted"); Set(varFrozen, Blank()); Set(varClip, Blank()),
      If(varReply.outcome = "Hold", Set(varState, "Hold"))
    ),
    Set(varState, If(IsBlank(varKey), "Ready", "Pending"))
  );
  Set(varBusy, false)
)
```
Status `OnSelect`: if not busy and key exists, set busy; call `GetDictationStatus.Run(varKey)` in `IfError`; only matching Submitted plus nonblank timestamp may set receipt and clear frozen/clip. Matching Hold displays Hold without discarding; Pending/Unavailable or timeout retains frozen/clip and shows explicit reconciliation message. Always clear busy. In Hold, disable automatic retry and show approved support route. On definitive invalid metadata, authorize an explicit cancellation/new key workflow only after checking existing staging; CD-01 leaves operational cancellation to support. Confirm `Mic.Audio` is not retained/exposed beyond receipt or cancellation in actual client. No re-recording against pending key. Use a fresh authorized screen lifecycle for next job. Native formula compile, UI behavior, required dropdowns, client navigation and audio clearing remain untested.

## 5. CD-02 receiving compatibility

Use the updated logical schema and [CD-02 authoring contract](../cd02/native-authoring.md) on the integrated branch. `GetDictationStatus` remains an original-submission receipt, not the current workflow state. Never reset a committed successor to Submitted on retry. CD-01 historical test receipt identifies its original files; the CD-02 historical receipt binds its changed source and re-executed CD-01 tests; the historical [CD-03 receipt](../cd03/evidence.json) binds that integration stage. The current [CD-07 receipt](../cd07/evidence.json) records the later authorization fixes and combined regression run.

## 6. Verification and source references

Run `node --test submission.test.mjs` in this directory for the **offline oracle only**. Node and FFmpeg are test tools, not new production dependencies. Source references reviewed for this candidate: [microphone](https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/controls/control-microphone), [JSON](https://learn.microsoft.com/en-us/power-platform/power-fx/reference/function-json), [SharePoint connector](https://learn.microsoft.com/en-us/connectors/sharepoint/), [run-only connections](https://learn.microsoft.com/en-us/power-automate/create-team-flows), [conditional list updates](https://learn.microsoft.com/en-us/sharepoint/dev/sp-add-ins/working-with-lists-and-list-items-with-rest), [file REST](https://learn.microsoft.com/en-us/sharepoint/dev/sp-add-ins/working-with-folders-and-files-with-rest), [workflow functions](https://learn.microsoft.com/en-us/azure/logic-apps/expression-functions-reference). The docs describe supported primitives; they do not prove their composition, binary envelope, no-overwrite, secure playback, ETag handling, or permission scope in the intended environment. Execute the private native matrix; use Studio-authoritative source and exact approved PAC/CLI tooling, pack/unpack semantic parity, managed privacy gate, and protected merge. Do not publish native export or tenant bindings to public Git.
