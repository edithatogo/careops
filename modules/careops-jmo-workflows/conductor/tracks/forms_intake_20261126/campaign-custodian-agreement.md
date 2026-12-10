# Campaign custodian and JMO workforce agreement

**Draft 0.2 for owner review · 30 November 2026**

This draft covers the transfer of an authorised Queensland Health RMO and registrar campaign release to one facility’s JMO workforce team. The campaign office owns campaign applications, preferences and withdrawals. The facility owns local intake, workforce actions and its appointment decisions. Confirm the exact campaign, facility and round before any exchange. The separate intern recruitment pathway would need its own scope. All examples below are fictional. [Queensland Health campaign guide](https://www.careers.health.qld.gov.au/medical-careers/resident-medical-officer-rmo-and-registrar-campaign/how-to-apply)

## Parties and scope

| Party | Responsibility |
| --- | --- |
| Campaign custodian and nominated deputy | Confirm the issuer, authorised facility and round, approve each release scope, acknowledge discrepancies and decide campaign association or authorise a specific reopening. Keep the source decision and its authority. |
| Nominated campaign publisher | Publish each reviewed file through the restricted SharePoint library. The registered publisher must match the file author and editor. Arrange cover with the receiving owner if that identity changes. |
| JMO workforce lead and nominated deputy | Reconcile each release, own the local case and exception queue, assign a next owner and due date, and confirm the local disposition. Preserve the original Forms answers and staff decisions. |
| Identity steward | Verify a proposed Forms–campaign match using authorised identity evidence. Register the exact pair before first admission when possible. Review both case histories if a match arrives late. |
| Platform and records owners | Confirm the destination, publisher access and receipt route. Help recover uncertain writes. Record the applicable retention or hold decision and restrict access to source files and evidence. |

Before adopting the agreement, enter the named owners and deputies, decision authority, approved facility and round, file destination, receipt location and business calendar in the private operating record. Agree the escalation contact and times. Proposed pilot timings are acknowledgement by the next business day and a disposition or next update within two business days. A withdrawal affecting an imminent decision takes priority. Confirm those timings with both teams.

## Transfer and reconciliation

| Stage | Agreement |
| --- | --- |
| Publish | Release a new, version 1.0 file in the designated library. Use a stable batch ID for the same content. Record the release time, publisher, schema edition, count and fingerprint in the handoff record. Confirm the file and receiving account match the registered target. |
| Limit the payload | Send the issuer, campaign, facility, round, batch ID and expected application count. For each application send its stable ID, scoped worker reference, revision, current state where applicable, and complete permitted preference set. Preference records carry ID, service, term and supervision request. Include a Forms response ID and approval reference only for a steward-confirmed match. Keep identity documents, referee reports and raw Forms answers in their authorised systems. |
| Reconcile | For each expected application, record the case reference when known, revision, receipt and one outcome. Use accepted, replayed, stale, held or withdrawn as applicable. Include observed counts by outcome, an exception reference where needed and the next owner. Keep a partial release open until all keys are accounted for. Use the approved restricted receipt location. |
| Correct or withdraw | Publish a new file with a higher revision and a full replacement preference set for the affected application. A withdrawal explicitly supplies a withdrawn state and an empty set. Omitted records keep their current state. A withdrawal ends campaign-derived preferences and capacity work. Workforce checks any separately authorised Forms work before closing a local case. |

The package supports `jmo-initial/1` for unmatched revision-one releases. The versioned path uses `jmo-campaign/2` for matched intake, corrections and withdrawals. Edition 0.5.0.1 accepts 1–20 applications per file and up to five preferences per active application. The flow checks both the file version and count. An exact replay uses the existing receipt. A changed file under the same batch ID or conflicting content for the same application revision goes to reconciliation. [Release contract](../../../intake/contracts.py) · [Campaign revision procedure](campaign-revisions.md)

## Exception decisions

| Situation | Custodian action | Workforce closeout |
| --- | --- | --- |
| Held exception | Record an acknowledgement on the exact open exception. Include the campaign application or batch reference, facility, round, current revision, acknowledgement reference, reason and next review date. Use the case request when a case exists and the restricted reconciliation record for a rejected batch awaiting admission. The campaign custodian owns the next response. | Keep the exception open while the custodian investigates or schedules another review. Read back the completed disposition and affected records before closing the local work item. |
| Match before both sources are admitted | The steward reviews the source identifiers and registers a confirmed pair. The publisher supplies the matching approval reference. Refer uncertain identity, wrong scope or conflicting evidence to the steward. | Check the Forms and campaign receipts point to one Application and preserve both source histories. |
| Late match between two admitted cases | Acknowledge the discrepancy and review the exact pair and current source revisions. Record both case references, which case should carry future work, the evidence edition and fingerprint, the authority and reason. Record a disposition of keep separate or consolidate. Hold cases with unresolved eligibility, conflicting decisions, an offer or other open work for manual reconciliation. | Preserve both histories and verify the handling of every outstanding task. SharePoint 0.5.0.1 records the adjudication and both Application IDs. The Dataverse command can consolidate an eligible pair and redirect the related case after it verifies both current source revisions, both authorities and the acknowledged review. |
| Reopen after withdrawal | Record authority for the exact current withdrawn revision and a specific higher revision. Include the reason, destination scope and evidence edition. Hold stale or differently scoped requests for review. | Record the authority receipt before publication. SharePoint 0.5.0.1 holds a later active file for the withdrawn identity. The Dataverse command keeps the source withdrawn until it admits the publisher's exact authorised higher revision. Workforce then verifies the new revision and its receipt. |

Limit each receipt to the information the receiving role needs. Publish a reduced view where the original exception contains local Forms answers or staff comments. Record custody, access and correction requests using the agreed Queensland Health channels. The privacy and records owners confirm collection and use, correction access, retention class and holds for this transfer. [Queensland Privacy Principles](https://www.oic.qld.gov.au/government/privacy/queensland-privacy-principles)

## Worked fictional examples

| Exercise | Evidence from the rehearsal |
| --- | --- |
| Forms response 17 and campaign application `app-104` have a registered pair. | Both arrival orders resolved to one local Application. In the Forms-first run the case reference was `JMO-RIV-17`. |
| Campaign application `app-104` and a Forms application already have distinct case records in a separate scenario. | The custodian acknowledged the held exception once, then recorded the reviewed link and related case with its authority. Both application records remained in the case store. |
| The campaign withdraws revision 2 in the reopening scenario. The custodian authorises revision 3. | Case history recorded the authorising receipt for revision 3. The active revision 3 file remained held and the campaign projection remained withdrawn at revision 2. |
| The Dataverse rehearsal consolidates an eligible pair and separately reopens a withdrawn campaign record. | An acknowledged late match retained both histories and one active case and supervision task. The reopening guard held mismatched revisions and admitted the exact authorised release when the publisher supplied it. [Fictional qualification](../../../.private/conductor/forms_intake_20261126/staff-handoffs-20261130/qualification.json) |

For adoption, the campaign custodian and the JMO workforce lead confirm the authority for each decision, the private receipt destination and the escalation times. Record the accepted edition, responsible people and effective date in the private operating record. Ordinary-role access and the staff-facing walkthrough belong to the connected pilot with approved participants. [Fictional walkthrough](persona-walkthrough.md) · [Qualification evidence](intake-qualification.md)
