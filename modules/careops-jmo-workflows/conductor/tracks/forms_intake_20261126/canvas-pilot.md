# Private SharePoint pilot and Canvas forms

**27 November 2026 · JMO Recruitment Bootstrap 0.6.0.0**

The fictional pilot uses the existing private Clinical Hub SharePoint site. The 14 lists and libraries required by the solution and one dedicated Canvas intake list each have unique permissions, versioning and a single owner assignment. The site-level access assignments matched the preflight. Nine fictional records provide two cases, two comparison requests, workforce and supervisor items, and the pilot Forms binding row. [Private SharePoint readback](../../../.private/conductor/forms_intake_20261126/canvas-pilot-20261127/direct-access.json) · [Fictional items](../../../.private/conductor/forms_intake_20261126/canvas-pilot-20261127/fictional-sharepoint-items.json)

## Direct role access

The signed-in site custodian read all 15 lists and libraries and nine known items by ID. The same direct requests without a session returned HTTP 403 for every list and item. The role identities and required positive controls are still needed for 16 of the 17 cases. The owner account has administrative access and cannot qualify a worker's own-item boundary. [Role matrix and evidence](intake-qualification.md#direct-access-cases) · [Exact endpoints and results](../../../.private/conductor/forms_intake_20261126/canvas-pilot-20261127/direct-access.json)

CaseRequests uses the SharePoint own-item read and write settings. Qualifying a worker requires two ordinary authors, an own and other request, and an edit and delete permission check. The Canvas intake staging list enforces an indexed unique intake key. SharePoint rejected that key constraint while own-item visibility was enabled, so the staging list uses an owner-only list boundary. Access for list testers should be scoped to the appropriate list, item or reduced packet. [Microsoft SharePoint permission levels](https://learn.microsoft.com/en-us/sharepoint/understanding-permission-levels) · [SharePoint own-item setting](https://learn.microsoft.com/en-us/openspecs/sharepoint_protocols/ms-primepf/f6862437-99b2-42ed-85c8-aa75314ad309)

## Canvas form behaviour

| App | Pilot form and saved record |
| --- | --- |
| JMO Pilot Local Intake | Four intake questions cover contact email, preferred service, preferred term and supervision. A successful save returns a staging receipt. Repeated submissions under the same key preserve the first answers and return the same receipt for matching answers. |
| JMO Pilot Staff Case Requests | Workers, supervisors, workforce, campaign custodians, managers and delegates can rehearse 13 casework actions. The form keeps the case reference, action and reason together, and asks for the task or review reference, sequence and evidence edition as needed. A saved request awaits action by workforce. |

The role menu selects the rehearsal form. SharePoint enforces access and the casework flow checks the actual request author and CaseGrants when enabled in a future approved exercise. Canvas intake writes to a staging list. Microsoft Forms remains the designed input to the Off local intake flow and the statewide campaign retains its separate authorised handoff. The Forms designer remains closed to responses. [Intake and campaign scope](spec.md) · [Casework contract](case-handoffs.md)

Both apps use the Standard SharePoint connector with pilot data-source variables for the site and each list. The flow connection references and flow target variables are independently configurable. The native site and list IDs and proposed Forms values belong to the private deployment settings. [Microsoft data-source variables](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/environmentvariables) · [Canvas package and manifest](../../../.private/alm/v0.6.0.0/release.json)

## Native release and testing

The developer solution is version 0.6.0.0. Both Canvas apps are Ready and all three pilot Canvas bindings were read back. The native managed and unmanaged exports contain the exact same two app documents. The original 11 workflows remain Off in developer and in managed test, which is still on 0.5.0.1. Both flow connection references and all 17 flow target values are blank. [Native qualification](../../../.private/conductor/forms_intake_20261126/canvas-pilot-20261127/qualification.json) · [Solution exports](../../../.private/alm/v0.6.0.0/README.md)

Sixty fictional workflow tests passed and the Power Fx parser accepted the saved app properties. Power Apps Studio opened each editor and requested consent to use the existing SharePoint connection. Native app submission and staff acceptance still need the Studio and role checks. [Workflow regression](../../../.private/conductor/forms_intake_20261126/canvas-pilot-20261127/fictional-regression.txt) · [Power Fx syntax check](../../../.private/conductor/forms_intake_20261126/canvas-pilot-20261127/canvas-powerfx-check.txt)

## Pilot acceptance

Use existing approved test identities for the roles in the matrix. Recheck each exact list or item from that actor's session. Invite no outside account during this rehearsal. For the worker and supervisor experience, use the same fictional case reference to check a correction, confirm river term capacity, return the request with a reason and verify the corresponding staff receipt. For manager and delegate review, verify that the reason and exact evidence edition travel together. The custodian's acknowledgement, late-match and reopening responsibilities still require agreement. [Persona walkthrough](persona-walkthrough.md) · [Draft custodian agreement](campaign-custodian-agreement.md)

## Role access follow-up

On 30 November, the retained SharePoint CLI session required sign-in. The existing signed-in Codex browser session opened the private pilot site. A search scoped to that site for a JMO test account, test identity, access roster or pilot approval found no candidate roster. The custodian and anonymous controls below remain the only completed direct role evidence. [Site search receipt](../../../.private/alm/dataverse/reconciliation-20261130/continued-pilot/sharepoint-roster-browser-readback.json)

The local JMO records, linked Queensland Health records and Clinical Governance trial records contained no account approval for JMO role testing. Four Clinical Hub participants have permission evidence for the separate M&M pilot. The fictional accounts in the JMO test data are placeholders for local rehearsal. [Approval search and role dispositions](../../../.private/conductor/forms_intake_20261126/role-access-20261127/qualification.json)

All 24 signed-out requests to the same 15 lists and libraries and nine fictional items again returned HTTP 403. The earlier custodian read supplies the positive controls for those exact resources. The external applicant and referee cases have this anonymous denial evidence. All 16 outstanding role cases still require their approved signed-in identities and positive controls, including an assigned runtime identity for the connection case. [Fresh direct requests](../../../.private/conductor/forms_intake_20261126/role-access-20261127/anonymous-recheck.json) · [Full role matrix](intake-qualification.md#direct-access-cases)

The retained Microsoft 365 and PAC sessions expired. Queensland Health asked for a federated sign-in when the Microsoft 365 client requested renewal. The live search for an approved roster and the new flow status query await sign-in. The earlier native read verified all 11 flows Off in both environments. [Sign-in and workflow read evidence](../../../.private/conductor/forms_intake_20261126/role-access-20261127/qualification.json)

The user reported signing in. The Microsoft 365 client’s callback was still pending when checked. A direct Clinical Hub identity read returned UnauthorizedAccessException, and the site opened the Queensland Health sign-in page. The PAC read also returned its sign-in-frequency error again. The live roster and signed-in role checks remain open. [Sign-in verification](../../../.private/conductor/forms_intake_20261126/role-access-resumed-20261127/qualification.json)
