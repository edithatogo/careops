# Requirements and design

## Objective and scope

Rapidly replace the basic clinician-to-transcriptionist dictation pathway. Deliver a Teams personal app (or approved Teams tab) with a clinician view and transcriptionist view; administrative queue oversight may be a restricted native list view. No new server, separate mobile app, external transcription service, or mandatory premium connector. Preserve the incumbent service and clinical-record authority until operational acceptance. All proposed components, limits and entitlements require CD-00 verification in the actual supported environment.

### MoSCoW

| Priority | Requirements |
|---|---|
| Must | Authenticated and authorised roles; patient and encounter identification using the minimum approved fields; record, replay, review, submit and receive durable receipt; secure audio storage; prioritised worklist; exclusive assignment; draft transcription, clarification, return, revision, clinician verification; manual clinical-record transfer and confirmation; recovery, audit, continuity and support. |
| Should | Department or service queue, urgency escalation, accessible keyboard controls, safe notification links, standard correspondence templates, turnaround/backlog monitoring, status tracking, interruption recovery, representative peripheral compatibility. |
| Could | Pause/resume, rewind/seek and foot pedal integration beyond baseline, insertion/overwrite editing, optional premium data adapter, AI-generated draft and approved clinical system integration. |
| Won't (MVP) | Automatic clinical-record publication, automated diagnosis, unattended sign-off, ambient consultation recording, external AI, public link sharing, custom infrastructure, complex workflow engine, forced migration of legacy audio. |

If a Should/Could capability proves indispensable to safe routine dictation, promote it explicitly to the pilot acceptance criteria rather than silently accepting a degraded workflow.

## Decision ladder

1. Prefer supported native Power Apps microphone control, Teams hosting, SharePoint Lists/library, existing approved connector and existing ALM source. Verify actual client/platform, microphone permission, recording length/size/format, playback, retry and licence/tenant constraints against Microsoft documentation and a fictional native test.
2. If recording or playback is the only gap, qualify the smallest supported recording/player extension or Teams-hosted web component; retain the same storage and queue contract. No browser-local persistence of clinical audio without explicit approval.
3. If record-level authorization, atomic queue claims or supported operational scale cannot be established, qualify standard Dataverse with explicit premium/tenant approval, or a restricted single-dispatcher queue where clinically acceptable. A UI filter, insecure sharing link or best-effort duplicate prevention is not a substitute for a security/consistency guarantee.
4. Do not enable AI speech-to-text or clinical-system integration until their separate gates are met. Do not make these MVP dependencies.

## Minimum design

```mermaid
flowchart TD
  A[Teams clinician view] --> B[Record, review and submit]
  B --> C[Restricted job list and audio library]
  C --> D[Standard Power Automate routing]
  D --> E[Transcriptionist worklist]
  E --> F[Draft transcription]
  F --> G[Clinician review and verification]
  G --> H[Manual transfer to authoritative clinical record]
  H --> I[Transfer confirmed]
  G -->|Correction or clarification| E
  C --> J[Restricted administrator monitoring]
```

A single app and standard connectors are the initial candidate, not a promise about connector support. Reuse native identity and approved security groups. No email, PHI in Teams message bodies, or public/anonymous links; optional generic Teams notifications must be separately authorised and reveal only minimum operational information. Queue state remains authoritative, not notification delivery. A service owner must determine roles, service boundaries, retention and escalation policy before pilot.

### Minimal data contract

- Job List: unique opaque job key; minimum approved patient and encounter references; dictating clinician identity; service, document type, priority; status; assignee; current revision; timestamps; audio reference; error/clarification state and handoff receipt. Use server identity and UTC timestamps; verify unique key and version semantics. Store no clinical narrative in telemetry.
- Restricted versioned library: original audio under opaque job key, typed artifact/revision identifiers and appropriate metadata. Store draft and approved text snapshots, revisions, approval binding and handoff state on the same restricted versioned job item (single-item conditional update); no additional document store for the MVP. No patient identifiers in file names or unrestricted URLs. Use approved file content integrity/size validation and verify decodability; do not invent unsupported checksum or version APIs. Retain previous revisions per approved schedule.
- Native version/audit history and minimal transition receipt (actor, previous/new status, job key, revision, timestamp, outcome). If native history is insufficient for reliable reconstruction, add only the necessary append-only transition log. Administrative access is bounded and auditable; access is enforced at the data source for list, file, direct connector/API and search, not just the app.

### Workflow invariants

`Staging -> Submitted -> Transcribing -> AwaitingReview -> Verified -> TransferPending -> Transferred`. Claim atomically sets assignee and Transcribing (no intermediate Assigned state). `ClarificationRequested` branches from and returns to Transcribing; reassignment preserves the current state and draft.

An explicit clarification/revision loop returns the draft to the appropriate role; an authorised correction creates a new revision and invalidates prior verification. Failures stay recoverable, visible and non-final; cancellation/reallocation is an explicit audited action. A verified draft is not a transferred clinical record. In the CD-03 MVP only the originating currently authorised clinician verifies the patient, encounter and destination, records a minimal human-attested transfer receipt and reconciles uncertain or duplicate handoffs. Delegated sign-off/transfer requires separate qualification. The app must never imply that a failed or unconfirmed transfer succeeded.

Use idempotent job submission and a version-conditional claim/update (qualify SharePoint REST ETag semantics with the standard connector, or use an approved exclusive dispatcher). Never mark Submitted before durable audio and job metadata are confirmed; ambiguous outcomes reconcile against the same job key. Test interrupted upload, duplicate replay, partial writes, stale claims, failed notifications, and restoration. Audio may be removed only according to approved retention and legal holds after reliable reconciliation. No automatic clinical-record write-back.

## Acceptance boundaries

Use fictional data and approved nonproduction clients for source and native tests. Before any live pilot: qualified security and privacy assessment, approved environment and records retention, data residency and DLP/connector controls, actual ordinary-role access tests, clinical safety risk assessment, supported devices, training, fallback, independent operational acceptance and named custodians. Actual identities, tenant URLs, patient data, credentials, clinical audio, native exports and private receipts are excluded from public Git and CI. Local thresholds for turnaround, outage tolerance, file duration/size, supported peripherals and recovery are proposed and approved in CD-00/CD-05, not assumed.

## CD-00 decision refinement

See [CD-00 feasibility](cd00-feasibility.md). Authenticated playback is a blocking native check; OGG is not listed in Microsoft SharePoint playback formats. Ordinary users cannot directly change authoritative job state. Use validated invoker-scoped commands and exact ETags, independently enforced storage access, and no anonymous links. No source design is native qualification.

## CD-01 implementation boundary

The [storage contract](cd01/storage-contract.json), [native authoring candidate](cd01/native-authoring.md) and offline acceptance oracle define the initial restricted command route, immutable first file write and exact-ETag finalization. Native readback, identity, playback and recovery are still unqualified. Model checks are not durable storage or a production service; no native solution or module is registered. G0/G1 HOLD.

## CD-02 implementation boundary

[Worklist and authoring](cd02/native-authoring.md) defines role-minimized queue/detail, assignment-gated audio, single-row revision and clarification commands, exact-ETag updates and notification-independent routing. A returned draft is AwaitingReview, never a verified or transferred record. G2 HOLD: source oracle tested, native permissions/flow/Studio/runtime not qualified. The integrated CD-03 route adds the correction floor and restricts final-stage private reads to the original authorised clinician.

## CD-03 implementation boundary

[Verification and manual handoff](cd03/native-authoring.md) defines the originator-only review, exact saved revision/text and audio attestation, approval invalidation on change, monotonically unique pending attempt and explicit observed record confirmation or confirmed-absence recovery. A pending attempt is never automatically released; a transferred job is terminal. External records remain authoritative; no connector, automatic clinical-record write or claim of independently verified publication. Native approval, clinical-record readback, duplicate avoidance across sessions and private receipt availability require independent G3 qualification. G0–G3 HOLD.

## CD-04 implementation boundary

[Integrated assurance](cd04/native-authoring.md) extends the synthetic oracle with a history-completeness integrity guard, restricted service-scoped aggregate monitoring, minimal bounded attempt evidence and independent quiescent checkpoint comparison. No additional production datastore or automatic repair. Missing/changed/orphaned objects and unresolved handoffs require authorised reconciliation; no external writes, automatic resend or deletion. Native version interpretation, retention, complete snapshot pagination, runtime security, clinical safety review and restoration remain separately gated. G0–G4 HOLD.

## CD-05 implementation boundary

[Release, pilot and cutover](cd05/native-authoring.md) adds a read-only readiness oracle, approved-policy and exact-release evidence binding, a complete accepted-case cohort and independent frozen ledger reconciliation across incumbent and replacement, with separate rehearsal, pilot, cutover, rollback and retirement gates. No native decision or action is authorised by the oracle. Pilot prerequisites must be approved before operational pilot start; unknown/incomplete evidence, critical safety concerns, wrong handoffs, duplicate/missing work and unresolved transfers hold formal cutover. Rollback preserves existing ownership and pending locks; only genuinely new work can be routed to approved fallback by owners. Retirement separately requires no legacy open work, retained/restore-tested records, and proven alternative continuity. No assumed thresholds, automated migration, tenant activation or legacy shutdown. G0–G5 HOLD.

## CD-06 implementation boundary

[Conditional media and peripheral qualification](cd06/native-authoring.md) provides a native-first gap disposition, bounded MIME/seek and focus-scoped transport preflight, and a fictional-only browser diagnostic with actual pause/resume signal and playback checks. No physical device, real audio, target client, authenticated native playback or production extension is qualified. Local MP4/Opus capture decoded but is held by the candidate preflight; no relaxation of the original submission contract. All options remain Off; native baseline with extension absent, actual peripheral/client tests and owner-approved fallback are required for selected options. Essential gaps elevate to G0/G5; optional gaps do not block the baseline. G0–G6 HOLD.

## CD-07 implementation boundary

[Optional speech and clinical-record exchange](cd07/native-authoring.md) provides a bounded, provider-independent word-error scorer and complete-cohort evaluation with independent clinical annotations, plus an optional same-row electronic handoff envelope/readback contract. Default exchange profile is absent; no service or target integration is selected. Preparation binds current approval and the existing pending lock; publication identity survives retries, profile changes hold, and exact authoritative-readback data plus originating-clinician confirmation is required in the model. Actual authentication/readback and native authoring remain unqualified. Both options can be absent or fail while explicit manual routes remain available. No provider call, HTTP publisher, automatic sign-off, deployment or EHR acceptance is implied.

The completion review also corrects shared role and destination membership: only nonempty arrays of valid scope references grant access. Strings cannot grant substring permissions, including after mutable configuration changes. See the current receipt for regression evidence and remaining native boundaries.
