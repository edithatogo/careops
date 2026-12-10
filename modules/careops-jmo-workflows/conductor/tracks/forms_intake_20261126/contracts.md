# JMO workforce contracts

Edition 4 · 2 December 2026

Use the versioned source or schema linked under each contract for exact field names, types and choices. Contract status describes implementation and qualification separately. A proposed interface defines the first release target. Existing consumers keep the fields and keys of their installed edition until the corresponding change passes acceptance. [Design](design.md) · [Requirements](requirements.md) · [Conductor plan](plan.md)

<a name="jmo-c01"></a>

## JMO-C01 Canvas intake and application receipt

**Owner and version.** Workforce intake owner and app owner. The installed Canvas pilot saves a staging record. Local releases 0.6.1.0 and 0.12.1.0 implement the SharePoint-created `jmo-canvas-intake/1` adapter. Connected qualification is tracked in T05 and T09. The existing Forms contract remains the historical source for its established keys and recovery, covered by JMO-C12. [Canvas adapter](../../../canvas/intake_flow.py) · [Intake field and source schema](../../../intake/contracts.py)

| Interface | Keys and required fields |
| --- | --- |
| **Staging request** | A SharePoint row with one stable `IntakeKey` in the existing `canvas/<guid>` format, `Title`, `Contact`, `Service`, `Term` and `Supervision`. Require the expected mapping edition and authorised local source or reference using the configured intake binding. Derive row ID, saved actor and receipt time from SharePoint. Validate the allowlisted projection and grant before creating an application. |
| **Canonical write** | Retain the intake key, source identity, mapping edition, initial source values, received time and immutable case reference. Enforce the unique create key at the store. Keep the restricted cross-source pointer and case fields separately. |
| **Result read by Canvas** | Project the request ID and key, recorded time and status. `received` means the staging item exists. `accepted` requires a verified application ID and case reference. `held` carries the owned review reference and reason code. `rejected` records a validation or access failure. `unresolved` records an uncertain write and recovery scope. Expose the receipt only to its authorised audience. |

**Replay and acceptance.** Same key and approved values resolve to the saved receipt. Changed values preserve the original and open one discrepancy for review. Reconcile a lost reply by exact key before retrying. Separate valid submissions by the same person retain their own references. The developer receipt List is restricted to the custodian and stores `IntakeKey`, `RequestId`, `CaseReference` and `ApplicationId` for accepted requests. Its staging key is unique and indexed. The published app shows pending status until it finds that receipt. The developer intake adapter still awaits installation and connected qualification. [App and receipt List readback](../../../.private/conductor/forms_intake_20261126/workforce-walkthrough-20261201/developer-staff-capture-handoff.json) Holds and uncertain writes use the review queue. Verify those outcomes and receipt visibility through the connected Canvas entry point. [Packaged Canvas intake tests](../../../tests/test_canvas_staff_intake.py) · [Historical intake cases A01–A07](spec.md#acceptance-examples) · [T05–T09](plan.md#t05)

<a name="jmo-c02"></a>

## JMO-C02 Workbook and selection-sheet worklist

**Owner and version.** Workbook owner supplies the approved table. Workforce owns worklist decisions and receipt dates. Developer read back Selection Sheet Pilot 1.0.0.15 Off. The shared-table create-only and version-checked packages have their own editions. Use the exact package and marker edition recorded in the release receipt. [Selection-sheet guide](../../../selection_sheet/README.md) · [List schema](../../../selection_sheet/worklist.mjs) · [Marker configuration](../../../selection_sheet/workbook-marker-config.json)

**Records and transitions.** Read `ApplicationRef`, `UNIT` and `Selection Sheet Received` from the bound table. Keep the stable reference as required indexed unique text in the target List. Record the source file and table identity, source version, scope, snapshot and receipt. Map recognised `Complete` and `Outstanding` markers to `Received` and `Outstanding` in the workbook projection after confirmation. Blank and unrecognised markers need review. Unused rows, missing keys and duplicates receive explicit dispositions. The List owns staff follow-up status, officer, due date and receipt date. Verify a staff receipt using the applicable evidence and validated date fields.

**Access, replay and acceptance.** Restrict source, snapshot, receipt and List access to their approved audiences. Preview saves a private receipt with zero List changes. Create-only Apply adds eligible new cases. Replay preserves existing item versions, including a saved receipt and received date. Review changed or missing source rows manually. The optional SharePoint update must fence the current item version and preserve the staff edit when a competing change occurs. [Worklist checks](../../../tests/selection_sheet_worklist.test.mjs) · [Create-only test](../../../tests/test_selection_sheet_create_only.py) · [Conditional update test](../../../tests/test_selection_sheet_version_checked.py) · [T10–T13](plan.md#t10)

The owner review CSV is keyed by workbook SHA-256, table and worksheet row. It exposes repeated-name groups, unit presence and the marker class. Every named source row must be present once. Only rows the owner marks `confirm` can reach the existing proposal and unique-reference checks. Empty, held and excluded rows receive no assignment. [Review tool](../../../selection_sheet/backfill.py) · [Fictional tests](../../../tests/test_selection_sheet_backfill.py)

<a name="jmo-c03"></a>

## JMO-C03 Authorised campaign handoff

**Owner and version.** Campaign custodian owns the source and the workforce lead owns facility receipt. The packaged schemas are `jmo-initial/1` and `jmo-campaign/2`. The operating agreement is draft 0.2 pending owner confirmation. [Batch schema](../../../intake/contracts.py) · [Campaign revisions](campaign-revisions.md) · [Draft agreement](campaign-custodian-agreement.md)

**Keys and records.** Use the authorised issuer, campaign, receiving facility and round, stable batch ID and manifest edition. Retain source fingerprint, coverage, revision, expected count and authorising reference. Use an immutable application key from the custodian and stable preference identifiers with their effective revisions. A confirmed cross-source link names the canonical case and preserves each original source key.

**Access and transitions.** The approved publisher supplies the restricted library. Validate scope and provenance before admitting a row. Record per-row accept, unchanged, hold or withdrawal results and the acknowledged disposition. Identical replay reuses the receipt. Conflicting bytes, stale or unauthorised revisions and an ambiguous link hold for review. A partial export does not withdraw a missing case. Reopening requires recorded authority and a new eligible revision.

**Acceptance.** Complete A08–A11 for replay, partial writes, corrected preferences, withdrawal, a late reviewed match, reopening and wrong-scope denial. Reconcile the source and target count and each held row. Use the approved direct-role controls when the roster expands. [Campaign acceptance](spec.md#acceptance-examples) · [Intake tests](../../../tests/test_intake.py) · [T03](plan.md#t03) · [T25](plan.md#t25)

<a name="jmo-c04"></a>

## JMO-C04 Case requests, authority and exceptions

**Owner and version.** Workforce casework owner and site custodian. The 0.5.0.1 casework contract and subsequent pilot use the saved SharePoint request author and per-case grants. Staff Canvas exposes a subset of those requests. [Casework request and grant schemas](../../../intake/casework.py) · [Staff handoffs](case-handoffs.md)

**Keys and records.** A new CaseRequests item supplies a native request ID, the case reference in `Title`, `ActionCode` and `RequestReason`. Additional fields depend on the action, including expected sequence, task or review key, evidence edition and reference. Look up the original request and exact application. Verify the saved actor and a grant scoped to the case, service, required role and effective dates. Retain the authority reference and the saved outcome. For `workforce-close`, `ExpectedSequence` carries the positive major version of the review the officer saw (2 for version 2.0). Read the current display version and use the exact ETag captured before that check for the conditional write. Hold a stale, missing or unsupported reviewed version.

**Access and transitions.** SharePoint permissions govern direct read and write access. The action checks the grant and current case or task state. Duplicate requests reconcile by their exact keys. Stale or refused requests preserve the prior record. An open exception carries its owner, reason and source details. The `workforce-close` action uses a version-checked write and must read back the disposition before marking it closed.

**Acceptance.** Read current and superseded task versions, verify a worker correction and supervisor return, try the wrong actor and unrelated case, and inspect a denied or stale closure. The saved open exception must survive an unsuccessful write. [Casework tests](../../../tests/test_casework.py) · [Role access cases](intake-qualification.md#direct-access-cases) · [T08](plan.md#t08) · [T16](plan.md#t16)

<a name="jmo-c05"></a>

## JMO-C05 Screening task, evidence edition and review receipt

**Owner and version.** Medical workforce evidence custodian and assigned Ahpra or Google reviewer. JMOClinicianOnboarding 1.0.0.4 ran in developer for case 3. The four request actions, six SharePoint resources and role boundaries are defined in the source. [Screening schema](../../../clinician_onboarding/contracts.py) · [Staff handoff](../../../clinician_onboarding/STAFF-HANDOFF.md)

**Keys and records.** Open a task and submit a review against the application, role, claims edition and check-specific evidence edition. `ScreeningPayload` carries the edition and, for reviews, the source, reviewed time, capture and outcome fields defined by the check. Each file reference contains page, item ID and saved version. Keep unique indexed receipt keys scoped to application, role, claims edition, check, evidence edition and event type. Retain the previous versions and related exception keys.

**Access and transitions.** A verified workforce grant opens the task. The applicable reviewer grant authorises the finding. Each PDF must match case, role, capture and edition in the restricted versioned library. The approved Ahpra procedure uses the matched registration record. A completed Google review accounts for pages 1–5. An incomplete capture or incompatible finding routes to follow-up. An identical replay returns the existing receipt. A changed PDF requires a new edition for that check, with the unaffected check’s current receipt preserved.

**Acceptance.** Retain case 3’s verified current receipts, PDF versions and four replay outcomes. For the staff handoff, verify the saved actor, grants, current review query, PDF replacement and stale or incomplete review. Check exact file and run-history access in the applicable authorised scope. [Screening tests](../../../tests/test_clinician_onboarding.py) · [Staff tests](../../../tests/test_onboarding_staff.py) · [T14](plan.md#t14) · [T15](plan.md#t15) · [T22](plan.md#t22)

<a name="jmo-c06"></a>

## JMO-C06 Selection, approval and readiness

**Owner and version.** Service manager, workforce lead and applicable delegate. Use the 0.5.0.1 casework decision and evidence schemas as the local contract. The read-only readiness projection groups saved events by assignment and checks the effective role rules supplied by the owning team. The rule edition and authority reference are required. [Projection](../../../intake/commencement.py) [Casework decisions](case-handoffs.md) · [Recruitment workflow catalogue](recruitment.md) · [Recruitment tests](../../../tests/test_recruitment.py)

**Keys and records.** The selection packet identifies the case, funded position, service, term, capacity and any applicable interview occurrence, conflict and referee dispositions. Include the manager recommendation and the evidence and authority editions. Record each decision by current case sequence, evidence reference, hash, active actor, authority, decision, reason and time. Readiness separately links each required check to the responsible owner, applicable rule edition, outcome, expiry where needed and a verified source or exception reference.

**Access and transitions.** Share the assigned packet with the decision maker. Check grant and delegation at decision time. A recommendation can be approved, declined or returned through the applicable route. A material change or return requires a current revision. Preserve prior decisions. Use the approved stage rules to determine which evidence gates a conditional offer, an unconditional offer or commencement. A missing mandatory outcome leaves that stage held.

**Acceptance.** Use a complete packet and a returned packet with an evidence change. Verify conflicts, references and capacity, then confirm the current decision and refusal to replace it with a stale response. Exercise a blocked readiness check and the authorised handoff path. [Joined rehearsal](case-handoffs.md#joined-fictional-handoff) · [T02](plan.md#t02) · [T04](plan.md#t04) · [T18–T20](plan.md#t18)

<a name="jmo-c07"></a>

## JMO-C07 CareOps Approve request and decision receipt

**Owner and version.** Workforce owns the case and the CareOps Approve owner owns the decision workflow once qualified. The offline adapter maps the current recommendation to the CareOps request and decision schemas. The provider has a protected deployment and writeback qualification outstanding. [Adapter](../../../intake/approve_handoff.py) [CareOps request schema](https://github.com/edithatogo/careops/blob/main/careops-approve/contracts/request.schema.json) · [Decision schema](https://github.com/edithatogo/careops/blob/main/careops-approve/contracts/decision.schema.json)

| Interface | Required data and rule |
| --- | --- |
| **Submit** | Keep a private mapping from the unique case or engagement key, case revision and stage to the provider `requestId`. Send the required provider request metadata and a permissioned supporting reference. Retain role, site, start date, evidence edition, trusted routing rule version and authority scope in the JMO packet. Resolve the approver from the approved rule and grant, using the provider’s `assignedApprover` and configuration version fields. |
| **Receive** | Map `requestId`, `outcome`, `decidedBy`, `decidedAt` and the available provider response ID and reason to the original JMO revision and stage. Verify role, authority, evidence edition and current sequence before writing. Retain a stable provider receipt reference and terminal disposition. |

**Access, replay and acceptance.** Exchange reduced packets and restricted links. Snapshot the route at submission and claim the unique revision and stage before issuing. Reconcile an uncertain create by its stored provider reference. A repeated response returns the existing disposition. Keep a late response as history and write the current decision only through the qualified active route. Prove manager-only and required-delegate cases, returned and revised cases, a duplicate and a stale response with fictional inputs before switching writers. [CareOps implementation plan](https://github.com/edithatogo/careops/blob/main/conductor/tracks/medical_onboarding_20261103/plan.md) · [T28](plan.md#t28)

The CLI prepares a permissioned packet link and a stable opaque request ID for the revision. It retains the manager, delegate and route version. On return, the CLI checks the responder and decision time. Approved and rejected current responses can go to the existing case writer. Failed and cancelled responses leave the case held. A superseded response remains historical. The provider schema offers no return-for-revision outcome. Workforce continues to use the existing delegate-return action for that decision. [Provider-schema and replay examples](../../../.private/conductor/forms_intake_20261126/workforce-walkthrough-20261201/careops-approve-qualification.json)

<a name="jmo-c08"></a>

## JMO-C08 Process events and Workforce BI

**Owner and version.** Workforce planning owns the measures. CareOps Process and Workforce BI owners accept their respective projections. Proposed `jmo-workforce-event/1` and aggregate projection. [Process event schema](https://github.com/edithatogo/careops/blob/main/modules/careops-process/schemas/ocel2-careops.schema.json) · [Workforce BI release source](https://github.com/edithatogo/careops/tree/main/modules/careops-workforce)

**Keys and records.** Use a stable event ID derived from the saved source event and revision. Carry a pseudonymous case or task key, approved stage, event type, timestamp, outcome and revision. Include service or term only at approved granularity. Project submitted, assigned, returned, revised, decided and closed events to the Process contract. Publish aggregate counts and durations by approved period and cohort. Include definitions, denominators, missing-data dispositions, refresh time and source edition.

**Access and replay.** Keep private source and identity mappings within their authority. Deduplicate by event ID. Hold conflicting payloads and retain corrected or superseded event history. Process and BI consume observations. Business owners retain decision and case write authority.

**Local implementation.** The Process CLI reads saved decision and capacity event rows with `IntakeKey`, `Stream`, `Sequence`, `CaseReference`, `State` and `Created`. It derives stable pseudonymous keys from a private key and source namespace, normalises the saved timestamp to UTC and holds a conflicting revision. The projection carries stage, outcome and revision. Full stage coverage, the field allowlist and the aggregate feed remain in T29 and T30. [Projector](../../../intake/process_export.py) · [Projection tests](../../../tests/test_process_export.py)

**Acceptance.** Reproduce counts, waiting time, returns and readiness from known fictional receipts and compare with the worklist. Exercise replay, late events and incomplete denominators. Verify refresh, report links and the intended audience boundary before release. [Local integration boundaries](careops-integration.md) · [T29](plan.md#t29) · [T30](plan.md#t30)

<a name="jmo-c09"></a>

## JMO-C09 Solution deployment, target and recovery evidence

**Document-set interface, edition 1.** The document custodian keys each deliverable by document-set edition, kind and source revision. Record the template identity and fingerprint, source commit, figure or capture references, saved output fingerprint, access scope and validation receipt. The local edition register links the CHHHS Office files, Mermaid sources, rendered Gantt charts and Sway import source. Each native Sway receipt records its service identity, owner, viewing scope, imported edition and observed content. A prepared import stays pending until the custodian can open and check the saved Storyline. If a response is lost, inspect the existing item before repeating the import. Preserve earlier editions. Verify access under the authorised rehearsal scope. [Edition workflow](walkthrough.md#illustrated-document-editions)

**Owner and version.** Release custodian. Deployment evidence contract edition 1 applies the existing PAC qualification route to each solution identity and package edition. [Project workflow](../../workflow.md) · [Recruitment release verifier](../../../intake/verify_release.py) · [Screening release and recovery](../../../clinician_onboarding/PILOT-RELEASE.md)

**Keys and records.** Record source commit, tool versions, solution identity/version, package hash, workflow IDs and expected state. Check portable connection references and environment-variable definitions. The target record supplies exact environment, site, lists and libraries, connection owner, permissions, versioning and unique key schema. Keep native values and logs in the private binding and verification record. Managed test has separately approved settings and a compatible recovery path.

**Access and transitions.** Build and compare offline. Qualify and bind the exact approved target, then read back installed definitions and state. Use an authorised fictional runtime window where needed. When a write or import is uncertain, inspect the exact job and saved state before further mutation. End the rehearsal with the applicable Off readback. Record deployment, actual run and role acceptance as separate observations.

**Acceptance.** Compare the local build to the eligible native export. Verify a second target’s bindings, installed versions, permissions and Off states. Use the existing managed test baseline and verify recovery on the selected route. [Historical cases A11–A12](spec.md#acceptance-examples) · [T22](plan.md#t22) · [T23](plan.md#t23) · [T24](plan.md#t24)

<a name="jmo-c10"></a>

## JMO-C10 Offer release and receiving-team receipts

**Owner and version.** Authorised issuer and HR own the offer and contract records. The relevant team owns each later receipt. Recruitment Bootstrap 0.5.0.1 models offer acceptance and onboarding handoffs. Native issuer, provider and document template verification remain open. [Recruitment flows](recruitment.md) · [Platform and document routes](platform-and-licensing.md)

**Keys and records.** Tie each draft or task to the case and approved evidence or offer edition. Keep document kind, source revision, template and clause edition, output revision, effective dates, recipient or receiving role, decision or acceptance reference and provider receipt where used. Carry the minimum packet for contract, payroll, orientation, provisioning and receiving manager. Use a stable delivery or task key through retries.

**Access, transitions and acceptance.** Restrict drafts, issued versions and provider links to the authorised audience. Keep draft, verified issue, acceptance and owning-team completion distinct. For an uncertain delivery resolve the provider state before repeating the action. Rehearse a duplicate, return, withdrawal and date change, and verify the receipt from each owning system or approved manual route. Preserve approved human edits and issued history. Queensland Health email requires express user approval of the specific message and all recipients. [MVP handoff review](mvp-review.md#gaps-and-order-of-work) · [T20](plan.md#t20) · [T21](plan.md#t21)

The local readiness reader takes one case, its active decision evidence and assignment, saved CaseEvents, a role-rule edition and receipts from the named owners. It selects the latest event in each exact service and term stream. Offer acceptance must refer to the approved decision, and each downstream handoff must refer to that accepted offer. Extra owner receipts use the assignment, rule edition, gate, source revision, occurrence time and receipt reference. Payroll, role-specific checks, the actual start and withdrawal or deferral retain their own evidence. Conflicting receipts for the same revision stop the projection. [Six fictional scenarios](../../../.private/conductor/forms_intake_20261126/workforce-walkthrough-20261201/commencement-qualification.json) · [Tests](../../../tests/test_workforce_handoffs.py)

<a name="jmo-c11"></a>

## JMO-C11 Worker, assignment and later lifecycle

**Owner and version.** Workforce, roster owner, medical education and medical administration. The cumulative Dataverse 0.12.0.4 candidate retains earlier local lifecycle command and fixture evidence. Team ownership, app publication, restricted-field verification and managed update belong to the separate Dataverse follow-on. [Dataverse contract assessment](dataverse-delivery.md#conductor-contract-assessment) · [Rotations, assessments and registration](../../rotations-and-registration.md)

**Keys and records.** Link the accepted application to a worker and one or more dated assignments. Store the assignment reference, position and service, term and effective dates, FTE and approved supervision or capacity references. Assessment and registration packets carry an applicable pathway, form or assessment edition, next owner and authoritative outcome reference.

**Access, transitions and acceptance.** Keep payroll, roster, assessments and registration in their owning systems. Restrict sensitive fields and expose only the handoff or aggregate required for the role. A revised or cancelled assignment retains its predecessor and triggers review of the affected handoffs. Reconcile a split placement, revised term, assessment handover, overdue requirement and applicable registration outcome against the source. Approve any optional Job Planning or registration assurance interface before consumption. [T31–T34](plan.md#t31)

<a name="jmo-c12"></a>

## JMO-C12 Historical Forms provenance and archive recovery

**Owner and version.** Workforce records owner and release custodian. Preserve the historical Forms profile and A01–A12 tests from the 0.5.0.1 release path. The Canvas-first release keeps the Forms trigger Off. [Source identity and recovery](spec.md#one-application-per-response) · [Intake tests](../../../tests/test_intake.py)

**Keys and records.** Forms uses the registered immutable source UUID plus response ID, along with its mapping edition and original allowlisted answer projection. Preserve links to existing applications, review dispositions and approved revisions. Keep a recoverable source and keys under the applicable retention agreement.

**Access, transitions and acceptance.** Withdrawn or archived applications retain their recorded identity and relevant history. Verify replay across archive and restore, protect key changes and hard deletion, and use the approved records route for any migration. Closing the prior writer and reconciling both inventories precede a target switch. Show no duplicate now-current application or task after a restore or delayed replay. [A01–A07](spec.md#acceptance-examples) · [T17](plan.md#t17)
