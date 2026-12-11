# Work packages and acceptance gates

**CD-00 partial source feasibility; CD-01–CD-05 bounded source preparation and offline tests complete; CD-06 conditional source/fictional browser probe tested; CD-07 optional benchmark/handoff source implemented; all native and operational gates remain open.** Close each task only on evidence at its actual scope (source, native or operational). No source or clinical acceptance has yet occurred. Use existing targeted tests, exact repository runtime and protected integration, not a new harness. Each implementation work package may be delivered as a coherent PR; consolidate related checks instead of opening a PR per control. Track-level issue/PR links and private evidence references are recorded as work is received. Refresh current main, existing issues and module inventory before starting.

## CD-00 — Native feasibility and design selection (first)

- [~] CD-00.1 Inventory existing reusable assets, supported clients, incumbent critical workflow and available licenses; compare native Microsoft controls/maintained components before bespoke code. Identify accountable clinical, transcription, information-security, records and platform owners; agree baseline and operational thresholds.
- [~] CD-00.2 In an authorised isolated environment, record and replay fictional audio on representative Teams desktop/web/mobile clients as applicable; test duration/size, format, microphone permissions, interruptions and peripherals. Verify supported source/connector capabilities against current Microsoft documentation and actual environment.
- [~] CD-00.3 Prove ordinary-role data-source authorization, restricted library/list access and atomic conditional claim or exclusive dispatcher on two simultaneous users. Confirm DLP, retention, tenant restrictions, licence and private deployment path.

[CD-00 feasibility decision, offline evidence and native gate](cd00-feasibility.md). **G0 HOLD: no native test executed.**

**Gate G0:** Native evidence supports chosen core design or documents a specific gap and qualified fallback; reject unsafe storage or inaccessible playback. No live tenant changes or real data. Record exact client/connector versions, source and limits. Dependencies: existing approved native environment access; no sibling runtime.

## CD-01 — Teams app, capture and durable submission

- [~] CD-01.1 Implement the minimal List/library contract and role-restricted app entry using qualified authoring tools. Define supported state transitions and source fixtures; ensure identifier and metadata validation, opaque job key and file names.
- [~] CD-01.2 Build clinician recording/replay/submit path, progress and clear retry/error states. Confirm durable audio and metadata before returning submission receipt; retain recoverable staging until reconciled.
- [~] CD-01.3 Qualify the vertical slice: successful audio round-trip, duplicate submit, aborted or interrupted upload, missing audio/metadata, invalid input, denied access, and retry reconciliation. Verify ordinary clinicians cannot access other clinicians' unauthorised jobs/files by direct URL or API.

[CD-01 source contract and authoring](cd01/native-authoring.md) · [logical storage contract](cd01/storage-contract.json) · [34-case offline evidence](cd01/evidence.json) · [22-case native matrix](cd01/native-tests.csv). CD-01.1 schema and model prepared; actual list/library and Studio entry unprovisioned. CD-01.2 candidate control formulas and commands prepared; native compile and transport not executed. CD-01.3 34 focused source tests passed; native roundtrip, ACLs, timing, exact-runtime CI and operational qualification pending. **G1 HOLD.**

**Gate G1:** One synthetic clinical dictation is reliably submitted and replayable by an authorised recipient; failed writes never look submitted. Dependency: G0.

## CD-02 — Transcriptionist queue and draft

- [~] CD-02.1 Create priority/age/service worklist, claim and controlled reassignment; enforce conditional update or approved single dispatcher and explicit state transitions. Provide accessible playback and draft entry, with revision history.
- [~] CD-02.2 Add minimal standard routing, in-app status/clarification and optional authorised generic Teams notifications; no email, confidential notification text, or dependence on notifications for task discovery.
- [~] CD-02.3 Verify concurrent claims (exactly one winner), stale updates, unauthorised cross-service reads and writes, playback on representative workstations, draft save/return, reassignment, routing retry and missed-notification recovery.

[CD-02 authoring and command contract](cd02/native-authoring.md) · [22 new offline tests and 34 CD-01 regression tests](cd02/evidence.json) · [native test matrix](cd02/native-tests.csv). CD-02.1 source oracle and schema prepared; CD-02.2 in-app routing, own-job status, clarification and return candidates prepared, notifications disabled; CD-02.3 56 combined source checks passed, native two-user contention, permissions, playback and recovery not executed. **G2 HOLD.**

**Gate G2:** Authorised transcriptionist can claim, play, transcribe and return; conflicts do not overwrite another actor's work. Dependency: G1.

## CD-03 — Clinical verification and record handoff

- [~] CD-03.1 Provide clinician review, comparison with audio, correction/clarification, version-specific approval and rejection. Make the verification state and current revision explicit; subsequent amendments invalidate old approval.
- [~] CD-03.2 Provide human-mediated transfer to the approved clinical record workflow, with patient/encounter/destination verification and explicit handoff confirmation. Use approved local templates or manual copy/paste; no automatic write-back.
- [~] CD-03.3 Verify stale revision rejection, wrong patient/destination hold, returned corrections, unauthorised approval, uncertain or repeated transfer reconciliation, and traceable approved text revision. Test whole workflow from recording to confirmed transfer.

[CD-03 verification/handoff authoring](cd03/native-authoring.md) · [36 new and 56 regression tests](cd03/evidence.json) · [36-case native test matrix](cd03/native-tests.csv). Source contract and tested offline oracle prepared; originating clinician only, revision-bound approval, unique pending transfer attempt, manual record readback attestation, confirmed-absence recovery and terminal transfer. No Studio/tenant/clinical-record simulation executed. **G3 HOLD.**

**Gate G3:** A synthetic dictation is accurately returned, verified and transferred in an approved simulation, without duplicate or unverified publication. Dependency: G2.

## CD-04 — Integrated safety, security and reliability (parallel design; release gate after G3)

- [~] CD-04.1 Complete privacy, clinical safety, threat and access-control review; verify real enforcement for ordinary clinician, transcriptionist, supervisor and unauthorised users including direct links/search/API and revoked access. Confirm records retention, DLP, approved region and no PHI in logs or notifications.
- [~] CD-04.2 Exercise faults: duplicate submits/flow replay, lost network, partial saves, permission loss, concurrent claims, stale approval, workflow outages and restoration. Demonstrate recovery from retained approved versions; reconcile every accepted job and in-flight artifact. Capture bounded, minimised failure evidence privately.
- [~] CD-04.3 Add restricted queue age, backlog, turnaround and failed-submission monitoring with explicit definitions, escalation ownership and alert/notification fallback. Verify count reconciliation and absence of sensitive narrative in reporting.
- [~] CD-04.4 Reuse exact-pinned PAC/CLI and applicable CareOps focused tests, solution packaging/import round-trip, existing public-source inventory, privacy and managed pre-push gate. Review diff, normal PR and all current-head checks; record receiving-main evidence and rollback.

[CD-04 integrated assurance and monitoring](cd04/native-authoring.md) · [31 new and 92 predecessor tests](cd04/evidence.json) · [40-case native matrix](cd04/native-tests.csv). Source threat/control mapping, integrity holds, restricted aggregate metrics and independent synthetic checkpoint comparison tested; actual privacy/retention approval, native security, full recovery, packaging, protected delivery and operational acceptance pending. **G4 HOLD.**

**Gate G4:** Safety and access-denial checks, data recovery and source delivery evidence pass; no unresolved material safety/security issue; native runtime separate from source qualification. Dependencies: G1–G3 for integrated tests; design/assurance begins at CD-00.

## CD-05 — Pilot, continuity and cutover

- [~] CD-05.1 Obtain separate approvals for restricted pilot environment, privacy/clinical safety, records, platform support and named custodians; provision only authorised groups and bindings. Record support runbook, approved fallback, training, rollback and incident escalation. Confirm actual entitlement and private release profile.
- [~] CD-05.2 Run fictional end-to-end native rehearsal, then only after approval a bounded real pilot with representative clinicians and transcriptionists. Measure turnaround, completion, missing or duplicate jobs, accuracy of handoff, usability and backlog; compare to locally agreed thresholds. Test support and restoration; pause on material harm or access breach.
- [~] CD-05.3 Reconcile incumbent backlog and in-flight work; define parallel service window, read-only legacy access and accountable transfer/retention plan. Explicit go/no-go with operational owners; preserve fallback until signed acceptance. Do not bulk migrate or retire the incumbent under source authority.

[CD-05 release, pilot, continuity and cutover runbook](cd05/native-authoring.md) · [37 new and 160 combined offline cases](cd05/evidence.json) · [33-case native/operational matrix](cd05/native-tests.csv). Source-only readiness evaluator, independent work-queue and cohort reconciliation, rollback rehearsal; no native deployment, approved thresholds, operational pilot or cutover. **G5 HOLD.**

**Gate G5:** Operational acceptance, approved cutover and recoverable fallback are evidenced. Dependency: G4 and separate pilot/production authorisation.

## CD-06 — Enhanced recording/playback (conditional)

- [~] CD-06.1 Identify actual workflow/peripheral gaps: pause/resume, seek, rewind, foot pedal, headset, insertion/overwrite, long dictations and accessibility. Promote safety-critical gaps to G0/G5 criteria.
- [~] CD-06.2 Qualify native capability or smallest maintained extension with supported device/client tests, isolation, version pin and rollback. Verify baseline works with extension absent; no unapproved local recording persistence or additional infrastructure.

[Conditional media/peripheral candidate and native-first decision](cd06/native-authoring.md) · [31 new source tests / 191 combined and 13 local browser checks](cd06/evidence.json) · [24-case native matrix](cd06/native-tests.csv). No actual workflow/peripheral gap or selected production extension established; actual Chromium diagnostic recorded MP4/Opus, held by candidate preflight. Optional enhancements remain Off. **G6 HOLD.**

**Gate G6:** Specific gap resolved on supported devices without regression; only selected features are delivered. Dependency: G0 for gap evidence; not otherwise an MVP dependency.

## CD-07 — Optional AI transcription and electronic-record interoperability

- [~] CD-07.1 Assess a separately approved speech service against human-transcribed fictional/consented benchmark material; measure clinical terminology, omissions/additions, medication/dose and identifier errors; require mandatory human review, data handling approval, licence, retention and cost evaluation. Default Off; no automated approval or external PHI disclosure.
- [~] CD-07.2 With clinical system owner, qualify an approved exchange interface, patient/encounter matching, document type, version and acknowledgement, duplicate prevention, failure recovery and explicit operator authority; default to existing manual transfer. Do not change native clinical-system authority.
- [~] CD-07.3 Independently qualify each selected option for absence, failure, rollback, access, reliability, audit and actual native permissions. Keep manual transcription and manual transfer working with options absent.

[CD-07 source contracts and native qualification](cd07/native-authoring.md) · [latest source verification](cd07/evidence.json) · [32-case native matrix](cd07/native-tests.csv). CD-07.1 benchmark evaluator prepared, no recognizer called; CD-07.2 same-row approved-document envelope and readback reconciliation prepared, no external publisher; CD-07.3 absence/failure/rollback exercised as source contracts, actual native options unselected. The shared authorization defects are corrected. **G7 speech and exchange HOLD independently.**

**Gate G7:** Separately authorised feature-specific source and native acceptance; no combined mandatory release gate for unselected options. Dependency: accepted baseline G5 for operational use. Independent investigation may proceed with approved synthetic inputs.

## Receiving and evidence rules

One delivery record per coherent increment: exact base/head, changed paths, source provenance, selected alternative and rationale, targeted checks executed and outcomes, native evidence limits, private evidence reference, protected check status, merge/main reconciliation and rollback. Mark unexecuted checks explicitly. Keep all deployment bindings, audio, clinical text and private receipts outside public Git. Link the sanitised issue and PR from the relevant task; create one programme issue initially and split implementation only when ownership or review boundaries warrant it. Do not change existing module owners or protections. Source approval is not tenant access, native activation, email authority, clinical acceptance or production change authority.

## Current completion boundary

[Remaining work, access requirements and native case inventory](remaining-work.md). The current reference-source candidate is checked against an actual repository checkout. Source preparation is complete at that scope; source admission, supported native app/flow authoring, operational acceptance and deployment are not complete.
