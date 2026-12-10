# Technology stack

## Dataverse solution candidates

The 0.11.0.0 candidate uses one model-driven app, Dataverse tables, roles, column security and charts, and three custom API commands implemented by a synchronous sandbox plug-in. Alternate keys and row versions protect replay and concurrent writes. Power Platform CLI packages, verifies and promotes the solution. Node, the .NET CLI and repo-local Python support local builds and tests. The model-driven app requires an appropriate Power Apps entitlement. [Dataverse delivery and verification](tracks/forms_intake_20261126/dataverse-delivery.md)

## Recruitment automation

Power Automate definitions and Dataverse solution metadata are the starting material. The initial unmanaged package was built and unpacked with Microsoft Power Platform CLI 2.13.1. It retains the existing publisher and workflow identities. Its unassigned connection settings record six connector types. Future target site, form, template and recipient configuration belongs with the target environment. [Initial ALM release](../.private/alm/v0.1.0.0/README.md) · [Microsoft Power Platform CLI](https://learn.microsoft.com/power-platform/developer/cli/reference/solution#pac-solution-pack)

## Process source and validation

BPMN 2.0 XML with Diagram Interchange carries the as-documented and proposed models. SVG previews are derived from the BPMN layout. Validate the XML using the OMG BPMN schemas and trace the model nodes back to the source. [Process models](../.private/process-models/v0.1.0/README.md) · [OMG BPMN 2.0](https://www.omg.org/spec/BPMN/2.0.2)

## Forms and SharePoint pilot stack

Version 0.5.0.1 uses Forms and SharePoint triggers, Standard SharePoint actions, connection references and solution environment variables. Typed SharePoint requests feed the shared exception list and the evidence and decision history. The target SharePoint lists hold the facility's application queue and enforce a unique intake key. Version the form-question map, list schema and campaign handoff contract alongside the solution. The target form, lists, access groups and approved campaign delivery route need their own provisioning and verification. [Platform and licensing review](tracks/forms_intake_20261126/platform-and-licensing.md)

Version 0.6.0.0 adds a Canvas local intake rehearsal and a staff case request form. Each app uses one Standard SharePoint list and the solution defines typed data-source variables for the pilot site and lists. The Forms intake contract remains available. The two Canvas forms are stored with the developer solution and both export variants. [Canvas pilot](tracks/forms_intake_20261126/canvas-pilot.md)

## Local fictional verification

Use the repository-local Python 3.15.1 interpreter and SQLite unique indexes for the fictional SharePoint connector. Exercise the actions and expressions read from the PAC-packed solution. The packaged actions use Microsoft Forms and SharePoint connectors. [Rehearsal and native release](tracks/forms_intake_20261126/recruitment.md)

## Repository and verification

Git tracks project context. The local private working area holds the captured workflows, recruitment files and build evidence. Use Power Platform CLI for package checks and focused local validation for model changes. For Python work, qualify the repo-local Python 3.15 interpreter at the current required patch, presently 3.15.1.
