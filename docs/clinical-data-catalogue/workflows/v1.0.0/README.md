# Registry, Catalogue and typed-definition workflows — v1.0.0

Standalone Mermaid source (`.mmd`), reviewed with the corresponding versioned contracts. These are **design and commissioning documents**, not Power Automate flow definitions, approvals or evidence of native implementation. They extend the existing Catalogue Conductor work packets; do not replace existing module-owned flow documentation or change M1 acceptance. Optional automation remains disabled until authorised; email remains Off. No real site IDs, data or secrets belong here.

The six-month RA4 cadence in the retained delivery-gates diagram is historical. The selected annual minor and three-yearly major cadence is recorded in the current [review-cycle track](../../../../conductor/tracks/clinical_registry_governance_20261207/index.md) and workflow 17 below; registry-specific obligations and urgent issues retain their own timing.

| Workflow | Conductor / rule scope |
| --- | --- |
| [Registry and catalogue authority map](01-portfolio-architecture.mmd) | RA0.4a, RA2.3, TD3 |
| [Declarative provisioning and manual import](02-json-xlsx-provisioning.mmd) | RA0.2-RA1.4, TD5 |
| [Schema drift, partial application and recovery](03-schema-reconciliation-recovery.mmd) | RA0.3, RA1.3, TD5 |
| [Registry discovery and participation verification](04-participation-verification.mmd) | RA2.1; REG-01, REG-02 |
| [Registry joining, expansion or withdrawal decision](05-joining-decision.mmd) | RA2.2, RA3; REG-03, REG-09 |
| [Registry owner periodic assurance review](06-periodic-assurance.mmd) | RA2.2, RA4; REG-04, REG-06 |
| [Clinical variation, safety escalation and remeasurement](07-variation-escalation.mmd) | RA2.2, RA3, RA4; REG-07, NSQHS 1.28 |
| [Optional review workflow, actions and governance reporting](08-review-actions-and-reporting.mmd) | RA3, RA4; NSQHS 1.08 and 1.09 |
| [Dataset and resource admission decision](09-catalogue-admission.mmd) | RA0.4a, RA2.3, TD3-4 |
| [Resource linkage, access, release and withdrawal](10-resource-lifecycle-access.mmd) | RA2.3, RA4; Catalogue M1 and optional M2-M3 |
| [CSV inventory and typed definition reconciliation](11-typed-definition-reconciliation.mmd) | TD0-TD4 |
| [JSON, XLSX and CSV companion generation](12-format-generation-and-validation.mmd) | TD1-TD3, RA0.4 |
| [CareOps source release and workflow documentation assurance](13-source-release-and-ci.mmd) | RA0.5, TD3; source qualification only |
| [Registry, catalogue and typed-definition delivery gates](14-conductor-delivery-gates.mmd) | RA0-RA4, TD0-TD5; existing Catalogue M1 preserved |
| [Snapshot, portable recovery and future provider migration](15-portable-export-and-recovery.mmd) | RA1.3, RA4; Catalogue M1 portability |
| [ARCR source comparison and refresh](16-arcr-source-refresh.mmd) | ARCR-01–10; source and native boundaries |
| [Annual minor and three-yearly major review](17-annual-major-registry-review.mmd) | GOV-01–08; email and recurrence off |

The [manifest](manifest.json) records the exact Mermaid files, content hashes, contract references and scope. On a material change, reconcile the authoritative contract first, update the relevant diagram and manifest together, and review semantic changes; do not overwrite historical accepted versions. Use the existing repository privacy and source inventory controls. Run the focused workflow-document checks on the pinned runtime. These checks verify source inventory, hashes, safe relative references and basic diagram structure; they are not a substitute for a qualified Mermaid renderer, semantic owner review or native flow tests. No new external runtime, package or CI dependency is required.

Related: [Registry assurance](../../../../conductor/tracks/ckan_catalogue_20261106/registry-assurance.md), [Typed definitions](../../../../conductor/tracks/ckan_catalogue_20261106/typed-definitions.md), [Catalogue admission](../../dataset-admission.md), [SharePoint bootstrap](../../../sharepoint-bootstrap.md).

For screen-level design, see the [WireMD wireframe index](../../wireframes/v1.0.0/README.md).
