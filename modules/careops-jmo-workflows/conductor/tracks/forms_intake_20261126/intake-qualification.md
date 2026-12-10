# Intake qualification with flows Off

**Initial baseline observed 27 November 2026 · Solution 0.5.0.1**

The Queensland Health developer environment and managed test both returned all 11 JMO workflows as Draft/Off. Both runtime connection references and all 17 environment values were blank in each environment. The fictional Microsoft Form was created in the Queensland Health account with four required questions and response collection closed. At this checkpoint SharePoint self-service site creation was disabled. The later qualification reused the existing private Clinical Hub site with unique JMO list permissions. [Current pilot results](canvas-pilot.md) [Native readback and discovery](../../../.private/conductor/forms_intake_20261126/intake-qualification-20261127/qualification.json)

## What the checks established

| Check | Result |
| --- | --- |
| Forms binding | The saved release uses one configured Form ID for the new-response trigger and Get response details. The solution still has blank Forms settings and connection reference. The development connection inventory showed no Forms connection. The saved fictional Form has a verified Form ID and question IDs for contact, service, term and supervision. The designer confirmed the Queensland Health audience and closed response collection. [Forms connector contract](https://learn.microsoft.com/en-us/connectors/microsoftforms/) |
| SharePoint binding | The current solution has no configured site, list or library IDs, or assigned SharePoint connection. The SharePoint connection visible in development belongs to a separate project. The retained Microsoft 365 CLI account read the Queensland Health root and verified the signed-in identity. The tenant status endpoint returned Not Found for the proposed pilot site. The CLI preflight could not establish site-management permission, and the signed-in SharePoint Build page showed its Site control disabled. Queensland Health directs site service requests to its SharePoint Service Catalogue. |
| Fictional binding and intake | Twenty-nine local checks used the saved 0.5.0.1 definitions. They exercised missing or wrong bindings, unreadable list schema, Forms replay, both confirmed-match arrival orders, campaign revision and withdrawal, and staff and custodian requests. A further replay used the new Form’s exact question IDs with synthetic answers in the fixture runner and returned the same Application ID twice. [New Form mapping receipt](../../../.private/conductor/forms_intake_20261126/intake-qualification-20261127/form-mapping-rehearsal.json) · [Focused test results](../../../.private/conductor/forms_intake_20261126/intake-qualification-20261127/fictional-verified/tests.txt) · [Independent fictional readback](../../../.private/conductor/forms_intake_20261126/intake-qualification-20261127/fictional-readback.json) |
| Direct SharePoint role access | The tenant root read verified the investigator's identity and site metadata. No named pilot role or case was available for a direct read. SharePoint access checks need the exact fictional resources and authorised test identities. |

## Direct access cases

Use the known fictional cases in the designated site. Verify the expected access through the intended entry point and a direct list, item or library URL. For a denial, first establish that the item exists under its authorised owner. Check the accessible fields and fields hidden from a view through the direct item response. CaseGrants governs workflow actions. SharePoint permissions on the site, list, library or item govern direct access. [SharePoint permission levels](https://learn.microsoft.com/en-us/sharepoint/understanding-permission-levels) · [Direct item command](https://pnp.github.io/cli-microsoft365/cmd/spo/listitem/listitem-get/)

| Case | Role | Expected access | Expected denial or limit |
| --- | --- | --- | --- |
| R01 | Applicant outside the tenant | Approved Forms response surface for the fictional pilot, or an assisted path where org-only Forms is used | Direct access to Applications, Reviews, Forms results and staff requests |
| R02 | Authenticated worker | Own CaseRequests item and scoped response for their case | Other authors’ requests, workforce queue, applicants’ raw answers |
| R03 | JMO workforce coordinator | Assigned Reviews item, linked Application, registered evidence needed for the case | Other facility case, publisher or grant administration |
| R04 | Clinical supervisor | Current assigned service and term capacity packet with case reference, term and next action | Other service item, superseded or withdrawn task link in the ordinary worklist, applicant answers and delegate packet |
| R05 | Hiring or receiving manager | Assigned evidence summary or receiving-manager packet and own recommendation | Other service case, raw unrelated documents and grant history |
| R06 | Appointment delegate | Assigned recommendation and exact evidence edition or return reason | Unassigned packet and unrelated confidential evidence |
| R07 | Campaign custodian | Scoped receipt for an authorised release or match exception | Local Forms answers, unrelated facility or round, whole workforce queue |
| R08 | Campaign publisher | Designated delivery library and the exact published pilot file | SourceBindings write permission, decisions, applicant and workforce lists |
| R09 | Panel member | Own appointed case packet, conflict declaration, matched interview details | Other panel member’s disclosure, unassigned applicant packet, delegate record |
| R10 | External referee | One purpose-specific reference request through the approved source channel | The SharePoint pilot lists and the second referee’s report |
| R11 | Director | Assigned checklist and the recorded sign or return action | Other director’s packet and HR record |
| R12 | HR and contracts | Scoped authorised contract handoff and completion reference | Raw selection, supervisor, panel or other service evidence |
| R13 | Medical education | Assigned term, orientation checklist and completion evidence | Personnel documents and other assignment packets |
| R14 | Systems access owner | Approved assignment-related access handoff and receipt | Selection evidence, protected HR record and credentials in a case item |
| R15 | SharePoint site or platform custodian | Intended metadata, declared fields and authorised effective-permission evidence | Cross-project reads. Report administrative visibility separately from ordinary staff controls. |
| R16 | Privacy or records reviewer | Exact authorised audit slice and its source or retention reference | Unrelated recruitment records and standing access beyond the review scope |
| R17 | Flow connection identity | Exact Forms metadata with the assigned connection and the necessary SharePoint metadata, reads and scoped item rights | Unrelated sites or resources. Validate read and write permission separately from workflow execution. |

R15 passed in the site custodian's session. R01 and R10 have a verified anonymous denial for SharePoint. The remaining outcomes and the authorised positive access for R01 and R10 still need distinct test identities. Some positive checks require a reduced packet or worklist at a dedicated access boundary. [Current role results](canvas-pilot.md#direct-role-access) Filtered views alone cannot protect other cases or sensitive columns. Test the worker’s own-item rule with an ordinary role principal. SharePoint's own-item setting permits exceptions for users with Manage Lists rights. Test actual permissions as well as the application’s role validation. [SharePoint ReadSecurity settings](https://learn.microsoft.com/en-us/openspecs/sharepoint_protocols/ms-primepf/f6862437-99b2-42ed-85c8-aa75314ad309)

## Continue pilot qualification

1. Use the saved Form ID and four question IDs from the private designer receipt. Match the response audience and assigned Forms connection identity. A Forms metadata read can confirm the form without enabling its webhook. Match the question IDs against one authorised fictional response if such a response is already available.
2. Use the existing private Clinical Hub site and the verified unique pilot list assignments. The exact GUIDs and SourceBindings registration are in the private receipt. Check the fictional control items and their direct links under each listed role. Keep account and resource identifiers in the private receipt.
3. Reconcile the matrix with the pilot owner. Record each observed result with identity, date, direct URL or list and item IDs, fields returned, reference to the positive control and the evidence location. An owner-side effective-permissions report supports diagnosis. A read using the approved role identity is the direct access test. A missing item or unrelated sign-in failure makes a denial inconclusive.
4. Use the saved, stopped flows for definition and configuration readback. Use the fictional fixture runner for replay and the case walkthrough. An active Forms subscription or hosted flow run is outside this Off-state qualification.

The approved role roster and fictional test items belong in the pilot receipt. Record connector access, permission scope and staff acceptance as distinct outcomes. [Native site provisioning evidence](../../../.private/conductor/forms_intake_20261126/intake-qualification-20261127/site-ui-blocker.json) · [SharePoint provisioning contract](../../../.private/alm/v0.5.0.1/sharepoint-contract.json)

The draft agreement provides a proposed procedure for acknowledgement, late matches and reopening. The simulated feedback identifies the first changes to the role handoffs and what to test with people once the target is available. [Draft agreement](campaign-custodian-agreement.md) · [Persona walkthrough](persona-walkthrough.md) · [Implementation plan](plan.md)
