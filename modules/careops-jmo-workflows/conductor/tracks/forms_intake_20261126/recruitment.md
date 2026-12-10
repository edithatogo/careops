# JMO recruitment templates and release 0.5.0.1

Applicants enter a local application through Microsoft Forms. The authorised statewide campaign supplies its own applications, preferences and revisions. Workforce staff, managers, delegates and authorised workers use SharePoint requests against the same case reference. Version 0.5.0.1 contains the 11 cloud flows. A later developer pilot adds two Canvas entry points. [Canvas pilot](canvas-pilot.md) All nine source templates now have a JMO implementation. [Fictional case results](../../../.private/alm/v0.5.0.1/fictional/readback.json) · [Managed solution](../../../.private/alm/v0.5.0.1/JMORecruitmentBootstrap_0_5_0_1_managed.zip)

The source archive has an individual native Power Platform ZIP for each of the nine originals, alongside its saved definition and summary. The archive copies have separate workflow IDs in development. Each exported definition was compared with the corresponding gallery capture. [Originals and JMO definitions](../../../.private/alm/original-template-exports-20261127/README.md)

## What each template contributes

| Original template | JMO workflow and evidence |
| --- | --- |
| 01 External letter of offer | Workforce prepares a permanent, temporary or casual offer after a signed checklist and a delegate approval for the registered evidence edition. The worker’s acceptance or decline follows the recorded delivery. |
| 02 Director checklist | The assigned director can sign or return the checklist. An accepted offer opens separate contract, orientation, clinical access and receiving-manager handoffs. Each completion identifies the person, authority and evidence. |
| 03 Application kit | Workforce can refer eligibility or clear it and create one case folder. Submission advice, campaign or alternative-route guidance, an application kit, a pre-interview kit and a general case update have distinct purposes. The two kits carry their own due dates. |
| 04 Cohort allocation | The worker records two preferences. An allocated term needs an accepted offer, an available accredited slot and current supervisor capacity. A unique reservation protects a contested slot. Workforce can replan the losing claim. A waitlist acknowledgement records interest without consuming capacity. |
| 05 Interview invitation | The candidate invitation records Brisbane start and end, mode and duration. Each panel invitation must match that occurrence. Questions use a separate release time. The fictional online and in-person cases used the source diagram’s 35 and 45 minutes. Production durations belong to the approved local material. |
| 06 Conflict of interest | Each appointed panel member receives an individual declaration. The named member records a clearance or disclosure with evidence. The manager records management or recusal and its basis. |
| 07 First referee request | Workforce can request and reconcile two references independently. The second route checks both protected addresses. Recording a received reference requires a separate evidence edition. |
| 08 Employment request | A Forms replay resolves to the original application. Changed answers enter the workforce queue. An authorised Forms–campaign match shares one application. Campaign corrections and withdrawals preserve their source history. |
| 09 Interview outcome | Progression and non-progression require the corresponding delegate decision. A delayed outcome has a release time. An uncertain delivery enters workforce review and the operator records the recovered receipt against the same packet. |

The two purpose-built flows handle campaign handoff and casework. Casework includes worker corrections, supervisor capacity, custodian dispositions and manager recommendations and delegate decisions. [Case handoffs](case-handoffs.md) · [Campaign revisions](campaign-revisions.md)

## How the diagram informed the changes

The task crosswalk accounts for every one of the 34 tasks in the four nursing BPMN views. It identifies the owner and JMO disposition for each task. Nurse-manager entry routes through assisted intake. Its role permissions still need a walkthrough. Jobs-board correspondence becomes approved campaign guidance. Nursing uniform and TrendCare steps stay in the historical model. Medical education and clinical systems owners select orientation and access requirements for the actual assignment. HR retains contract dates and workload. [Source diagram and historical BPMN](../../../.private/process-models/v0.1.0/README.md) · [Task-by-task crosswalk](../../../.private/conductor/forms_intake_20261126/recruitment-0.5.0.0/process-crosswalk.json)

The recruitment packet model follows one delivery from preview to reconciliation. Each authorised request reads its original SharePoint author, current case grant, evidence edition and previous event. Claiming a packet checks its material and recipient again. An operator records independently observed delivery or completion in the owning system. A failed or disputed delivery enters the workforce queue. [JMO packet BPMN 2.0](recruitment-packets.bpmn)

## Release evidence

Power Platform CLI imported edition 0.5.0.0 into the existing developer environment and exported it from Dataverse. The managed test environment received that baseline and then the 0.5.0.1 managed update. Both environments returned the same 11 workflow IDs as Draft. The native managed and unmanaged exports match the rehearsed definitions, connection references and environment-variable definitions. The earlier managed ZIP is retained for recovery. A forward repair would preserve production data and use a higher solution version. [Native release receipt](../../../.private/conductor/forms_intake_20261126/recruitment-0.5.0.0/native-qualification.json) · [Power Automate import behaviour](https://learn.microsoft.com/en-us/power-automate/import-flow-solution)

Sixty tests passed on fictional data using the definitions read from the solution ZIP. Twenty saved case databases were reopened to check IDs, evidence links and final state. The duplicate Forms response returned application 2 twice. The confirmed campaign match resolved to one application in both arrival orders. The occupied placement entered the workforce queue and the worker accepted another slot. [Fictional readback](../../../.private/alm/v0.5.0.1/fictional/readback.json)

The two runtime connector references are Microsoft Forms and SharePoint, both Standard. Dataverse carries solution metadata. Seventeen unfilled environment variables identify the target form, profile, site and SharePoint resources. Case grants belong in the protected target list. The Australian Power Apps Checker returned zero findings. The deployment-pipelines API was absent from the developer environment queried. The qualified promotion route for this edition is PAC export, verification and managed import. [Deployment template](../../../.private/alm/v0.5.0.1/deployment-settings.template.json) · [Licensing assessment](platform-and-licensing.md) · [PAC solution CLI](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution)

## Operational qualification

| Who owns the next step | Evidence needed |
| --- | --- |
| Workforce, workers, panel, supervisors, managers and delegates | Exercise the intended SharePoint form and direct item links as each role. Distinguish permission to submit a request from permission to see other people’s applications, evidence or queue items. Measure staff touches and waiting time with the same case mix. |
| Campaign custodian and workforce | Agree who acknowledges exceptions and decides late matches and reopening. Preserve both case histories when a late match needs a decision. Record the authority and the resulting disposition. |
| HR, medical education and clinical systems owners | Approve local templates, recipients, due dates, slot capacities and placement rules. Reconcile declined or released reservations with the authoritative roster before offering that capacity again. Confirm signature and completion in the owning systems. |
| Site and document owners | Test maintained Word templates in SharePoint structured document generation, including optional sections, access to the output, human edits and recovery. Word Online (Business) and provider signature services have separate licence and configuration requirements. [SharePoint structured documents](https://learn.microsoft.com/en-us/sharepoint/ai-in-sharepoint-structured-document-generation) |
| Medical education and registration team | Run reports, supervisor performance reviews and intern or IMG Ahpra form preparation use the assignment reference in the next design. Programme-specific requirements, signing roles and regulator submissions require a reviewed edition. [Rotations and registration](../../rotations-and-registration.md) |

The environments hold inactive, unbound building blocks. Connected trigger behaviour, direct list permissions, role walkthroughs and the campaign operating agreement remain open. [SharePoint provisioning contract](../../../.private/alm/v0.5.0.1/sharepoint-contract.json) · [Conductor plan](plan.md)
