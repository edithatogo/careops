# Staff handoffs and evidence-bound decisions

Version 0.4.0.0 adds a SharePoint flow for staff and custodian requests. The 49 fictional tests read the flow definitions from the packaged solution. The outcome records were then read independently from saved SQLite snapshots. The solution contains eleven workflows with Off metadata. [Solution ZIP](../../../.private/alm/v0.4.0.0/JMORecruitmentBootstrap_0_4_0_0.zip) · [Fictional readback](../../../.private/alm/v0.4.0.0/fictional/readback.json)

## Fictional staff and campaign qualification on 2 December 2026

The local 0.12.2.2 solution requires the custodian to acknowledge the same campaign exception before recording a late match. A replacement review or a receipt added after the decision holds the match for review. In the fictional walkthrough, the worker requested a correction, the supervisor confirmed capacity after a return, and the delegate approved evidence edition 2 after a revised recommendation. Recording the late match preserved both case histories and the delegate decision. The custodian authorised reopening at revision 3. The SharePoint campaign record stayed withdrawn at revision 2 for Workforce review. All 41 focused checks passed against the ZIP, which contains 12 Off workflows. [Case history](../../../.private/conductor/forms_intake_20261126/staff-campaign-20261202/qualification.8pUQ0A/release/same-case-handoffs.json) · [Package readback](../../../.private/conductor/forms_intake_20261126/staff-campaign-20261202/qualification.8pUQ0A/release/package-readback.json)

The custodian read the three pilot Lists directly. Each List had one assignment, to the custodian. The custodian authored all 19 requests. The three case grants included no worker, and the scoped site and directory searches returned zero matches for a test roster or account. Sixteen access cases remain open under T25. The campaign custodian and Workforce lead still need to agree the authority, timing and return route in draft 0.2 under T03. T19 still needs confirmation of the applicable decision authority. [Access receipt](../../../.private/conductor/forms_intake_20261126/staff-campaign-20261202/qualification.8pUQ0A/direct-access.json) · [Draft agreement](campaign-custodian-agreement.md)

## Staff workflow

Enter the existing case reference in the request title and choose an action in the typed SharePoint request fields. Add a reason and the evidence or task reference requested for that action. The flow reads the saved item's author and version and checks an effective grant for that role and application. The author and authority come from the saved list and the restricted grant record. [SharePoint schema and access contract](../../../.private/alm/v0.4.0.0/sharepoint-contract.json)

| Role | Action and information needed | Verified result |
| --- | --- | --- |
| Worker | Submit a correction with the case reference and reason. | Replaying the same request queued one exception on the original application. The submitted answers and staff record were preserved. |
| Workforce | Use Reviews as the shared exception queue. Review open and earlier unclassified items. Record a source discrepancy or close a case-linked item with a reason. | Correction and return reasons reached the same queue. Replaying closure preserved its original request and resolution. |
| Clinical supervisor | Use a current capacity task for the assigned service. Confirm capacity or return for clarification with a reason. | A returned request entered Reviews. A later confirmation for the same service and term kept the earlier response. The flow held an expired grant, a wrong service and a superseded campaign task. |
| Workforce evidence owner | Register the service, term, evidence reference, edition and SHA-256 digest for the case. | The edition was repeat-safe. A conflicting digest for the same edition was held. |
| Manager | Record a recommendation and reason against the registered evidence edition and current decision sequence. | The recommendation linked to the evidence registration for the case, service and term. |
| Delegate | Approve, decline or return the manager's current recommendation with a reason. | The fictional return on edition 1 went to workforce. A new recommendation and approval used edition 2 on the same case. Competing decisions could write only one next entry. |

The decision history records the actual grant, actor, previous decision, service, term and evidence fingerprint. Each decision stream belongs to one case, service and term. The two fictional evidence files match the digest on the registered and decided editions. The packet ends with the recorded decision. [Evidence edition 1](../../../.private/alm/v0.4.0.0/fictional/case-evidence/pack-1.json) · [Evidence edition 2](../../../.private/alm/v0.4.0.0/fictional/case-evidence/pack-2.json) · [Test log](../../../.private/alm/v0.4.0.0/fictional/tests.txt)

## Joined fictional handoff

The 30 November rehearsal ran the saved 0.5.0.1 flow against a fictional SharePoint target. Every accepted request used application `JMO-RIV-17`. The worker submitted one correction and a replay reused the same queue item. Workforce recorded the resolution while preserving the original submission. The supervisor returned the capacity task, then confirmed it after workforce supplied the clarification. [Fictional case receipts](../../../.private/conductor/forms_intake_20261126/staff-handoffs-20261130/joined-staff-handoffs.json)

The manager recommended on evidence edition 1. The delegate returned it to request the recorded capacity confirmation. Workforce registered edition 2 with the exact supervision event and closed the return. The manager recommended again. The flow refused a delegate approval using the superseded fingerprint. Approval of edition 2 preserved the prior recommendation, return reason, authority and both evidence editions. An independent read of the fixture verified one application, one capacity task and three resolved Reviews. [Qualification and evidence fingerprints](../../../.private/conductor/forms_intake_20261126/staff-handoffs-20261130/qualification.json)

## Proposed campaign operating agreement

The proposed decisions, timings and evidence fields are in draft 0.2 for campaign and workforce endorsement. The rows below describe the saved SharePoint workflow. The Dataverse 0.12.0.4 rehearsal also verified eligible consolidation after acknowledgement and admission of an exact authorised reopening revision. [Draft custodian agreement](campaign-custodian-agreement.md) · [Fictional qualification](../../../.private/conductor/forms_intake_20261126/staff-handoffs-20261130/qualification.json)

| Decision | Proposed procedure | Evidence required to close the step |
| --- | --- | --- |
| Acknowledge a held exception | Workforce records the scoped campaign source and discrepancy. The custodian signs for receipt of the exception in that facility and round. A disposition and expected next action follow. | Record exception, source ID, facility and round, actor, authority, reason, receipt and returned status. Agree the format and timing of any acknowledgement to the sending office. The fictional flow recorded one acknowledgement on a held identity review. |
| Resolve a late match | Workforce compares both source identities and histories. The custodian confirms the campaign association. Record the retained case and the related case, evidence edition and reason before updating any links. | Review the accepted identity scope and every downstream reference. Compare both inventories and retain a cross-reference to the earlier case. The fictional decision recorded both existing IDs and preserved both application records. |
| Authorise reopening | The custodian selects the withdrawn campaign record and its exact current revision. Specify a higher authorised revision with new evidence, destination scope and reason. Workforce verifies the proposed receiving workflow. | Record the authorising receipt and read back the new admitted revision when the reopening execution is approved. The fictional record authorised revision 3 against withdrawal 2. Publication remained withdrawn. |

These receipts document who may take the next step. The connected procedure still needs the approved authority, return channel, reactivation rule and migration or reversal method. A case decision or receipt does not authorise a notification, offer or change in appointment status.

## Direct SharePoint access

The developer pilot has a private site with known target Lists. Earlier direct checks established the site custodian's access and 24 signed-out denials. The latest roster search found zero approved ordinary JMO identities. The fixture verified command authority and replay behaviour. Direct ordinary-role permission tests remain pending. The Power Platform CLI read all 11 recruitment flows as Off in both developer and managed test on 30 November. [Direct role matrix](intake-qualification.md#direct-access-cases) · [Readback](../../../.private/conductor/forms_intake_20261126/staff-handoffs-20261130/qualification.json)

Once the exact development targets and principals are identified, use the qualified Microsoft 365 CLI workload. Confirm the selected account and tenant. Under an authorised owner identity, establish that each fictional test item exists. Under each role identity, inspect the intended interface and read the exact known item directly. Record the list and item IDs privately with the observed access and a positive control for any denied item. Verify scope and field visibility as well as the HTTP outcome. A filtered view helps navigation. The underlying permission decides what the identity can read. [SharePoint groups and permissions](https://support.microsoft.com/en-us/sharepoint/admin/understand-groups-and-permissions-on-a-sharepoint-site)

```sh
m365 spo listitem get --webUrl "$JMO_DEV_SITE" --listId "$JMO_LIST_ID" --id "$JMO_TEST_ITEM_ID"
```

| Test identity | Direct checks in the development target |
| --- | --- |
| Worker | Their own request opens. Another worker's request, raw applications and Reviews are denied. |
| Workforce | The assigned queue and its source case open. The resolved item retains its first request and disposition. |
| Supervisor | The assigned service capacity item opens with the case reference, term and next step. Another service's item, raw applicant answers and decision evidence are denied. |
| Manager and delegate | The assigned case and exact evidence edition open. An unrelated case and restricted grant history are denied. Confirm manager and delegate authority independently. |
| Campaign custodian | The authorised campaign exception and revision open. Local Forms evidence and unrelated facilities remain restricted. |
| Flow connection | Check read access to the exact bindings and grants and verify the explicitly scoped list operations in the connected rehearsal. |

When access expands, start with R02 through R07 on the intended packets. Record the exact identity, direct item read, allowed fields and denial controls. Use separate approved identities for manager and delegate. The saved SharePoint workflow uses HTTP actions for version-checked writes. Qualify their use on this exact flow before a connected operation. The separate selection-sheet pilot encountered a SharePoint HTTP action policy. [Conductor plan](plan.md)
