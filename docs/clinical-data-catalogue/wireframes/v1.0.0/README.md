# WireMD UI wireframes — v1.0.0

Version-controlled Markdown wireframes for the registry, catalogue and typed-definition extension. WireMD extended Markdown is used for the visual layout. These files are design-only and not native screenshots, runtime applications or deployment evidence. See https://wiremd.dev/ for renderer documentation. No renderer is added as a mandatory dependency; its exact version and rendered output require separate qualification.

| Screen | Conductor scope | Related workflow |
| --- | --- | --- |
| [Clinical Registry Register](01-registry-home.wireframe.md) | RA1.4 / RA2 | [01-portfolio-architecture](../../workflows/v1.0.0/01-portfolio-architecture.mmd) |
| [Register a participation relationship](02-create-participation.wireframe.md) | RA1.4 | [04-participation-verification](../../workflows/v1.0.0/04-participation-verification.mmd) |
| [Participation evidence review](03-participation-verification.wireframe.md) | RA2.1 | [04-participation-verification](../../workflows/v1.0.0/04-participation-verification.mmd) |
| [Registry joining pipeline](04-joining-pipeline.wireframe.md) | RA2.2 / RA3 | [05-joining-decision](../../workflows/v1.0.0/05-joining-decision.mmd) |
| [Periodic registry assurance review](05-periodic-assurance.wireframe.md) | RA2.2 / RA4 | [06-periodic-assurance](../../workflows/v1.0.0/06-periodic-assurance.mmd) |
| [Variation and improvement follow-up](06-variation-triage.wireframe.md) | RA2.2 / RA3 / RA4 | [07-variation-escalation](../../workflows/v1.0.0/07-variation-escalation.mmd) |
| [CareOps Catalogue discovery](07-catalogue-discovery.wireframe.md) | Catalogue M1 / optional RA2.3 | [01-portfolio-architecture](../../workflows/v1.0.0/01-portfolio-architecture.mmd) |
| [Dataset detail and resource discovery](08-catalogue-dataset.wireframe.md) | Catalogue M1 / optional M2 | [09-catalogue-admission](../../workflows/v1.0.0/09-catalogue-admission.mmd) |
| [Catalogue admission stewardship](09-catalogue-admission.wireframe.md) | Optional RA2.3 / Catalogue M2 | [09-catalogue-admission](../../workflows/v1.0.0/09-catalogue-admission.mmd) |
| [Typed definition and field dictionary review](10-typed-definition-review.wireframe.md) | TD1–TD4 | [11-typed-definition-reconciliation](../../workflows/v1.0.0/11-typed-definition-reconciliation.mmd) |
| [SharePoint commissioning checklist](11-commissioning.wireframe.md) | RA1.1–RA1.4 | [02-json-xlsx-provisioning](../../workflows/v1.0.0/02-json-xlsx-provisioning.mmd) |

Registry home and grouped forms map to native List views and fields. Dashboard cards, action buttons, catalogue landing and stewardship screens are later capabilities or navigation concepts, not claims that native Lists implements all controls. The commissioning screen and typed-definition screen are operator documentation concepts. No bespoke SPFx or Power App is required to commission the first List.

Review with a qualified WireMD renderer and the site owner before claiming a rendering or usability pass. Update the authoritative contract, workflow references, manifest and screen together. Keep all actual tenant bindings and acceptance evidence outside Git.
