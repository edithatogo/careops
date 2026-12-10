# JMO workforce implementation plan

Edition 8 · 2 December 2026

The active checklist covers the staff Canvas release, workbook reconciliation, screening, approvals, managed test and the named follow-ons. The [requirements](requirements.md), [design](design.md) and [contracts](contracts.md) define the scope. Match the checklist IDs to [track metadata](metadata.json). Each task closes on its stated evidence, with local, installed, connected and operational results recorded at the level achieved. [Project workflow](../../workflow.md)

The 9 December workbook checkpoint below supplements this edition's earlier baseline. The wider task and release gates remain open at their recorded statuses.

## Remaining issues and release order

The 2 December developer audit found 14 installed flows Off. Of 24 retained runs, 22 succeeded. Two earlier screening runs failed while parsing a plain email address. All nine runs on screening 1.0.0.4 succeeded. Eleven recruitment flows had no retained runs. The staff intake adapter is the fifteenth flow in local package 0.13.0.1. The walkthrough records all 16 published app screens. Use those receipts as the starting point. [Developer audit](<../../../../outputs/JMO workforce walkthrough 2026-12-01/editions/v004/sources/flow-audit/report.md>) · [Per-flow register](<../../../../outputs/JMO workforce walkthrough 2026-12-01/editions/v004/sources/flow-audit/edition-register.json>) · [Walkthrough and requirement coverage](walkthrough.md)

Start three jobs in parallel. The app owner obtains the staff app’s editable source. The flow maintainer checks the shared recruitment actions. The screening custodian reconciles the two saved requests for case 3. The workbook owner and CareOps integrator can also start their reviews. Only the custodian operates the fictional developer case. Use the approved bindings for import. A separately authorised window covers the named fictional runs and replays.

### Staff intake and assigned work

The app owner and SharePoint custodian can qualify intake independently of the queue repair. T06 has local package proof. On the restricted receipt List, inspect the existing columns and permissions, add the missing writable plain-text `Note` column `SourceSnapshot`, then rerun the binding check. Verify `RichText`, `AppendOnly` and `ReadOnlyField` are false and the intake key is unique. Bind the adapter and import it Off.

In an approved window, use the consented app to save and reopen one fictional application. Match its saved author, submission key, request, application and case reference. Replay the same submission, including after a lost reply. Reopening must show one canonical case and receipt. Changed answers preserve the original and raise one owned review. Keep an unacknowledged submission on its original key. [T05](#t05) · [T06](#t06) · [T09](#t09) · [Intake adapter](../../../canvas/intake_flow.py) · [Binding checks](../../../canvas/build.py)

The published staff app opens case 3 by reference and shows its five open exceptions. Its assigned queue failed on refresh. PAC found no editable screens in the retained staff app copies. Obtain the current authoring source for the same app ID. Apply the existing queue identity fix on entry and refresh, and include the officer’s reviewed exception version in the close request. Compile both changes in the same app edition. Compare both app IDs, published and portable hashes, all six staff sources and the three target-specific links for selection sheets and evidence.

On the same developer app, an assigned fictional case must appear, filter and reopen after refresh. An unassigned case must stay out of that queue. A missing identity must show a clear error. Verify that direct lookup still opens the permitted case, current receipts and exception detail. Use direct lookup while queue qualification is pending. [T07](#t07) · [T08](#t08) · [T14](#t14) · [Queue source and publication evidence](careops-integration.md#workforce-application-release-2-december-2026)

### Recruitment flow errors

The flow maintainer should use the existing 15-row register to record each component’s saved definition, trigger, affected action and result. All 11 older recruitment definitions contain schema patterns and flattened dynamic List writes. Nine also parse a plain actor email as JSON. Exercise one fictional example per distinct connector operation and actor shape. Reuse the screening and selection-sheet fixes where applicable. Pass a typed actor object, keep input validation in explicit workflow checks and send the dynamic create payload as one SharePoint `item`. Correct the shared builder where its callers agree, then compare all affected generated definitions. Include a malformed request, an unauthorised actor and replay.

In 0.12.2.2 the late-match acknowledgement changed in case handoffs. Keep the late match pending for a missing or mismatched review. Replay the matching acknowledgement and confirm one resolution for that revision. [Casework builder](../../../intake/casework.py) · [Recruitment fixtures](../../../tests/test_recruitment.py) · [T03](#t03) · [T17](#t17) · [T23](#t23)

Before releasing a flow for use, record its own fictional trigger, expected write or refusal, saved result, replay and final Off state. A representative run qualifies the shared operation only. Retain a per-flow disposition for any untested path, including the Forms-first intake parked Off. Check any SharePoint HTTP operation against its exact binding and policy. Preserve the two corrected screening definitions and reuse their edition-1 receipts. [Flow-by-flow findings](<../../../../outputs/JMO workforce walkthrough 2026-12-01/editions/v004/sources/flow-audit/edition-register.json>) · [T24](#t24)

### Case 3 screening and exception closure

The screening custodian starts with the saved Ahpra replacement. Its content is version 3.0 and its metadata brought it to 4.0. Requests 18 and 19 both ask to **start** edition 2. Compare their saved author, action, case, evidence edition and grants with the trigger filter, polling schedule, run history and task keys. Three skipped polls left the cause open. If a task exists, reconcile its version. Otherwise align a fresh window with a scheduled poll, renew only the custodian’s required fictional grant if it has expired, and use the supported recovery for one reconciled start.

Submit the single review only after its task and exact PDF version are verified. Pass when Ahpra edition 2 has one task and one current review after replay, edition 1 remains in history, and Google receipt 4 stays current at edition 1. Read both flows Off and reconcile any in-flight runs at the end. If recovery is uncertain or the window expires, preserve both requests and leave the review pending. [T14](#t14) · [T15](#t15) · [Saved replacement](../../../.private/conductor/forms_intake_20261126/workforce-walkthrough-20261201/native-edition-outcome.json) · [Poll history](../../../.private/conductor/forms_intake_20261126/workforce-walkthrough-20261201/trigger-live-observation.json) · [Final flow states](../../../.private/conductor/forms_intake_20261126/workforce-walkthrough-20261201/native-edition-continuation.json)

The casework owner qualifies **Workforce close** separately. Version 0.13.0.1 already checks the submitted `ExpectedSequence` and uses the current ETag for the write. After the app carries the displayed version, verify the installed flow’s connection instance, List and policy. Use a dedicated fictional exception. A missing version, an edit before processing, a competing edit before the write, or a refused write must leave it open with a recorded reason. Capture the actual conflict or policy response. Refresh and close the current version once, then read back the saved state after replay. Keep the exception with its owner if the connector refuses the operation. [T16](#t16) · [Local race and closure evidence](careops-integration.md#workforce-application-release-2-december-2026)

### Workbook and workforce decisions

The 2 December frozen workbook baseline had 616 rows, including 393 named rows, 19 repeated-name groups and one named row without a unit. That earlier review asked the workbook owner to confirm the source edition, named table, unit and term, the meaning of `complete` and the unique `ApplicationRef` on the private review sheet. The package-specific work was to preview a bounded batch on create-only 1.0.0.19, reconcile missing, duplicate, ambiguous and changed rows, and verify that replay and refresh preserve a fictional staff receipt and date. The nine successful developer runs were on 1.0.0.15.

Qualify the optional 1.0.0.20 update only if its exact version-checked write is permitted. Keep the standard List Edit route and the 1.0.0.21 create-only recovery available. [Workbook review sheet](../../../.private/conductor/forms_intake_20261126/workforce-walkthrough-20261201/workbook-owner-review.csv) · [T10](#t10) · [T11](#t11) · [T12](#t12) · [T13](#t13)

**9 December workbook checkpoint.** The earlier import of live workbook edition 513.0 created 329 List items and left 78 rows outside that import. An unchanged replay created no additional items. The earlier selection-sheet interpretation mapped Complete to Received, Outstanding to Outstanding, and blank or unfamiliar values to Needs review; it recorded the workbook's report, not staff confirmation of receipt. These counts and holds describe the earlier approach, not the user's requested synchronisation rule. [Import receipt](../../../../work/jmo-operational-sync-20261208-01a25486/continuation-1208/completion-receipt-20261209.json)

The earlier Mac-based refresh completed its first ordinary scheduled cycle at 02:00:26 Brisbane time on 9 December, with 329 matches and zero List updates. A separate fictional item demonstrated a source-only update and stale-version refusal. The Mac refresh later stopped after a failed capture, with no List update intent in its journal; preserve its recovery evidence. At 13:44 Brisbane time a metadata-only read found workbook version 538.0, newer than the last successful cycle's 513.0. The existing Power Automate flow read back Draft, while its saved Excel and SharePoint connections read Connected. No actual changed workbook value has been proven to reach the List. [First scheduled run](../../../../work/jmo-operational-sync-20261208-01a25486/continuation-1208/deployment-eec23cb/first-scheduled-run-verification-20261209.json) · [Fictional conditional-write receipt](../../../../work/jmo-operational-sync-20261208-01a25486/continuation-1208/fictional-etag-qualification-20261209.json) · [Current metadata and stopped-run evidence](../../../../work/jmo-operational-sync-20261208-01a25486/continuation-1208/direct-flow-correction-readback-1796788006674.json)

**Corrected direction.** Use Power Automate to synchronise the live workbook mechanically into the user-selected separate source-only SharePoint List. Repeated names and identical rows are source rows, not reasons for applicant review or exclusion. Preserve the existing staff follow-up List and its data, rules, delegations, access and notification settings. The earlier 78-row hold must not become a new business rule.

**Mirror engineering checkpoint, 9 December.** The positional mirror flow, schema and provisioning contracts are integrated as local source and have focused fictional tests. The candidate retains an unconditional stop before its connector actions, and the native provisioning entry point is also blocked. No mirror List or new Power Automate flow has been created or activated. Before deployment, qualify the Excel connector's exact workbook and table identity, complete ordered column schema, pagination and update behaviour, and a genuine changed-source run. A retained 119-column header map describes workbook version 513.0, not verified live schema. The source-only mirror presents values by workbook position; an interrupted run may leave a partial snapshot visible until recovery. The workbook and existing worklist have distinct access, and the destination site's inherited access differs from the worklist's direct assignments. Agree and verify the new List's own initial access before copying data; do not change existing permissions. The retained Excel and SharePoint connections were Connected under the pinned account, which does not prove access to the selected Excel table. [Connection readback](../../../../work/jmo-operational-sync-20261208-01a25486/continuation-1208/mirror-connection-account-readback-20261209.json) · [Private access plan](../../../../work/jmo-operational-sync-20261208-01a25486/continuation-1208/mirror-access-plan-1796789367536.json)

The retained version-513 workbook metadata describes 16 visible worksheets and six named tables across four worksheets; 12 worksheets have no named table. The current Power Automate candidate covers Table5 only and cannot be called a full-workbook mirror. A separate local read-only Office Script and variable-width List record contract now cover fictional sheets, positional values and reported cell types, including hidden and empty sheets, duplicate and interior blank rows. A fictional capture and recovery model and an unbound Power Automate shell were prepared; the shell stops before connector access and does not implement the native sync. Seventeen focused fictional tests, including a reader-to-schema integration test, passed; they do not establish native compilation or operation. The reader uses values-only used ranges and excludes trailing wholly blank or formatting-only cells and workbook formula and format fidelity. Reconcile live worksheet structure without inspecting applicant rows, then qualify the script, the Power Automate integration, consistent source version, List indexing, access and changed-source result. Workbook bytes were not changed by the metadata or fictional checks. [Workbook-structure metadata](../../../../work/jmo-operational-sync-20261208-01a25486/continuation-1208/workbook-structure-metadata-20261209.json)

No-notification qualification must include the destination List's rules and subscriptions and Power Automate's own failure notifications. [Microsoft documents](https://learn.microsoft.com/en-us/power-automate/understand-flow-failure-notifications) that the service can email flow owners or co-owners after some failures and can send a weekly digest. An absent email action does not prove that no platform notification can be sent. Do not change notification settings or add recipients to address this without the user's direction.

**Next actions and owners.**

- **Workbook refresh — coordinator and flow maintainer:** implement the direct Power Automate sync to the separate source-only List, including repeated source rows without human identity adjudication. Qualify complete reads, safe updates and a genuine changed-workbook result; maintain the existing privacy and no-notification constraints. The previous SharePoint HTTP action was blocked by a connector policy, so qualify the actual selected operations rather than assuming that action is available. T10–T13 remain open until their applicable sync evidence exists.
- **Staff app and intake — app owner, Canvas maintainer and workforce custodian:** qualify the connected save, reopen, replay and recovery path, queue paging, case actions and the applicable direct-access checks. T06 retains its local completion; the custodian queue demonstration and local fictional tests do not close connected T05 and T07–T09.
- **Screening and closure — screening maintainer and evidence custodian; casework flow owner and site custodian:** reconcile the saved edition-2 screening requests and current receipt, then qualify the app actions. Independently qualify the version-checked close and refusal paths. T14–T16 remain open.
- **Authority and decisions — medical workforce policy owner, HR delegation owner, campaign custodian and workforce lead:** identify the current applicable instruments and record unresolved stage, signing, acting and campaign questions as decision points. The [authority decision map](../../../../work/jmo-authority-decisions-20261209/decision-map.md) is an options aid, not an adopted rule or delegation. T01–T04 and T18–T21 retain their existing gates.
- **Managed test and access — release custodian with the app and site owners:** reconcile exact package identities, bindings, recovery and current saved flow states, and qualify ordinary-role direct access. The 6 December staff readback recorded version 0.13.0.2 and 15 flows Off; it does not establish the separate onboarding or selection-sheet managed imports. T22–T25 and first-cohort acceptance T26 remain open. [Release and access evidence](../../../../work/jmo-qualification-evidence-20261209/release-access-evidence.md) · [6 December staff readback](../../../.private/conductor/forms_intake_20261126/workforce-deployment-version-20261202/managed-test-readback-20261206.Bimjm9/readback.json)

**Authority and decision follow-through.**

The user's current direction is to keep existing rules and delegations unchanged, record ambiguities as future decision points, and bring questions to Dylan rather than contacting other people. The following earlier responsibility descriptions remain historical context; they do not authorise contact or changes.

The workforce lead, campaign custodian and HR owner can resolve the outstanding source decisions while technical work proceeds. Use the approved screening rule to settle the workbook’s IMG marker, record the campaign agreement and effective appointment delegation, and resolve the outstanding PPG register entries with their custodian. Eighteen relevant CHHHS entries were identified, with ten retained texts checked.

Verify the selection packet and a return followed by a revised, evidence-bound delegate decision. The issuer checks the approved offer wording, saved document and separate issue receipt. HR and medical administration acknowledge their own commencement gates, including withdrawal, deferral and actual start. Use the 28 fictional events and six scenarios already reconciled to test the receiving handoffs. Retain the existing authorised route for any unresolved handoff. [Policy source register](../../../../work/jmo-ppg-walkthrough-20261201/policy-source-register.md) · [T01–T04](#source-and-authority) · [T18–T21](#decisions-and-commencement) · [Commencement exercise](../../../.private/conductor/forms_intake_20261126/workforce-walkthrough-20261201/commencement-qualification.json) · [T28](#t28)

### Managed test, CareOps and operational release

The release custodian starts with the existing managed screening export 1.0.0.4 and its recovery copy. Confirm the approved test identity, bindings and effective connector permissions through CLI. If the Dataverse session still reports `AADSTS70043`, Dylan renews that workload’s retained PAC sign-in. Re-read the exact target. Compare solution ownership and component IDs with the combined unmanaged Workforce 0.13.0.1 candidate before importing. Choose one active writer per component.

Qualify screening on its own, and promote the staff and workbook slices after their developer checks. Import each selected managed package Off. Read back versions, bindings and states. A separately approved rehearsal records final Off states, outstanding runs and the recovery version. Leave a failed slice at its last qualified edition. [T22](#t22) · [T23](#t23) · [T24](#t24) · [Managed screening recovery](../../../clinician_onboarding/PILOT-RELEASE.md)

CareOps PR #241 has merged. On 2 December the Workforce module was absent from protected main at `54cd401a`, issue #372 was open, and candidate `8e804e81` had no PR from its branch. The suite integrator starts with the 348 reported locations in the first refused batch, including 250 on lines already present on main. Review the whole outgoing range, remove prohibited content, record verified false positives through the installed process and rerun the guard on the resulting head. Reconcile with current main, run the required checks, record the protected merge revision and verify the receiving files and clean local sync. Keep the source patch private while admission is held.

With each receiving owner, qualify one Approve receipt for the current case revision after a Workforce return and revised recommendation. Replaying a stage event must leave one Process observation. Reconcile Workforce BI denominators, refresh and audience on the agreed aggregate feed. [GitHub readback](../../../.private/conductor/forms_intake_20261126/workforce-remediation-20261202/careops-admission.json) · [T27–T30](#careops)

Wider staff access and real cases follow separate authority. Verify the ordinary-role direct app, List, item and file checks, then have the workforce owner accept a bounded first cohort and its recovery route. Term and FTE changes, assessment and registration, Medical Job Planning references and the Dataverse follow-on keep their existing owners and prerequisites. [T25](#t25) · [T26](#t26) · [T31–T34](#later-lifecycle)

<a name="staff-guidance-and-schedule"></a>

## Workforce delivery schedule and staff guidance

Use the overview and five workstream Gantt charts to sequence the 34 checklist items. Week 1 begins on Monday 4 January 2027 solely as a calendar anchor for the illustration. Durations are planning estimates. The later lifecycle chart starts at its own authorisation. T06 has packaged local proof. The other 33 entries retain their recorded open or in-progress status. The custodian and workforce lead set actual dates when the relevant evidence, permission or receiving owner is available.

The release custodian can reuse the v004 PowerPoint and private Sway readback for all 16 app screens. The six CHHHS Word files retain edition v003. Record a new document edition if a qualified repair changes the staff instructions. T24 holds the release record and T26 holds workforce acceptance. [Schedule and task groups](schedule/README.md) · [Document and recovery contract](contracts.md#jmo-c09) · [Staff walkthrough](walkthrough.md#illustrated-document-editions)

### Edition 8 implementation checkpoint

The site custodian added `SourceSnapshot` to the existing fictional intake receipt List. Independent readback confirmed a plain-text multiline field with write enabled, no append mode and the original unique intake key. This completed the receipt schema repair in [T05](#t05). The receipt List still awaits a submission from the installed adapter. The developer lookup returned HTTP 404 for the adapter. [Receipt field](../../../.private/conductor/forms_intake_20261126/workforce-edition8-implementation-20261202/receipt-field-verify.json) · [Flow state](../../../.private/conductor/forms_intake_20261126/workforce-edition8-implementation-20261202/developer-flows-readback.json)

Case 3 had no assigned officer. A version-checked update recorded the sole test custodian as the assigned officer. The indexed SharePoint query returned the case twice and excluded the unassigned test identity. Direct lookup also returned case 3. The published Canvas queue still needs the revised app and a connected refresh and paging run for [T07](#t07). [Assignment and query readback](../../../.private/conductor/forms_intake_20261126/workforce-edition8-implementation-20261202/queue-assignment.json)

The two existing Ahpra edition-2 start requests are both version 1.0, with the saved custodian and matching case scope. Both exact grants were effective at submission and have since expired. The scoped read found no edition-2 receipt. The Google edition-1 review remains current. All 14 installed developer flows read Off and both screening histories contained zero active runs. [Case and grant readback](../../../.private/conductor/forms_intake_20261126/workforce-edition8-implementation-20261202/case3-screening-readback.json) · [Flow state](../../../.private/conductor/forms_intake_20261126/workforce-edition8-implementation-20261202/developer-flows-readback.json)

The custodian binding read verified the four distinct Lists, their key indexes, versioning and their single-custodian permissions. The verified developer settings for 0.13.0.2 contain the site and four List identities. The connection reference still needs an instance. The app projection excludes the private snapshot. [List binding readback](../../../.private/conductor/forms_intake_20261126/workforce-edition8-implementation-20261202/staff-intake-binding-readback.json) · [Settings verification](../../../.private/conductor/forms_intake_20261126/workforce-edition8-implementation-20261202/developer-intake-0.13.0.2.settings-verification.json)

CareOps Workforce 0.13.0.2 includes the queue repair and the reviewed-version input for closure. It reconciles the staff intake receipt and repairs the legacy parser and connector inputs in 11 recruitment flows. PAC read back both app identities and 15 inactive flows. The local package includes the retained selection-sheet, screening and staff intake definitions. The connected developer app and the installed connectors still require their own checks. [Package readback](../../../.private/conductor/forms_intake_20261126/workforce-remediation-20261202/implementation/release-0.13.0.2/package-readback.json) · [Source and test evidence](../../../.private/conductor/forms_intake_20261126/workforce-remediation-20261202/implementation/implementation-receipt.json)

The fictional checks kept one application through campaign replay, staff handoffs and a revised decision. For [T29](#t29), the CLI projected six capacity and decision events at fictional timestamps to one pseudonymous case. A duplicate and reordered input produced identical output. The receiving service has its own acceptance step. The full suite passed 172 tests against the rebuilt recruitment fixture and the updated package. The existing selection-sheet package passed the 257-case create and replay control, including preservation of the recorded receipt. [Fictional suite](../../../.private/conductor/forms_intake_20261126/workforce-edition8-implementation-20261202/full-post-merge-suite.log) · [Process projection](../../../.private/conductor/forms_intake_20261126/workforce-edition8-implementation-20261202/same-case/observations.json)

The Dataverse CLI rehearsal exercised 83 fictional checks. It verified the historical application archive and restore, the split FTE limit across two placements, a mid-term cancellation and receipt of roster reconciliation. It also verified reassigned assessments, three registration pathways and suppression of small reporting cohorts. The roster owner and education team still need to validate their sources and roles. [Dataverse rehearsal](../../../.private/conductor/forms_intake_20261126/workforce-edition8-implementation-20261202/dataverse-rehearsal/edition8-scenarios.log)

The managed screening candidate matches both saved definitions and the retained managed export. The ZIP records two inactive flows and blank settings. A verified managed-test binding and connected import are still required for [T22](#t22). All 14 developer flow definitions and states matched the first read after the two SharePoint changes. [Managed package check](../../../.private/conductor/forms_intake_20261126/workforce-edition8-implementation-20261202/managed-screening-preflight.json) · [Final developer readback](../../../.private/conductor/forms_intake_20261126/workforce-edition8-implementation-20261202/developer-flows-final-readback.json)

CareOps PR 241 is merged. The Workforce recruitment module is absent from protected main, and issue 372 remains open. The integrator still holds publication of the reviewed source behind the privacy gate. [Admission check](../../../.private/conductor/forms_intake_20261126/workforce-edition8-implementation-20261202/careops-admission-status.json) · [Protected main](../../../.private/conductor/forms_intake_20261126/workforce-edition8-implementation-20261202/careops-main.json)

### Developer qualification on 2 December

Power Platform CLI installed CareOps Workforce 0.13.0.2 in the existing developer solution. The scoped import updated the staff app and 11 recruitment definitions and installed the staff intake adapter. The adapter read back Off with the verified SharePoint connection and four fictional List targets. The published staff app matched the repaired package byte for byte. The three existing Dataverse plug-in steps read Enabled. [Import and readback](../../../.private/conductor/forms_intake_20261126/workforce-edition8-implementation-20261202/resume-20261202-120110/developer-scoped-readback/native-checks.json)

The private SharePoint query returned the sole custodian's assigned fictional case once after import. Direct lookup still opened it. The walkthrough owner refreshed the published Canvas player as the custodian. The assigned case appeared after applying the exact prefix and service. A nonmatching prefix returned an empty queue. Opening the assigned case showed Ahpra pending, the current Google result and five open exceptions. The selected exception showed its owner and next step. [Player readback](../../../.private/conductor/forms_intake_20261126/workforce-remediation-20261202/implementation/developer-player-queue-readback-20261202.json)

Paging and access under the other roles remain open under [T07](#t07), [T08](#t08) and [T25](#t25). The intake replay and flow execution checks require an approved run window under [T09](#t09) and [T24](#t24). [Queue and case readback](../../../.private/conductor/forms_intake_20261126/workforce-edition8-implementation-20261202/resume-20261202-120110/case3-queue-post-import.json)

The existing screening and selection-sheet workflows were added by component ID. The solution contains 15 workflows, two Canvas apps, 27 environment variable definitions and five connection references. Every developer flow read Off after consolidation. Both screening histories had zero active runs. The two Ahpra edition-2 requests await processing. The CLI found no edition-2 receipt. [Component membership](../../../.private/conductor/forms_intake_20261126/workforce-edition8-implementation-20261202/resume-20261202-120110/developer-reference-membership-by-name/result.json) · [Flow state](../../../.private/conductor/forms_intake_20261126/workforce-edition8-implementation-20261202/resume-20261202-120110/developer-flows-final-after-selection.json)

The selection-sheet workflow uses create-only 1.0.0.19. The saved setting still specifies Preview. Nine fictional package tests passed. The 257-case rehearsal verified replay, preservation of a staff receipt and review of changed rows. The receipt entry route remains standard List Edit. Connected Preview and Apply for this edition are open under [T11](#t11) and [T12](#t12). [Selection-sheet setting](../../../.private/conductor/forms_intake_20261126/workforce-edition8-implementation-20261202/resume-20261202-120110/selection-off-update/post-configuration-checks.json) · [Fictional package tests](../../../.private/conductor/forms_intake_20261126/workforce-edition8-implementation-20261202/resume-20261202-120110/selection-off-update/fictional-package-tests.log)

The native managed and unmanaged 0.13.0.2 ZIPs contain the same 15 inactive workflow graphs and both Canvas app payloads. These private developer exports record the installed components. Use a verified test binding for deployment. [Final package comparison](../../../.private/conductor/forms_intake_20261126/workforce-edition8-implementation-20261202/resume-20261202-120110/consolidated-native-release-final/release-readback.json)

The CLI also read the exact managed test environment. It has the earlier Bootstrap solution and 11 inactive flows. The screening connection and its test-specific binding are still required for [T22](#t22). [Managed test preflight](../../../.private/conductor/forms_intake_20261126/workforce-edition8-implementation-20261202/resume-20261202-120110/managed-test-exact-preflight.json)

### Walkthrough versioning and managed test

The walkthrough command reads the four-part version from the Power Platform ZIP. It checks an authenticated installed-version receipt, the selected environment, component fingerprints, flow status and capture evidence. It rejects a version regression and reuses the same draft on an unchanged replay. The walkthrough revision can advance while the solution version stays fixed. Seventeen tests passed. [Version rule tests](../../../.private/conductor/forms_intake_20261126/workforce-deployment-version-20261202/version-rules-tests.log)

The fresh developer export matched the selected unmanaged package for all 15 flow definitions, two Canvas app payloads and their solution settings inventory. The generated Storyline and presentation headings use **Developer 0.13.0.2 · Walkthrough rev 5**. The linked staff queue evidence is from the same published app version. The internal browser helper could not open the editor. The last verified private Sway edition is v004. [Developer verification](../../../.private/conductor/forms_intake_20261126/workforce-deployment-version-20261202/developer-component-parity.json) · [Storyline draft](../../../.private/conductor/forms_intake_20261126/workforce-deployment-version-20261202/drafts/v005/Storyline.md) · [Sway handoff](../../../.private/conductor/forms_intake_20261126/workforce-deployment-version-20261202/sway-native-handoff.json)

The authenticated managed-test readback found Bootstrap 0.5.0.1 with 11 Off flows. The test environment returned zero connected SharePoint instances. The managed 0.13.0.2 candidate needs a test-only SharePoint site and connection and Canvas targets for that site. The blank deployment template contains all 27 environment-variable definitions and five connection references. The archived 0.5.0.1 package matches the installed workflow IDs. Test deployment and recovery qualification are open under [T22](#t22) and [T23](#t23). [Managed-test readiness](../../../.private/conductor/forms_intake_20261126/workforce-deployment-version-20261202/managed-test-readiness.json) · [Test settings template](../../../.private/conductor/forms_intake_20261126/workforce-deployment-version-20261202/managed-test.settings.template.json)

### Mobile case story for the private Sway

Walkthrough rev 6 follows fictional Case 3 through submit, find, resolve and handover in a three-to-five-minute practice path. The opening explains what the custodian verified in the developer app. Submission, resolution and handover are simulated. The comparison shows when to keep an exception open and when to hand it over. Both choices appear in the chapter text. [Guided Storyline draft](../../../.private/conductor/forms_intake_20261126/workforce-deployment-version-20261202/drafts/v006/Storyline.md) · [Mobile storyboard](../../../.private/conductor/forms_intake_20261126/workforce-mobile-story-20261202/mobile-storyboard.html)

Further reading links to the private v004 deck and the supporting instructions, timings, access roles and test evidence. The installed solution version stays 0.13.0.2 and appears with the references. The guided story is a local draft. Native Play, keyboard and Accessibility View checks are pending for this revision. [Private authoring handoff](../../../.private/conductor/forms_intake_20261126/workforce-mobile-story-20261202/mobile-sway-authoring.json) · [Design verification](../../../.private/conductor/forms_intake_20261126/workforce-mobile-story-20261202/design-verification.json)

## Verified baseline

These are prior readbacks and rehearsal results for the named editions. Commit `9b16871` is the source baseline recorded in edition 1.

| Area | Verified result | Remaining work |
| --- | --- | --- |
| Recruitment and casework | Recruitment Bootstrap 0.12.0.4 in developer. The native single-custodian Dataverse pilot preserved one application across replay, confirmed campaign match, correction and withdrawal. Managed test has 0.5.0.1. The same 11 flows read Off in developer and test. [Delivery evidence](dataverse-delivery.md#pac-only-fictional-pilot) | Staff Canvas-to-case route, campaign operating agreement, role-based operation, updated managed release and the separate Dataverse follow-on. |
| Canvas and SharePoint | Two pilot Canvas apps and their data bindings were read back. The site custodian and anonymous controls have receipts. [Canvas pilot](canvas-pilot.md) | Connected app save and reopen, case views, access by ordinary roles and publication for the intended audience. |
| Selection sheets | The fictional create-only pilot created 257 worklist cases. Replay preserved item versions, and a saved receipt survived refresh. A separate fictional source exercised changed, missing and new cases. Developer 1.0.0.15 read Off with fictional Preview settings. The shared-table source and packages have offline checks at `a6b7cc1`. [Selection-sheet evidence](../../../selection_sheet/README.md) | Qualify the current shared-table package and the real source mapping. The optional conditional update requires its own permission and concurrency evidence. |
| Clinician onboarding | Case 3 in developer 1.0.0.4 verified both triggers, one Ahpra and five Google PDFs at version 2.0, one current receipt per check and four exact replays. The stale version, incomplete search and mismatched edition opened exceptions. Both flows read Off. The verified managed export is retained for test. [Case 3 and package receipt](../../../.private/alm/clinician-onboarding-pilot/2026-12-01/single-case/replacement/managed-test-verification.json) | Staff handoff, native replacement and evidence-edition advancement, separate exception closure, managed test import and ordinary-role access. |
| CareOps | PR #241 merged the planning contribution. The source port at `82242d2c` is local. The protected-main privacy job at the recorded checkpoint was queued without a private runner. [Merged plan](https://github.com/edithatogo/careops/pull/241) · [Recruitment scope](https://github.com/edithatogo/careops/issues/372) · [Required check](https://github.com/edithatogo/careops/actions/runs/46598230749) | Reconcile and submit the source through protected checks. Qualify Approve, Process and Workforce BI handoffs at their own scope. |

<a name="local-cli-implementation"></a>

## Earlier local CLI implementation

Source `75a792c` implements the SharePoint-created Canvas intake adapter and the staff app candidate. Source `956ec0f` also builds against the retained Recruitment Bootstrap 0.12.0.4 developer export. The local 0.12.1.0 upgrade retains the 11 earlier flows, the separate intake app and the Dataverse components. The 12 workflow states in the package are Draft. A separate 0.6.1.0 build has a session-only app and a variant with fictional SharePoint bindings. Use those for local review. [Build source](../../../canvas/build.py) · [Package and test evidence](../../../.private/alm/jmo-staff-workforce-local/2026-12-01/verification.json)

| Task | Verified locally | Remaining acceptance |
| --- | --- | --- |
| [T06](#t06), [T09](#t09) | The packaged staging trigger creates one canonical application and verifies its reference before saving a receipt. Ten fixture cases include separate applications, correction against the same case, concurrent replay, changed answers, lost acknowledgement and receipt-write recovery. | Qualify creation and recovery through the connected staff app and the exact approved Lists. |
| [T07](#t07), [T08](#t08) | The app opens an exact case reference, reopens the case from its saved receipt and links to the assigned selection-sheet view. Case details show both current screening outcomes, a matching open review and available request actions. | Add the assigned case queue and complete exception view within Canvas. Check paging, permissions, permitted edits, next owner and evidence links on the saved case. |
| [T14](#t14) | The packaged staff app contains the four screening request actions. It uses the saved case editions for starts and accepts a prepared structured payload for reviews. | Confirm the six screening bindings, grants, saved authors, evidence access and receipt visibility. Qualify the reviewer data-entry path and evidence-edition changes. |
| [T23](#t23) | PAC packed the three local variants. The developer upgrade preserves 53 saved members byte for byte, plus the original workflow metadata and existing solution roots. Power Fx parsed the saved formulas. | Verify the exact connected bindings, save and runtime. Export the qualified edition as managed, then qualify its separate test settings, installation and recovery. |
| [T29](#t29) | A CLI sample projects three fictional decision events to the saved CareOps OCEL schema. Duplicate and reordered rows produce identical output. The same code handles selected capacity events. | Agree the field allowlist, reconcile full stage coverage and measures to the accepted case source, then qualify the consumer. |

To reproduce this earlier edition, run the session-only build from the repository root with the repository-local Python 3.15.1 and PAC 2.14.1. Use a new output directory. The fixture and developer build input fingerprints are in the private receipt.

```sh
.local/venv/bin/python -m canvas.build .local/workforce-review --workforce --pac .local/dataverse-tools/bin/pac
JMO_STAFF_ZIP=.local/workforce-review/JMORecruitmentBootstrap_0_6_1_0.zip \
  .local/venv/bin/python -m unittest tests.test_canvas_staff_intake
```

## Execution order

Start the source and policy work alongside the offline Canvas build. Confirm the workbook mapping before Apply. Verify screening and decision prerequisites before confirming readiness to start. Qualify developer behaviour before the corresponding managed test promotion. The current fictional exercise uses the user’s custodian account alone. Wider role testing and real-data cutover have separate tasks and existing authority requirements.

Use the [project workflow](../../workflow.md) for focused local checks and exact-target native evidence. Reference packages and receipts by edition and reuse unchanged proof. Track optional workbook updates, the separately bound closure write, and CareOps runner availability as independent dependencies. Keep workbooks, applicant evidence and deployment settings in their authorised private locations.

## Source and authority

<a name="t01"></a>

- [ ] **T01 Reconcile the documented workforce concerns**
  - **Owner** Workforce lead. **Prerequisites** The [concern map](requirements.md#concern-and-source-coverage) and available authorised source records. **Contracts** [JMO-C01](contracts.md#jmo-c01), [JMO-C03](contracts.md#jmo-c03), [JMO-C06](contracts.md#jmo-c06).
  - **Execute** Compare the indexed workbook, process, request patterns and operating concerns with the authorised team record. Map each concern to a requirement and evidence, an open ID, or an explicit scope decision. Keep the fictional personas identified as simulated.
  - **Pass** The source inventory and crosswalk account for every concern in the agreed source set. **Hold** Record an unavailable source or unconfirmed concern with its owner. Team acceptance is recorded in T26.

<a name="t02"></a>

- [~] **T02 Confirm role-specific checks and stage gates**
  - **Owner** Medical workforce policy owner. **Prerequisites** The approved screening procedure and current role and appointment instruments. **Contracts** [JMO-C05](contracts.md#jmo-c05), [JMO-C06](contracts.md#jmo-c06).
  - **Execute** Record the rule edition and applicability for selection, conditional or unconditional offer and commencement. Reconcile the workbook's IMG-only Google marker against the approved screening scope, and record the short or blocked capture outcome. Identify the owning source for each other applicable check.
  - **Policy register delivery** The PPG custodian can replay the 25 validated publication and edition proposals after the maintained native writer permits persistence. Recheck live keys, preserve the seven collection observations and existing human decisions, and read back each created row. The two QIRC instruments and ForGov summary account for six more proposals requiring publisher-domain qualification. The retained local records include ten hash-verified texts and eight related records. Obtain the current signing schedule and HR B40 text, resolve the local source-edition mismatches and confirm the screening applicability on the agreed pathways. [PPG registration packet](../../../../work/jmo-ppg-walkthrough-20261201/bundle/README.md)
  - **Pass** A versioned rule matrix resolves applicability and the evidence needed to advance each stage. **Hold** Refer ambiguities to the policy owner and keep the affected stage unresolved.

<a name="t03"></a>

- [ ] **T03 Confirm the campaign operating agreement**
  - **Owner** Campaign custodian and workforce lead. **Prerequisites** Draft 0.2 and the existing fictional batch fixtures. **Contract** [JMO-C03](contracts.md#jmo-c03).
  - **Execute** Confirm publisher, permitted facility and round, required fields, key and revision rules, missing-row meaning, acknowledgment, late matching, withdrawal, reopening and authorised return route. Reconcile the A08–A11 receipts and rehearse any gaps using the same scoped fixture.
  - **Pass** The agreed edition and recorded responsibilities support a replay-safe handoff and per-row reconciliation. **Hold** Keep admissions or returns that depend on unconfirmed authority in the review queue.

<a name="t04"></a>

- [~] **T04 Record delegation, substitution and signing rules** *(Offline delegation engine, substitution, limit checks, and template register implemented in `intake/delegations.py`, `intake/delegation_rules.template.json`, and `tests/test_delegations.py`; HR instrument and people configuration remain open.)*
  - **Owner** HR delegation owner and workforce lead. **Prerequisites** The current applicable instrument and the release stage matrix from [T02](#t02). **Contracts** [JMO-C06](contracts.md#jmo-c06), [JMO-C07](contracts.md#jmo-c07), [JMO-C10](contracts.md#jmo-c10).
  - **Execute** Record role, service or appointment scope, effective dates, limits, permitted substitute and which actions require the manager, delegate, director or issuer. Reference the exact instrument and retain only the permitted packet.
  - **Pass** A fictional case resolves to a recorded, current decision route, including a return when the route is missing, expired or conflicting. **Hold** Leave decisions and issue pending when the applicable authority cannot be verified.

## Staff Canvas

<a name="t05"></a>

- [~] **T05 Qualify Canvas and its SharePoint bindings**
  - **Owner** App owner and site custodian. **Prerequisites** The existing two pilot apps, the exact developer resources and an authorised custodian exercise. **Contracts** [JMO-C01](contracts.md#jmo-c01), [JMO-C04](contracts.md#jmo-c04), [JMO-C09](contracts.md#jmo-c09).
  - **Execute** Read back app and list bindings, permitted fields and the unique key. Use the qualified route for app-specific consent and a fictional save and reopen. Read the saved author and exact item. Check the recorded custodian and anonymous controls as applicable.
  - **Pass** Record the actual binding, saved item and author. **Hold** Record the exact missing consent, permission or connector capability. Use the approved Lists route for supported staff actions during the hold.
  - **Developer evidence** The fresh staff app download matched the published bytes. The separate intake app retained its original bytes. The custodian granted SharePoint consent and opened all 16 published screens. Save and reopen the fictional item by its exact key to check the recorded author and receipt. [Published app readback](../../../.private/conductor/forms_intake_20261126/workforce-walkthrough-20261201/developer-app-publication.json)

<a name="t06"></a>

- [x] **T06 Connect Canvas intake to the canonical application**
  - **Owner** Canvas and intake flow maintainer. **Prerequisites** Existing intake and historical source fixtures. Connected qualification uses [T05](#t05). **Contracts** [JMO-C01](contracts.md#jmo-c01), [JMO-C12](contracts.md#jmo-c12).
  - **Execute** Reuse the stable Canvas draft key. Add the SharePoint-created intake adapter, verify the stored author and source binding, and reuse the unique canonical create and exact readback pattern. Expose the staging receipt and the verified application reference at their respective points. Keep the Forms trigger Off.
  - **Pass** A packaged fictional submission reaches one application and returns the correct reference on replay. Changed answers retain the original and open one owned review. **Hold** Return a specific result for invalid identity or missing readback and preserve the key for recovery.
  - **Verified** The packaged local tests passed against both 0.6.1.0 and 0.12.1.0. [Local implementation](#local-cli-implementation)

<a name="t07"></a>

- [~] **T07 Add My work**
  - **Owner** Canvas maintainer and workforce lead. **Prerequisites** The scoped SharePoint records and indexes. Use [T05](#t05) for connected verification. **Contract** [JMO-C04](contracts.md#jmo-c04).
  - **Execute** Add the assigned work queue and delegable case search. Show next action, owner, due or held state and case reference. Verify assignment and service filters across multiple result pages and beyond the configured non-delegable limit.
  - **Pass** The entire authorised fixture appears in the expected filters and opens the right case. **Hold** Treat an incomplete query, missing assignment or overexposed item as an acceptance failure.

<a name="t08"></a>

- [~] **T08 Add Case details and actionable receipts**
  - **Owner** Canvas maintainer and workforce case owner. **Prerequisites** The confirmed case and worklist identifiers and the scoped data sources. **Contracts** [JMO-C01](contracts.md#jmo-c01), [JMO-C02](contracts.md#jmo-c02), [JMO-C04](contracts.md#jmo-c04), [JMO-C05](contracts.md#jmo-c05).
  - **Execute** Link the current case and authorised edits, assigned task, current receipt versions, evidence, exceptions and next owner. Use the existing request contracts for actions and show the saved outcome. Verify visibility using the actual data-source permissions.
  - **Pass** Reopen an existing case and confirm the exact saved result, preserved first values and current evidence links. **Hold** Display a failed or stale action explicitly and keep it with the authorised exception owner.

<a name="t09"></a>

- [~] **T09 Verify staff intake, edit and recovery at the entry point**
  - **Owner** Workforce custodian and flow maintainer. **Prerequisites** [T05](#t05)–[T08](#t08) and an authorised fictional runtime window for the connected checks. **Contracts** [JMO-C01](contracts.md#jmo-c01), [JMO-C04](contracts.md#jmo-c04), [JMO-C09](contracts.md#jmo-c09).
  - **Execute** Run create, reopen, correction, separate genuine applications, simultaneous submits and lost acknowledgement using the packaged definition and exact app route. Test one failed receipt or exception write and read back the committed case and recovery queue.
  - **Pass** Exact request and case IDs, values and versions explain every outcome, including preserved human edits and no duplicate work. **Hold** Retain uncertain outcomes with the same key and recover by exact readback before retrying.

## Workbook and selection sheets

<a name="t10"></a>

- [~] **T10 Verify the workbook and application-reference mapping**
  - **Owner** Workbook owner and workforce lead. **Prerequisites** The approved source and its frozen edition. **Contract** [JMO-C02](contracts.md#jmo-c02).
  - **Execute** Identify the exact named table, terms, scope and marker meanings. Confirm reviewed stable keys and the target List's required indexed uniqueness. Retain Unit as source data and use only the agreed pilot scope. Verify any backfill on a private copy and compare the saved table and source fingerprint.
  - **Pass** A signed-off source mapping and exact file/table receipt account for blanks, unused rows, ambiguity and distinct applications. **Hold** Keep unverified mappings and marker meanings out of Apply.

<a name="t11"></a>

- [ ] **T11 Preview a bounded batch and reconcile its exceptions**
  - **Owner** Workforce reviewer. **Prerequisites** [T10](#t10) and verified Preview bindings or an equivalent fictional setup. **Contracts** [JMO-C02](contracts.md#jmo-c02), [JMO-C09](contracts.md#jmo-c09).
  - **Execute** Capture the source edition and run Preview. Reconcile unique, missing, ambiguous, duplicate, changed and newly eligible rows against the private receipt. Verify the expected paging and zero List changes.
  - **Pass** Counts and dispositions match the complete reviewed scope and every hold has an owner. **Hold** Resolve an incomplete or unstable read before any Apply. Record a new receipt for a changed source.

<a name="t12"></a>

- [ ] **T12 Qualify the shared-table create-only package**
  - **Owner** Selection-sheet flow maintainer and site custodian. **Prerequisites** [T11](#t11), verified unique keys in the exact fictional target and an authorised run window. **Contracts** [JMO-C02](contracts.md#jmo-c02), [JMO-C09](contracts.md#jmo-c09).
  - **Execute** Compare the current shared-table package with retained create-only acceptance. Run approved Preview, Apply and unchanged replay. Save or reuse one fictional staff receipt and read its item version and date before and after refresh.
  - **Pass** Eligible creates appear once, changed or missing source cases are held, and the staff receipt and date survive. **Hold** Reconcile the exact run and item state if Apply is partial. Use the same reference on replay.

<a name="t13"></a>

- [ ] **T13 Qualify optional version-checked workbook refresh**
  - **Owner** Site custodian and selection-sheet flow maintainer. **Prerequisites** [T12](#t12) and effective permission for the exact SharePoint HTTP action in the target. **Contract** [JMO-C02](contracts.md#jmo-c02).
  - **Execute** Apply a source-only change to a current fictional item. Then create a staff edit between the version read and the update. Verify the saved item and the conflict receipt, and verify the available create-only recovery edition.
  - **Pass** A current update touches only permitted source fields. The racing staff edit survives and the update is held. **Hold** Record any connector-policy denial on this target and continue with create-only refresh and manual review.

## Screening and casework

<a name="t14"></a>

- [~] **T14 Connect the staff screening actions and evidence views**
  - **Owner** Screening flow maintainer and evidence custodian. **Prerequisites** [T05](#t05), [T08](#t08), case 3 proof and the six mapped resources. **Contracts** [JMO-C04](contracts.md#jmo-c04), [JMO-C05](contracts.md#jmo-c05).
  - **Execute** Wire all four staff start and review actions. In the authorised fictional scope, read back saved request authors, exact grants, the permitted file links and current receipt visibility. Reuse case 3 trigger and replay evidence where the exact definitions are unchanged.
  - **Pass** The app shows the verified task, current receipt and next action for each check. **Hold** Retain the missing binding, permission or version with the exact resource and case reference.

<a name="t15"></a>

- [~] **T15 Verify native evidence replacement and edition advancement**
  - **Owner** Screening evidence custodian. **Prerequisites** The case 3 readback, edition owner and exact authorised test bindings. **Contract** [JMO-C05](contracts.md#jmo-c05).
  - **Execute** Reuse the saved replacement at version 4.0 and the case’s Ahpra edition 2. Reconcile the two saved starts, verify the resulting task and then submit its review. Verify stale-review refusal, both current receipts and their history. [Case 3 recovery](#case-3-screening-and-exception-closure)
  - **Pass** The changed check requires a new current receipt, and the other receipt stays at its original version. **Hold** Preserve the earlier evidence and leave the affected check unresolved if the saved version or edition is uncertain.

<a name="t16"></a>

- [~] **T16 Qualify the separate Workforce close write**
  - **2 December 2026.** Version 0.13.0.1 preserved the open fictional exception for a stale submission, a missing version and an edit before the write. A fresh version closed successfully. The installed app, connector policy and direct role access still require qualification. [Package results](../../../.private/conductor/forms_intake_20261126/careops-workforce-20261202/release-03-final-tests.log)
  - **Owner** Casework flow owner and site custodian. **Prerequisites** Exact authorised legacy casework bindings and operation-specific permission. **Contract** [JMO-C04](contracts.md#jmo-c04).
  - **Execute** Qualify the version-checked SharePoint write for this flow. Rehearse a current fictional exception and a stale version or policy refusal. Compare the saved state, actor, reason and unchanged evidence on failure.
  - **Pass** A permitted current close is read back, and an unsuccessful write leaves the exception open with the failure recorded. **Hold** Record the actual denial if the connector cannot perform the exact write. The screening flows qualify independently.

<a name="t17"></a>

- [~] **T17 Close historical intake archive, restore and target-switch checks** *(Offline archive/restore, protected-key guard, and target-switch reconciliation verified in `intake/archive_recovery.py` and `tests/test_archive_recovery.py`; live tenant records-route migration remains open.)*
  - **Owner** Workforce records owner and release custodian. **Prerequisites** A01–A07, retained source keys and a supported fictional recovery or migration fixture. **Contracts** [JMO-C01](contracts.md#jmo-c01), [JMO-C09](contracts.md#jmo-c09), [JMO-C12](contracts.md#jmo-c12).
  - **Execute** Verify that protected keys survive withdrawal, archive and restore. Exercise a denied protected-key change or hard delete and reconcile both inventories during a fictional destination switch. Confirm the earlier writer is closed before accepting the replacement.
  - **Pass** Historical provenance, one application and its valid tasks survive restore and replay. **Hold** Quarantine unverifiable origins and keep the prior authorised restore route if a switch cannot be reconciled.

## Decisions and commencement

<a name="t18"></a>

- [~] **T18 Verify the selection and capacity packet** *(Offline packet validation for position, capacity, Brisbane interview, panel conflicts, referees, and evidence verified in `intake/selection_packet.py` and `tests/test_selection_packet.py`; live service-manager walkthrough remains open.)*
  - **Owner** Service manager and panel chair. **Prerequisites** [T02](#t02), a fictional position and term, and the existing selection and reference fixtures. **Contracts** [JMO-C04](contracts.md#jmo-c04), [JMO-C06](contracts.md#jmo-c06).
  - **Execute** Reconcile the approved position, service, term, available capacity and supervision. Check the applicable interview occurrence and Brisbane time, panel conflict or recusal, both referee routes where required, and the current evidence. Exercise a superseded capacity confirmation and an incomplete panel packet.
  - **Pass** A complete packet advances to recommendation and each incomplete or superseded one returns with its reason and owner. **Hold** Keep the decision pending if position, capacity, conflicts or evidence are unresolved.

<a name="t19"></a>

- [~] **T19 Rehearse recommendation, decision and revised resubmission** *(Offline manager recommendation, delegate return, revision, replay, and stale-response checks verified in `intake/casework.py` and `tests/test_casework.py`; live tenant role qualification remains open.)*
  - **Owner** Workforce lead and applicable delegate for the operating rules. **Prerequisites** [T04](#t04), [T18](#t18) and the joined fictional casework fixture. **Contracts** [JMO-C04](contracts.md#jmo-c04), [JMO-C06](contracts.md#jmo-c06).
  - **Execute** Record a manager recommendation, a delegate return and approval or decline under the correct new sequence and evidence edition. Exercise replay, unauthorised actor and a stale response. Use fictional role assignments with the sole custodian during the approved pilot.
  - **Pass** The saved trail identifies the actor, authority, reason and exact edition on every outcome, and the stale response leaves the active decision unchanged. **Hold** Return an unverified route or missing evidence to workforce. Ordinary-role evidence is tracked in [T25](#t25).

<a name="t20"></a>

- [~] **T20 Verify readiness and receiving-team handoffs**
  - **Owner** Workforce case owner with HR, medical administration, medical education, access owners and receiving manager. **Prerequisites** [T02](#t02), [T18](#t18), [T19](#t19) and the applicable verified screening and source outcomes. **Contracts** [JMO-C05](contracts.md#jmo-c05), [JMO-C06](contracts.md#jmo-c06), [JMO-C10](contracts.md#jmo-c10), [JMO-C11](contracts.md#jmo-c11).
  - **Execute** Rehearse a supported offer, acceptance, contract and payroll, orientation, system access and actual start. Read back each owning team's receipt using the case and dated assignment. Exercise a mandatory check that is still held, a withdrawal and a deferred start.
  - **Pass** The applicable rule edition predicts the correct readiness state. Each completed handoff carries the correct evidence and date. Deferral or withdrawal revises the affected work with history. **Hold** Keep incomplete or conflicting outcomes visible with their owner.

<a name="t21"></a>

- [~] **T21 Qualify offer clauses, templates and controlled issue** *(Offline draft binding, manual Word fallback, controlled issue, and reply reconciliation verified in `intake/offer_issue.py` and `tests/test_offer_issue.py`; HR template sign-off and live SharePoint/DocuSign provider qualification remain open.)*
  - **Owner** HR document owner and authorised issuer. **Prerequisites** [T04](#t04), approved clause and template editions, and an eligible private output location. **Contract** [JMO-C10](contracts.md#jmo-c10).
  - **Execute** Try the preferred SharePoint structured-document route with an approved maintained Word template and fictional case. Check required and optional content, rendered output, edits, access and recovery. Verify the approved manual Word fallback and reconcile a fictional signed return or delivery receipt. Keep issue separate from the decision and from draft generation.
  - **Pass** The saved draft and its issue proof trace to the correct case and template editions. A duplicate or lost reply reconciles with the issuing system. **Hold** Use the approved manual route if entitlement, signature provider or template behaviour is unsuitable. Any Queensland Health email requires express user approval of the specific message and all recipients.

## Release and adoption

<a name="t22"></a>

- [ ] **T22 Qualify and import the existing onboarding managed export**
  - **Owner** Release custodian. **Prerequisites** The fingerprinted 1.0.0.4 managed export, case 3 evidence and exact approved test bindings and import scope. **Contracts** [JMO-C05](contracts.md#jmo-c05), [JMO-C09](contracts.md#jmo-c09).
  - **Execute** Verify package identity and both flow definitions, resolve the approved test resources and permissions, then import Off. Read back the installed solution, bindings and both flow states. Retain the managed recovery baseline and record any separately authorised runtime check.
  - **Pass** The exact managed installation and final Off states match the verified package and test settings. **Hold** Inspect the exact job and saved state if any action is uncertain. T16's legacy connector disposition is independent of this release.

<a name="t23"></a>

- [~] **T23 Qualify the staff Canvas and selection-sheet managed releases**
  - **Owner** Release custodian with both maintainers. **Prerequisites** Developer acceptance in [T09](#t09) and [T12](#t12), and the approved managed test scope for each release. **Contracts** [JMO-C01](contracts.md#jmo-c01), [JMO-C02](contracts.md#jmo-c02), [JMO-C09](contracts.md#jmo-c09).
  - **Execute** Pack, unpack and compare the candidate components and their blank settings with PAC. Verify two scoped binding profiles and their exact list and connection references. Import the approved managed versions. Publish the Canvas app to the authorised pilot audience when approved and read back the app and flows. Retain the recovery packages.
  - **Pass** Source, package and installed definitions match. Test settings resolve the right resources and flows read Off outside any approved run. **Hold** Record licensing, picker, resource or connection mismatches before a run and keep the last qualified recovery route.

<a name="t24"></a>

- [ ] **T24 Record release evidence and final Off readbacks**
  - **Owner** Release custodian. **Prerequisites** The exact before and after state and scope for each rehearsal or import, including [T22](#t22) and [T23](#t23). **Contract** [JMO-C09](contracts.md#jmo-c09).
  - **Execute** Record source and package fingerprints, component versions, permission scope, bindings, job and run references, changes, recovery evidence and final state. Use the retained exact receipts when package and target evidence is unchanged.
  - **Pass** Independent saved-state reads confirm each affected flow is Off and any in-flight work is reconciled. Deployment, runtime and role observations are attributable. **Hold** Reconcile uncertain reads or states before declaring an exact release qualified.

<a name="t25"></a>

- [ ] **T25 Verify ordinary-role access after authorised expansion**
  - **Owner** Site custodian, app owner and workforce lead. **Prerequisites** Separately authorised ordinary actors and the exact published pilot targets. The current rehearsal remains custodian-only. **Contracts** [JMO-C03](contracts.md#jmo-c03), [JMO-C04](contracts.md#jmo-c04), [JMO-C05](contracts.md#jmo-c05), [JMO-C09](contracts.md#jmo-c09).
  - **Execute** Use the direct access matrix to test the app, assigned queues and direct list, item, file and run links with the approved actors. Include their allowed work, another case or service, a reduced packet, the restricted evidence and the applicable connection control. Reuse the recorded custodian and anonymous observations at their exact scope.
  - **Pass** Effective access matches the approved role matrix, including the outstanding direct role cases and the selection-sheet officer view. **Hold** Record the missing actor, licence, denied permission or unintended exposure with a corrective owner.

<a name="t26"></a>

- [ ] **T26 Confirm team acceptance and the first operational cohort**
  - **Owner** Workforce lead. **Prerequisites** The concern disposition in [T01](#t01), operating rules in [T02](#t02)–[T04](#t04), verified readiness from [T20](#t20) and the applicable managed and role evidence from [T22](#t22)–[T25](#t25). **Contracts** [JMO-C02](contracts.md#jmo-c02), [JMO-C03](contracts.md#jmo-c03), [JMO-C06](contracts.md#jmo-c06), [JMO-C09](contracts.md#jmo-c09).
  - **Execute** Reconcile each concern with the owner's acceptance, hold or follow-on. Walk the same case mix and record staff touches, handoff time, returns and exceptions. Agree the support owner, recovery and first reviewed source scope. Confirm the exact case and row dispositions before any approved real Apply or cutover.
  - **Pass** The agreed cohort, applicable Must evidence, workflow ownership and readiness and recovery receipts support the scoped cutover. **Hold** Keep real cases on the existing authorised route while a required decision, permission or evidence check is unresolved.

## CareOps

<a name="t27"></a>

- [x] **T27 Reconcile and submit the CareOps source port** *(Completed via PR #437 and PR #439; `careops-deployments` pinned at `66b8c78`.)*
  - **2 December 2026.** PAC verified one Workforce 0.13.0.1 package, two Canvas apps and 15 inactive flows. All 59 JMO checks passed. The frozen receipt field is missing in developer. The migration patch matched its registered hash. The CareOps candidate `8e804e81` passed 98 Python and seven List tests. Transfer awaits exact-source privacy review, protected checks and the suite integrator. Managed upgrade verification remains open. [Release and receiving scope](careops-integration.md#workforce-application-release-2-december-2026)
  - **Owner** CareOps integrator. **Prerequisites** The frozen source port, current protected base and required private-runner checks. **Contracts** [JMO-C02](contracts.md#jmo-c02), [JMO-C09](contracts.md#jmo-c09).
  - **Execute** Compare the owned source with the latest base using the existing guarded integration and privacy checks. Confirm no workbooks, tenant settings, private run evidence or operational data enter the packet. Submit the exact candidate through protected checks when available. Reference the authoritative JMO task IDs from the existing CareOps track and issue.
  - **Pass** A protected merge receipt and receiving source inventory identify the exact revision and link to the verified JMO evidence. **Hold** Record the exact pending runner, check or ownership issue. Keep the local documentation and staff build moving.

<a name="t28"></a>

- [~] **T28 Qualify the CareOps Approve handoff**
  - **2 December 2026.** The fictional manager and delegate case now exercises the provider adapter against the packaged case writer. A return, revised recommendation and replays left exactly one approved event on the current edition. The provider and the receiving service still require connected qualification. [Results](../../../.private/conductor/forms_intake_20261126/careops-workforce-20261202/fictional-tests.log)
  - **Owner** CareOps Approve owner and workforce lead. **Prerequisites** [T04](#t04), [T19](#t19) and the accepted provider mapping. **Contracts** [JMO-C06](contracts.md#jmo-c06), [JMO-C07](contracts.md#jmo-c07).
  - **Execute** Map one authorised request and its provider response to the exact case revision and stage. Exercise routing, required delegate, return and revision, repeat response and late response in a fictional adapter. Confirm the permissioned packet and single current decision writer before native adoption.
  - **Pass** The provider receipt reconciles to one authorised current decision, with duplicate and stale results visible in history. **Hold** Keep the established decision route until authority, provider or writeback is qualified.

<a name="t29"></a>

- [~] **T29 Verify the CareOps Process event projection**
  - **Owner** CareOps Process owner and workforce planning lead. **Prerequisites** Stable case and stage records from [T09](#t09), [T19](#t19) and [T20](#t20), plus an approved field allowlist. **Contract** [JMO-C08](contracts.md#jmo-c08).
  - **Execute** Map fictional receipts to the existing stage event contract. Verify event keys, times, outcomes and revisions. Replay the same events and test a corrected or late event. Compare wait, return and rework observations with the source.
  - **Pass** The event set and measures reconcile without exposing raw case evidence. **Hold** Keep an unapproved, conflicting or unidentified event out of the consumer.

<a name="t30"></a>

- [~] **T30 Qualify the Workforce BI aggregate feed** *(Offline `dataverse_bridge.py` -> `recruitment-metrics.pq` CSV + `MANIFEST.json` bridge tested; live Power BI feed wiring remains open.)*
  - **Owner** Workforce BI owner and workforce planning lead. **Prerequisites** The approved observation and aggregation scope, source reconciliation from [T29](#t29) and the qualified workspace route. **Contract** [JMO-C08](contracts.md#jmo-c08).
  - **Execute** Define time basis, denominator, cancelled or split assignments, missing values and applicable small-cohort rules. Produce a fictional aggregate feed and read the refreshed measures and audience settings from the intended workspace. Reconcile with the operational worklist.
  - **Pass** Approved viewers can see the intended aggregates and the measures match the agreed source and denominators. **Hold** Keep the feed in its private test scope if access, refresh or source identity is unresolved.

## Later lifecycle

<a name="t31"></a>

- [~] **T31 Qualify term changes, split FTE and roster reconciliation** *(Offline dated term change, split FTE, competing capacity, cancellation, and roster reconciliation verified in `intake/lifecycle.py` and `tests/test_lifecycle.py`; live roster-owner walkthrough remains open.)*
  - **Owner** Medical workforce and roster owner. **Prerequisites** Accepted case and assignment keys from [T20](#t20) and confirmed term and capacity rules. **Contract** [JMO-C11](contracts.md#jmo-c11).
  - **Execute** Rehearse a dated term change, split FTE, competing capacity and cancellation. Compare the resulting assignments and effective dates with the owning roster.
  - **Pass** The current assignment and retained revisions reconcile to approved capacity and actual roster status. **Hold** Route overlaps, funding or effective-date disagreements to their owner.

<a name="t32"></a>

- [~] **T32 Qualify assessment and registration handoffs** *(Offline assessment/supervisor revision, overdue tracking, and registration outcome reconciliation verified in `intake/lifecycle.py` and `tests/test_lifecycle.py`; live medical-admin/education qualification remains open.)*
  - **Owner** Medical education and medical administration. **Prerequisites** [T31](#t31), current program rules, applicable registration pathway and approved assessment or form editions. **Contract** [JMO-C11](contracts.md#jmo-c11).
  - **Execute** Route a fictional assessment or supervisor change and the applicable registration preparation or renewal. Carry the source edition, due date, revised assignment and acknowledgement. Verify signed history and the responsible system's outcome.
  - **Pass** Each task is linked to the applicable worker, assignment, authority and edition, with overdue and superseded work distinguishable. **Hold** Keep an uncertain pathway or official outcome with medical administration.

<a name="t33"></a>

- [ ] **T33 Assess authoritative planning and registration references**
  - **Owner** Workforce lead and the relevant CareOps owners. **Prerequisites** The current candidate source inventory and its owners. **Contracts** [JMO-C08](contracts.md#jmo-c08), [JMO-C11](contracts.md#jmo-c11).
  - **Execute** Assess Medical Job Planning for approved establishment or FTE and registration assurance for permitted outcome references. Verify provenance, permissions, exact provider capability and expected refresh. Produce an adopt, defer or decline record.
  - **Pass** An evidence-backed decision specifies each approved source and its limits, or the exact gap preventing adoption. **Hold** Keep the existing authoritative owning systems when the interface or authority remains unqualified.

<a name="t34"></a>

- [ ] **T34 Retain the separate Dataverse team and managed-update follow-on**
  - **Owner** Dataverse solution owner and release custodian. **Prerequisites** A selected and authorised Dataverse rollout scope, intended roles and entitlements, and the retained 0.12.0.4 custodian evidence. **Contracts** [JMO-C04](contracts.md#jmo-c04), [JMO-C09](contracts.md#jmo-c09), [JMO-C11](contracts.md#jmo-c11), [JMO-C12](contracts.md#jmo-c12).
  - **Execute** Track four acceptance steps in the Dataverse delivery record. Qualify team ownership and its joined case. Read back direct rows, receipts and secured columns under approved actors. Publish the exact app through the qualified route and walk the staff experience. Apply the approved managed update to test and verify versions and retained legacy states.
  - **Pass** Each Dataverse step has independent saved-state and applicable runtime or role evidence. **Hold** Retain the custodian pilot at its verified level and record the specific missing role, privilege, app route or test approval. This follow-on has its own release decision.

## Prior pilot checkpoints

Preserve the pilot checklist as historical evidence. The dispositions below map its unfinished entries to current IDs. The original statuses and evidence scope are available in the Git baseline.

### Baseline track status

Track in progress. Developer has the cumulative Dataverse components and a qualified route for the CLI to issue an explicit command on a saved draft. The model-driven app awaits publication, and native transaction and role qualification precede the managed test Update. [Dataverse solution and contract assessment](dataverse-delivery.md) · [Staff handoffs and qualification](case-handoffs.md) · [Intake cases](spec.md) · [MVP review](mvp-review.md) · [Project workflow](../../workflow.md)

### First implementation and Ponytail review

The Ponytail review kept both intake paths in the existing solution. They reuse the same SharePoint write-and-readback sequence and two existing connection references. PAC builds and unpacks once per rehearsal. The tests read the packaged definitions and save the rows they assert for independent inspection. Earlier test failures caught an unprotected source binding, delayed visibility, excessive action nesting and a new task on an archived case. The final fixture also checks the five-second delay for lower performance profiles. [Fictional readback](../../../.private/alm/v0.2.0.0/fictional/readback.json) · [Power Automate limits](https://learn.microsoft.com/en-us/power-automate/limits-and-config)

The initial intake implementation is commit `3a74db8`. The campaign revision and matching implementation is `f5e716f`. The initial failing tests are at `4f5f10e`. Worker and supervisor results are available in the rehearsal. Human effort and service experience still need a walkthrough.

### Phase 1. Establish the source, target and campaign contract

- **L01 (in progress).** Continues in [T05](#t05), [T06](#t06), [T09](#t09), [T23](#t23). Task: Write failing contract checks for two fictional target profiles.
  - **L02 (in progress).** Continues in [T06](#t06), [T09](#t09), [T17](#t17), [T23](#t23). Cover missing or reused source identities, mismatched form IDs, wrong internal field types, absent uniqueness, inaccessible list, unrecognised question and unexpected source selectors (A06, A12). List identity, field types, registration, uniqueness, permissions failure and missing mapped answer have fictional coverage. Target selector qualification remains open.
  - **L03 (in progress).** Continues in [T03](#t03), [T09](#t09). Freeze synthetic examples of a multi-preference campaign application, a revised or withdrawn preference, a second application and a cross-channel match (A08–A10). The fixtures cover multiple applications and preferences, authorised corrections, explicit withdrawal and a steward-confirmed link.
- **L04 (in progress).** Continues in [T05](#t05), [T06](#t06), [T23](#t23). Task: Define bindings and the smallest permitted intake fields.
  - **Recorded complete in the pilot.** Identify the Forms and SharePoint connection references from Flow 08. Define target-specific solution variables, the form-question map, indexed unique column, versioning, permissions and schema preflight. Implemented and tested locally at `3a74db8`. The provisioning contract records permissions.
  - **L05 (in progress).** Continues in [T05](#t05), [T23](#t23), [T25](#t25). Record how target A and B acquire their form, list, groups and source identities. Prove the package can carry definitions without a private current value or a captured recipient. Two local profiles consumed PAC settings. Actual groups and connection owners still need verification.
  - **L06 (pending).** Continues in [T03](#t03). With the campaign custodian and JMO workforce lead, specify the authorised issuer, facility, round, granularity of application and preference IDs, delivery format, date basis, revision ordering, missing-record meaning and acknowledgement. Keep unagreed fields marked open.
  - **L07 (pending).** Continues in [T26](#t26), [T29](#t29), [T30](#t30). Establish the first baseline with a workforce coordinator, a manager and a delegate using the same fictional cases. Count entries, handoffs, missing-evidence returns and elapsed time at each stage. Include a worker and a clinical supervisor in the walkthrough.
- **L08 (pending).** Continues in [T03](#t03), [T23](#t23), [T24](#t24). Task: Phase verification and checkpoint under the project workflow. Review the two fixture profiles, source contract and agreed data boundary.

### Phase 2. Make the Forms create and recovery repeat-safe

- **Recorded complete in the pilot.** Task: Write failing tests for replay, simultaneous creates, changed answers, lost acknowledgement and independent submissions.
  - **L09 (in progress).** Continues in [T09](#t09), [T17](#t17), [T25](#t25). Cover A01–A07 with count and item-ID assertions. Include changed human-edited fields and a failed exception write. Test at the persistent-store boundary with competing writes. A01–A05 local intake and changed answers passed. Recovery and logical archive passed. Role access, restoration and cutover remain open.
- **L10 (in progress).** Continues in [T06](#t06), [T09](#t09), [T23](#t23). Task: Adapt the intake component in a new edition of the existing solution.
  - **Recorded complete in the pilot.** Bind the event and response lookup to the same form. Persist the canonical key, original allowlisted values, map edition and application state together. Verified in the saved definition and two profiles at `3a74db8`.
  - **L11 (in progress).** Continues in [T06](#t06), [T09](#t09). Use SharePoint's unique column in the actual create path. Add failure and timeout branches, bounded exact-key readback, change detection and an operator recovery queue. Unique create, bounded exact read, changed-answer queue and uncertain-run recovery passed at `3a74db8`. A durable operations queue for other failed runs remains open.
  - **L12 (in progress).** Continues in [T06](#t06), [T08](#t08), [T09](#t09). Preserve the original comparison values and staff edits. Give a reviewer a single discrepancy to resolve and retain the resolution on the case. Original answers, staff edits and a single repeated discrepancy passed. Human disposition and subsequent authorised revisions remain open.
  - **L13 (in progress).** Continues in [T17](#t17). Exercise archive, protected key changes, restoration and safe target switch before declaring the replay period covered. Archived cases suppressed new supervision tasks and preferences. Protected deletion, restore and migration remain open.
- **L14 (pending).** Continues in [T09](#t09). Task: Phase verification and checkpoint under the project workflow. Trace one item ID through both attempts and inspect a changed-answer case.

### Phase 3. Rehearse the authorised campaign handoff

- **L15 (in progress).** Continues in [T03](#t03), [T09](#t09), [T25](#t25). Task: Write failing receipt, provenance, access and reconciliation tests using fictional batches.
  - **L16 (in progress).** Continues in [T03](#t03), [T25](#t25). Cover A08–A11, including repeated files, identical IDs with different bytes, out-of-order revisions, lost facility eligibility, multi-preference applications, incomplete exports and ambiguous links. Initial replay, wrong publisher and facility, conflicting bytes, incomplete manifest, duplicate keys, partial failure and rejected revisions passed. The 0.3.0.0 rehearsal also verified correction, withdrawal, conflicting revisions and confirmed links. Connected custodian acknowledgement and ordinary-role direct access remain open.
- **L17 (in progress).** Continues in [T03](#t03), [T23](#t23), [T25](#t25). Task: Build the handoff against the agreed contract.
  - **L18 (in progress).** Continues in [T03](#t03), [T25](#t25). Use the existing solution and a restricted SharePoint landing library. Validate sender, scope, edition and manifest before admitting a row to the facility queue. The initial sender, target and manifest checks passed locally. Custodian endorsement and actual library permissions remain open.
  - **L19 (in progress).** Continues in [T03](#t03), [T08](#t08), [T09](#t09). Resolve the canonical campaign record and its preferences. Record per-row outcomes, batch counts, cross-channel links and exception ownership. Fence older revisions and make a repeated batch recoverable after a partial import. The fictional tests passed for revision admission, confirmed source matching and interrupted-write recovery. Policy for reinstatement and the durable exception workflow remain open.
  - **Recorded complete in the pilot.** Rehearse a scoped custodian acknowledgement, late-match closeout and exact reopening authority. SharePoint recorded the acknowledgement, reviewed pair and authority. The Dataverse rehearsal also verified eligible consolidation and admission of the exact authorised higher revision. [Fictional qualification](../../../.private/conductor/forms_intake_20261126/staff-handoffs-20261130/qualification.json)
- **Recorded complete in the pilot.** Task: Exercise the confirmed match and campaign revision rules against the packaged flows. `f5e716f`
  - **Recorded complete in the pilot.** Test a confirmed pair in either order and together, including interruption after the campaign identity is reserved. Hold an unconfirmed claim and a later claim that would change an admitted identity.
  - **Recorded complete in the pilot.** Publish a complete corrected preference set, record a withdrawal and replay the older files. Keep the first Forms answers and local case, apply the newest authorised revision and hold conflicting bytes.
  - **Recorded complete in the pilot.** Reuse the local PAC build and independent storage readback. Compare provisioning and validation routes with the Power Automate plugin and Power CAT guidance.

- **L20 (pending).** Continues in [T03](#t03), [T25](#t25). Task: Phase verification and checkpoint under the project workflow. The campaign and facility roles review the fictional release, restricted visibility and reconciled receipt.

### Phase 4. Verify the package and the three staff handoffs

- **L21 (in progress).** Continues in [T23](#t23), [T24](#t24), [T25](#t25). Task: Write failing package, access and recovery assertions.
  - **L22 (in progress).** Continues in [T23](#t23), [T24](#t24), [T25](#t25). Check all workflows' packaged state, connector classification, intake reference allowlist, source literals and target variable usage. Cover unauthorised access through direct list links and omitted case evidence (A11–A12). The package and connector checks passed. Direct access and evidence minimisation across all roles remain open.
- **L23 (in progress).** Continues in [T23](#t23), [T24](#t24). Task: Pack, unpack and compare the new release.
  - **Recorded complete in the pilot.** Generate empty deployment settings with PAC. Match dependencies, component identities, workflow states, bindings and both target profiles. Retain the baseline ZIP and the new checksums. PAC pack, unpack and create-settings passed. All ten workflows carried Off metadata. The local catalogue retains the ZIP fingerprints for releases 0.1.0.0, 0.2.0.0 and 0.3.0.0.
  - **Recorded complete in the pilot.** Run one fictional application through worker correction, workforce review, supervisor capacity, manager recommendation and delegate return and approval. Reuse the first correction receipt on replay and refuse the superseded evidence edition. [Joined fictional case](case-handoffs.md#joined-fictional-handoff)
  - **Recorded complete in the pilot.** Requalify the packaged staff and campaign requests with fictional actors. All 16 tests passed. The joined case retained one application and the approved decision referenced evidence edition 2. [Fictional qualification](../../../.private/conductor/forms_intake_20261126/staff-handoffs-20261130/follow-up.Sk2s79/fictional-qualification.json)
  - **L24 (pending).** Continues in [T25](#t25), [T26](#t26). Walk the same case through the role-facing interfaces with approved participants when access expands. Check direct List and item access, the fields returned and denial of unrelated records. Record staff feedback and follow-up owners.
  - **L25 (pending).** Continues in [T05](#t05), [T06](#t06), [T09](#t09), [T17](#t17), [T25](#t25). Canvas replaces the operational Forms exercise. Preserve the historical recovery checks. For an explicitly scoped development environment exercise, qualify the target connections and form subscription, submit and replay a fictional response, exercise simultaneous writes, read back the actual list item and prove role access. Record any pending native case separately from local checks.
  - **L26 (in progress).** Continues in [T19](#t19), [T26](#t26), [T29](#t29), [T30](#t30). Reconcile expected and observed events, IDs, applications, preferences, discrepancies and resolved returns. Compare staff touches and handoff waiting times to the baseline with the same case mix. Record local policy and licensing decisions in the [MVP review](mvp-review.md). Fictional IDs, application, preference, review and supervision-task counts were reconciled. Human baselines, target licences and return outcomes remain open.
- **Recorded complete in the pilot.** Task: Align the repository's agent and development workflow with the active track. Updated the skill routes and MVP order. The read-only service worklist passed 15 checks on the retained fictional evidence and in-memory variants. Query commit `eb18f05`. [Worklist evidence](mvp-review.md#fictional-supervisor-worklist)
- **L27 (in progress).** Continues in [T03](#t03), [T05](#t05), [T25](#t25). Task: Qualify exact development list access and record the campaign operating agreement.
  - **L28 (in progress).** Continues in [T25](#t25). The restricted pilot site and exact List controls are recorded. The custodian control and anonymous denials passed. The follow-up signed-in site and directory searches returned no test identities, and the pilot CaseGrants List was empty. Sixteen direct role cases remain open. Start the connected staff and campaign walkthrough with R02 through R07 when approved identities are available. [Direct access matrix](intake-qualification.md#direct-access-cases)
  - **L29 (pending).** Continues in [T03](#t03). Confirm draft 0.2 with the campaign custodian and workforce lead. Record their actual authority scope, acknowledgement timings and permitted return route with the agreed edition. [Operating agreement](campaign-custodian-agreement.md)
  - **Recorded complete in the pilot.** Read back all 11 recruitment workflows as Off in developer 0.12.0.4 and managed test 0.5.0.1. [Readback](../../../.private/conductor/forms_intake_20261126/staff-handoffs-20261130/follow-up.Sk2s79/fictional-qualification.json)
- **Recorded complete in the pilot.** Task: Build and rehearse the workforce, worker and supervisor handoffs in the existing solution. `8e4c7a1`
  - **Recorded complete in the pilot.** Corrections, returned work and workforce closure passed locally for the same reference. Access and user walkthroughs are part of connected qualification.
- **Recorded complete in the pilot.** Task: Build and rehearse an evidence-bound manager and delegate decision packet. `8e4c7a1`
  - **Recorded complete in the pilot.** The recorded return used evidence edition 1. The later recommendation and approval used verified edition 2 on the same case. The competing decision test retained one next event.
- **L30 (pending).** Continues in [T24](#t24), [T25](#t25), [T26](#t26). Task: Phase verification and checkpoint under the project workflow. Report local, target and role walkthrough results separately. Present unresolved gaps with their owners for the next track.

### Phase 5. Adapt the eight recruitment templates

- **Recorded complete in the pilot.** Adapt all eight remaining source identities in implementation commit `4466247`. Map all 34 tasks in the four historical nursing BPMN views to their JMO owners and dispositions. Validate the historical models and the new packet BPMN against the BPMN 2.0 schema.
- **Recorded complete in the pilot.** Exercise the saved workflows with fictional records. Sixty tests and independent readback of twenty cases cover duplicate intake, confirmed matches, role handoffs, contested placements, timing and delivery recovery.
- **Recorded complete in the pilot.** Export inactive native managed and unmanaged packages. Verify 11 workflow identities, two Standard connector references, 17 environment variables, the earlier settings contract and the retained recovery edition. Import the managed baseline and promote the update in the existing test environment.
- **Recorded complete in the pilot.** Export the nine original definitions from separate inactive development copies. Verify each native ZIP against its source and retain individual files, summaries and a bundle. [Native source archives](../../../.private/alm/original-template-exports-20261127/README.md)
- **Recorded complete in the pilot.** Record the solution edition, test scope, diagram decisions and follow-up owners. [Recruitment release](recruitment.md)
- **L31 (pending).** Continues in [T03](#t03), [T21](#t21), [T25](#t25). Qualify direct SharePoint role access, signed local materials, provider-side delivery and the campaign operating agreement before any connected pilot.

### Phase 6. Qualify the inactive intake and rehearse the custodian handoff

- **Recorded complete in the pilot.** Read the existing developer solution and managed test. In each, 11 flows were Draft/Off and both connector IDs and all 17 environment values were blank. The retained account passed the SharePoint root read. Created and read back the fictional Form with four required question IDs and responses closed. Confirmed the SharePoint site was absent and self-service creation disabled. [Intake qualification](intake-qualification.md)
- **L32 (in progress).** Continues in [T25](#t25). Define and verify direct access. The matrix gives the expected access and a denied counterpart for 17 role and connection cases. The existing private site and fictional targets were provisioned in Phase 7. Participant testing awaits approved test identities. [Direct access cases](intake-qualification.md#direct-access-cases)
- **Recorded complete in the pilot.** Draft the custodian agreement covering acknowledgement, late-match adjudication and reopening. Exercise the existing workflow definitions using fictional data. Twenty-nine focused tests and independent readback of 13 snapshots passed. A separate local replay used the new Form’s question mapping and returned one application. [Draft agreement](campaign-custodian-agreement.md) · [Evidence](intake-qualification.md#what-the-checks-established)
- **Recorded complete in the pilot.** Create 16 fictional personas and simulate intake, exception and decision feedback. Record what the draft incorporated and what the actual staff walkthrough should measure. [Persona walkthrough](persona-walkthrough.md)
- **L33 (pending).** Continues in [T03](#t03), [T25](#t25). Confirm the draft with the campaign and workforce leads. Agree operating scope, publisher, receipt route and timing. Verify the role matrix before accepting connected intake.

### Phase 7. Reuse a private pilot site and build the Canvas forms

- **Recorded complete in the pilot.** Verify the existing private Clinical Hub site and isolate 15 versioned JMO pilot lists and libraries. Record the native site, fields and bindings.
- **L34 (in progress).** Continues in [T25](#t25). Recheck direct access. R15 passed for the signed-in custodian. All 24 anonymous controls returned HTTP 403 again. The signed-in pilot site search on 30 November found no approved JMO roster. Sixteen role outcomes still require their approved identities. [Role-access follow-up](canvas-pilot.md#role-access-follow-up)
- **Recorded complete in the pilot.** Add both Canvas forms to the developer solution at 0.6.0.0. Verify their saved app documents and three data-source values.
- **Recorded complete in the pilot.** Verify exact app bytes in the managed and unmanaged exports. Recheck that all 11 flows are Off in both environments. Record syntax checks and fictional workflow regression.
- **L35 (pending).** Continues in [T05](#t05), [T25](#t25). Complete app-specific SharePoint consent and run the two Studio rehearsals. Complete direct testing under the outstanding role identities. [Pilot evidence](canvas-pilot.md)

### Selection-sheet follow-up pilot

The pilot uses its own Power Automate solution and Microsoft List. The existing team's shared Excel table supplies intake evidence across its unit values. Workforce staff own the follow-up decision, assigned officer, due date and receipt date. The first slice covers selection-sheet follow-up. [Pilot guide](../../../selection_sheet/README.md)

The [CareOps integration plan](careops-integration.md) compares the create-only and conditional-update options, records the existing suite boundaries and orders the work through fictional qualification and source admission.

#### Repository acceptance

- **Recorded complete in the pilot.** Qualify the whole named table used by the existing team. The packaged rehearsals preserved different and blank unit values, skipped unused table rows, held unkeyed applications and replayed without duplicate creates. The conditional edition held a changed unit for review and preserved staff receipt fields. [Shared workbook package and test evidence](../../../.private/alm/selection-sheet-pilot/2026-12-01/shared-workbook/verification.json)
- **Recorded complete in the pilot.** Exercise the inactive package with 257 fictional rows. Both Excel and Lists process pages of 256 and one. The first Apply creates 257 cases. An unchanged replay creates zero. Recovery after an interrupted write preserves the first 37 cases and creates the remaining 220. Check that a concurrent staff edit and recorded receipt survive the refresh. [Packaged workflow tests](../../../tests/test_selection_sheet.py)
- **Recorded complete in the pilot.** Verify the reproducible List setup, unique application reference, scoped query index, both views and the receipt-date rule. Rehearse creation, readback and recovery from an uncertain response with fictional SharePoint requests. [Worklist tests](../../../tests/selection_sheet_worklist.test.mjs)
- **Recorded complete in the pilot.** Verify the application-reference backfill for a frozen workbook edition. Two fictional applications by the same person retain distinct references after sorting. Rows with missing keys stay out of the import. The saved copy verification checks the named table and prior values and formulas. [Backfill tests](../../../tests/test_selection_sheet_backfill.py)
- **Recorded complete in the pilot.** Generate opaque references for explicitly reviewed application rows, retaining known references and refusing to overwrite the saved mapping. Provide the recommended workbook marker configuration without asserting real-data readiness. [Backfill guide](../../../selection_sheet/README.md#backfill-application-references)
- **Recorded complete in the pilot.** Build the create-only refresh and its held-change receipt. Fictional local tests cover creates, replay, ambiguous and missing keys, changed cases and interrupted writes. The release contains no SharePoint HTTP or existing-item update action. [Create-only tests](../../../tests/test_selection_sheet_create_only.py)
- **Recorded complete in the pilot.** Build the inactive version check candidate and higher version create-only recovery. Pack and unpack both. Rehearse a timely update, concurrent staff receipt, missing source records and an uncertain response against fictional connectors. [Version check guide](../../../selection_sheet/README.md#version-check-candidate)

#### Native developer acceptance

- **Recorded complete in the pilot.** Provision the versioned List and the restricted Source, Snapshots and Receipts folders on the private Clinical Hub site. Verify the unique `ApplicationRef`, indexed `FlowScope`, both views and the custodian's access. Import 1.0.0.1 and read back the Off state, the Excel and SharePoint connection references and the fictional Preview settings. [Native setup receipt](../../../.private/alm/selection-sheet-pilot/2026-11-30/native-setup/setup-receipt.json)
- **Recorded complete in the pilot.** Preview projected 257 creates from `Working-FICTIONAL.xlsx`. The List remained empty. The native receipt identifies the source version, and the snapshot contains the same 257 table rows. [Fictional run evidence](../../../.private/alm/selection-sheet-pilot/2026-11-30/native-rehearsal/fictional-import-acceptance.json)
- **Recorded complete in the pilot.** Apply created 257 distinct application references, each at item version 1.0. Replay recorded 257 unchanged cases. The List readback matched every case and version, with zero new items. The working workbook retained its version and bytes across all three runs. [Fictional run evidence](../../../.private/alm/selection-sheet-pilot/2026-11-30/native-rehearsal/fictional-import-acceptance.json)
- **Recorded complete in the pilot.** Verify direct List and item access under the existing custodian account. DEMO-017 appeared in **My outstanding documents** while assigned and Outstanding. SharePoint rejected both incomplete edits. Standard **Edit** saved **Date received** and **Received** together in version 3.0. The case left the refreshed queue and stayed closed after a fictional Apply refresh with zero List writes. [Owner verification](../../../.private/alm/selection-sheet-pilot/2026-11-30/native-closure/owner-closure-acceptance.json)
- **Recorded complete in the pilot.** Retest **Record receipt** on DEMO-018 with the date entered first. Both fields were saved in version 3.0, and the owner's outstanding queue was empty. The subsequent guarded create-only Apply replay left that version closed and the queue empty. [Shortcut observation](../../../.private/alm/selection-sheet-pilot/2026-11-30/native-shortcut-retest/shortcut-observation.json) · [Apply observation](../../../.private/alm/selection-sheet-pilot/2026-11-30/native-refresh-qualification/apply-observation.json)
- **Recorded complete in the pilot.** Run guarded Preview and Apply replays over the existing 257 fictional cases. Each receipt recorded 171 unchanged and 86 needing source review, with no missing references or creates. The reference column was confirmed required and unique in the List. [Preview observation](../../../.private/alm/selection-sheet-pilot/2026-11-30/native-refresh-qualification/preview-observation.json) · [Apply observation](../../../.private/alm/selection-sheet-pilot/2026-11-30/native-refresh-qualification/apply-observation.json)
- **Recorded complete in the pilot.** Exercise a separate fictional workbook with one changed case, one missing case and one new case. Native Preview held the change, reported the missing reference and proposed one create. Apply created that case at version 1.0; replay created none and left it at version 1.0. The missing case retained its closed version 3.0. [Exception verification](../../../.private/alm/selection-sheet-pilot/2026-11-30/native-exceptions/replay-observation.json)
- **Recorded complete in the pilot.** Close the fictional custodian qualification on the installed create-only pilot. The List still requires a unique indexed text ApplicationRef, both views read back, and DEMO-017 remains Received with its date at version 3.0. PAC confirmed 1.0.0.15 Off with Preview saved. Eight package checks and ten backfill checks passed. [Fictional acceptance](../../../.private/alm/selection-sheet-pilot/2026-11-30/operator-readiness.BsJAfN/fictional-acceptance.json)
- **L36 (pending).** Continues in [T10](#t10), [T12](#t12). Before an operational Apply, verify the exact List's unique-key field. The flow records an operator attestation rather than re-reading field metadata itself.
- **L37 (pending).** Continues in [T25](#t25). When the owner expands access, test each approved officer’s direct List and item access and confirm they see their own assignments in **My outstanding documents**.
- **Recorded complete in the pilot.** Inspect the workbook's **Selection Sheet Received** dropdown. Its heading and choices support interpreting `complete` as received and `outstanding` as outstanding; blank stays unknown. The packaged fictional replay verified the mapping to Workbook status while preserving the officer's receipt and date. [Workbook contract](../../../.private/alm/selection-sheet-pilot/2026-11-30/independent-workbook-contract/source-contract.json) · [Packaged marker replay](../../../.private/alm/selection-sheet-pilot/2026-11-30/independent-workbook-contract/packaged-marker-verification.json)
- **L38 (pending).** Continues in [T10](#t10), [T11](#t11), [T12](#t12). Before processing real workbook rows, confirm the marker interpretation and the exact shared workbook table. Resolve ambiguous rows and retain one stable `ApplicationRef` per confirmed application in that table. Verify any backfill on a private copy before applying it to the shared file. Preview the exact workbook and List and reconcile held rows before operational Apply.
- **L39 (pending).** Continues in [T13](#t13). Confirm the exact environment permits the SharePoint HTTP action. Exercise the stale and current List item versions in the owner-only developer pilot before using the conditional package. Keep create-only refresh and manual List review available.

The 30 November import initially failed while reading the environment-variable XML. Version 1.0.0.1 matches the native export format. The List setup now sends the OData format required to save both views. After import, the List, Snapshots and Receipts were empty and the staged workbook still held the 257 fictional rows. [Initial preflight](../../../.private/alm/selection-sheet-pilot/2026-11-30/acceptance.json) · [Native setup receipt](../../../.private/alm/selection-sheet-pilot/2026-11-30/native-setup/setup-receipt.json)

The tenant's Advanced Connector Policy blocked activation of the full flow because it uses the SharePoint HTTP action. The three fictional runs used 1.0.0.6, a temporary edition restricted to the saved workbook and List. It uses standard read and create actions and stops when an existing case needs reconciliation. The full definition was restored in 1.0.0.7 and verified Off with Preview saved. Live sync still needs a permitted way to update source fields with a version check. [Fictional run evidence](../../../.private/alm/selection-sheet-pilot/2026-11-30/native-rehearsal/fictional-import-acceptance.json)

The owner chose to keep the pilot under existing access. The first receipt rehearsal used standard **Edit** with the date entered before status. The status-first **Record receipt** attempt failed; a later date-first shortcut test saved the pair successfully. Version 1.0.0.8 refreshed the unchanged workbook and preserved all 257 List item versions. The full flow was restored in 1.0.0.9 and verified Off with Preview saved. [Private walkthrough](../../../.private/alm/selection-sheet-pilot/2026-11-30/native-closure/JMO%20selection-sheet%20pilot%20walkthrough.pdf) · [Shortcut observation](../../../.private/alm/selection-sheet-pilot/2026-11-30/native-shortcut-retest/shortcut-observation.json)

The guarded create-only editions 1.0.0.10 and 1.0.0.11 completed fictional Preview and Apply replays. Editions 1.0.0.13 and 1.0.0.14 then verified changed, missing and new cases with a separate fictional source. Version 1.0.0.15 is installed with the regular create-only definition, the original fictional bindings and Preview settings. Native readback verified that it is Off and that its actions and trigger match the package. The captured workbook's bytes differed from the locally generated fixture, while all 257 named-table rows matched. The real workbook backfill and a permitted conditional update remain open. [Native readback](../../../.private/alm/selection-sheet-pilot/2026-11-30/native-exceptions/final-installed-check.json) · [Snapshot verification](../../../.private/alm/selection-sheet-pilot/2026-11-30/native-exceptions/snapshot-verification.json)

### Solution-native implementation

The Dataverse source and release commands are in commit `7124f6e`. The candidate manifests record hashes of the source and both package variants for each stage. [Delivery evidence](dataverse-delivery.md)

The 0.11.0.0 contract changes are in commit `e0306a5`. The earlier stages remain available as release history. [Current evidence](../../../.private/alm/dataverse/reconciliation-20261129/verification.json)

- **Recorded complete in the pilot.** Build and locally verify 0.7.0.0 with recruitment, campaign reconciliation, staff handoffs and evidence-bound decisions. The same draft replay yields one application. Confirmed pairs in either arrival order share an application. Late confirmed pairs preserve both case histories and record the disposition.
- **Recorded complete in the pilot.** Build and locally verify 0.8.0.0 with ranked preferences, competing capacity, dated assignments and worker responses. A superseded slot endorsement holds the proposal.
- **Recorded complete in the pilot.** Build and locally verify 0.9.0.0 with assigned assessment work, signed editions, overdue views and charts by service and term.
- **Recorded complete in the pilot.** Build and locally verify 0.10.0.0 with intern and IMG Ahpra preparation and three pathway receipt rehearsals. PAC read back eight ZIPs across the four stages.
- **Recorded complete in the pilot.** Verify one solution identity and the component delta from each installed baseline to the cumulative candidate. Earlier releases are implementation checkpoints.
- **Recorded complete in the pilot.** Implement and locally verify grouped supervision, stable Forms cutover keys, authorised archive and restore, scoped campaign preferences, row receipts and late-match closeout.
- **Recorded complete in the pilot.** Implement and locally verify Worker handoff, worker availability, dated placement revisions, roster and commencement evidence, assessment handover, protected cohort reporting and separate Ahpra outcomes. [Conductor contract assessment](dataverse-delivery.md#conductor-contract-assessment)
- **Recorded complete in the pilot.** Package one cumulative 0.11.0.0 release. Verify both PAC ZIPs, role and column metadata, native views and the bound custom APIs. Validate a fictional target configuration and prepare positive and negative direct-read queries.
- **L40 (pending).** Continues in [T02](#t02), [T03](#t03), [T17](#t17), [T30](#t30), [T32](#t32). The staff release uses Canvas. Historical Forms provenance and prior-writer closure remain in scope. Approve the real Forms source inventory, prior writer closure, custodian procedure, medical workforce rules, reporting privacy settings and current registration forms.
- **Recorded complete in the pilot.** Renew the retained CLI session. On 29 November, the approved account verified 0.6.0.0 unmanaged in developer and 0.5.0.1 managed in test. All 11 flows were Off in each environment. [Authenticated readback](../../../.private/alm/dataverse/reconciliation-20261129/authenticated-cli-readback.json)
- **Recorded complete in the pilot.** Confirm the pilot disposition. The managed Update retains the legacy components and both environments retain the same 11 Off flows.
- **Recorded complete in the pilot.** Import the corrected 0.11.0.0 unmanaged ZIP in developer. Verify its tables, roles, command definitions and saved app. Save a fictional draft with PAC Power Fx and verify duplicate rejection at the Dataverse alternate key. [Developer qualification](dataverse-delivery.md#connected-release-and-qualification)
- **Recorded complete in the pilot.** Verify a positive control for all ten restricted Dataverse columns using three fictional records and the current administrator. The earlier draft contact read covered an ordinary column. Ordinary-role checks remain open. [Secured-column controls](../../../.private/alm/dataverse/reconciliation-20261130/continued-pilot/secured-field-positive-readback.json)
- **Recorded complete in the pilot.** Qualify explicit CLI submission of a saved draft on the three Dataverse tables. Reuse the existing transaction and receipts.
  - **Recorded complete in the pilot.** Install the developer plug-in and intake step and exercise the no-authority control. The rejected update left the draft unchanged. [CLI qualification](dataverse-delivery.md#connected-release-and-qualification)
  - **Recorded complete in the pilot.** Register and package all three scoped Update steps in both solution modes. Install the cumulative 0.12.0.2 unmanaged edition in developer. [Release verification](../../../.private/alm/dataverse/reconciliation-20261130/continued-pilot/owner-fix/0.12.0.2/release.json)
  - **Recorded complete in the pilot.** Add exact step-state readback to the ALM preflight. Restore the three Dataverse steps after default import disabled them. Verify all 11 legacy cloud flows are Off in developer and test. [Final step states](../../../.private/alm/dataverse/reconciliation-20261130/continued-pilot/dev-final-draft-steps.txt)
  - **Recorded complete in the pilot.** Identify the earlier owner-team failure. The service-owned reservation passed, and the empty team's Application create rolled back. Retain the control for future team-based qualification. [Application rollback](../../../.private/alm/dataverse/reconciliation-20261130/continued-pilot/cli-owner-fix-enabled-control/readback.json)
- **Recorded complete in the pilot.** Add Basic Read for caller-owned receipts to the 16 draft-author roles that lacked it. The package comparison preserved their existing IDs and other privileges. Developer export verifies Basic receipt Read on all 19 draft-author roles. [Native verification](../../../.private/alm/dataverse/reconciliation-20261130/approved-pilot/operator-pilot/native-package-readback.json)
- **Recorded complete in the pilot.** Qualify a fictional single-operator pilot in developer with the existing PAC session. Use a dated policy for the exact operator and fictional scope, then verify committed intake, replay and campaign changes through the existing commands.
  - **Recorded complete in the pilot.** Verify that the two saved draft submissions result in one application. After the concurrent collision, replay the rejected request and check that its receipt points to the same record. Confirm that changed answers preserve the original and open one review. [Native replay](../../../.private/alm/dataverse/reconciliation-20261130/approved-pilot/operator-pilot/intake-replay/acceptance.json)
  - **Recorded complete in the pilot.** Confirm the fictional campaign match, correct its preference and withdraw the campaign source. Check that both sources point to the same application and the local application stays open. [Native campaign proof](../../../.private/alm/dataverse/reconciliation-20261130/approved-pilot/operator-pilot/campaign-resumed/acceptance.json)

### Deferred rollout

- **L41 (pending).** Continues in [T31](#t31), [T32](#t32), [T34](#t34). Qualify team-based ownership and exercise the joined staff, placement, assessment and registration case with the approved actor roles.
- **L42 (pending).** Continues in [T34](#t34). Publish the JMO app through a CLI route scoped to the app and verify the staff walkthrough.
- **L43 (pending).** Continues in [T25](#t25), [T34](#t34). Apply approved role and field profile assignments and run the direct row, receipt and secured column checks with the approved actors. Complete the 16 outstanding SharePoint checks with the approved roster.
- **L44 (pending).** Continues in [T34](#t34). After developer qualification, apply one managed Update to test and verify the installed version, the new app and the retained legacy flow states.
