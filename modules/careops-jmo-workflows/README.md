# JMO Workflows

The Junior Medical Officer (JMO) recruitment project aims to reduce repeated entry for workforce staff and give managers and delegates a clear path from recommendation to decision. The first Conductor track covers repeat-safe Forms intake, configurable SharePoint targets and an authorised statewide campaign handoff. [Conductor](conductor/index.md) · [Skills](conductor/skills.md) · [First track and MVP review](conductor/tracks/forms_intake_20261126/index.md)

`JMORecruitmentBootstrap` version 0.12.0.4 is installed in developer. The fictional single-operator pilot used PAC to verify Forms replay, campaign matching, corrections and withdrawal against one application. The release passed 79 local scenarios. [Pilot evidence and deferred rollout](conductor/tracks/forms_intake_20261126/dataverse-delivery.md#pac-only-fictional-pilot)

The 0.5.0.1 pilot adapted all nine original templates. It used Microsoft Forms for local applications and SharePoint for staff requests. The last native read recorded all 11 cloud flows Off in developer and managed test. [Workflow catalogue and release](conductor/tracks/forms_intake_20261126/recruitment.md)

The 0.6.0.0 developer pilot adds two Canvas forms connected to dedicated lists on the existing private Clinical Hub site. Direct checks verified the site custodian and anonymous access controls. Studio consent and ordinary-role checks are pending. [Private SharePoint pilot and Canvas forms](conductor/tracks/forms_intake_20261126/canvas-pilot.md)

The selection-sheet pilot reads the named table in the team's existing Excel workbook. The versioned Microsoft List holds follow-up assignments and receipts. A create-only rehearsal created 257 fictional cases and preserved a saved receipt on refresh. The installed developer flow is Off with fictional Preview settings. Conditional updates await SharePoint policy permission and a native rehearsal. [Pilot guide](selection_sheet/README.md) · [Private walkthrough](.private/alm/selection-sheet-pilot/2026-11-30/native-closure/JMO%20selection-sheet%20pilot%20walkthrough.pdf) · [Acceptance checks](conductor/tracks/forms_intake_20261126/plan.md#selection-sheet-follow-up-pilot)

The original-template bundle contains nine individually exported Power Platform ZIPs, their saved definitions and summaries. [Original flow exports](.private/alm/original-template-exports-20261127/README.md)

The local catalogue links the Power Automate flows, solution ZIPs and recruitment sources. The inventory records provenance, dates and SHA-256 fingerprints. [Catalogue](.private/CATALOGUE.md) · [File inventory](.private/catalogue.json)

The catalogue and Queensland Health files live in the Git-ignored private directory of this checkout.

Project-owned code is licensed under Apache-2.0. [Licence](LICENSE)
