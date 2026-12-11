# Registry assurance vertical slice (RA0–RA4)

**Near-term reconciliation — 7 December 2026:** A separately commissioned initial one-List pilot has native readback; the generic v1 source manifest below is not a byte-for-byte representation of its later schema. Reconcile the added source fields and optional site-level service before reprovisioning. The [annual/three-yearly review track](../clinical_registry_governance_20261207/index.md) and [ARCR refresh track](../clinical_registry_arcr_refresh_20261207/index.md) extend this packet without changing Catalogue M1 or converting earlier fictional PPG milestones into operational acceptance. Assigning a local owner is not a prerequisite for source inspection, schema reconciliation or local flow preparation.

**Parent:** `ckan_catalogue_20261106`; not a standalone module/repository. A one-List extension independently selectable for initial commissioning. Does not change the existing Catalogue M1 exit, module topology, native authority or approval status. Source changes and generated fictional material alone cannot close operational milestones.

| Task | Action and completion evidence | Status / dependency |
| --- | --- | --- |
| RA0.1 | Reconcile existing schema, compiler, source inventory, tracks and private boundaries | Reconciled in the commissioning worktree against `54cd401a`, including the CSP registry architecture |
| RA0.2 | Versioned domain/physical contract and synthetic fixture | Integrated in the commissioning worktree |
| RA0.3 | Extend existing compiler with separate selectable adapter; preserve baseline | Focused Python 3.15.1 checks passed and the Site Script regenerated locally |
| RA0.4 | Typed named-table Excel export and literal-safe CSV/JSON; update agents, skills, workflow and docs | Focused Python 3.15.1 checks passed and the fictional exports regenerated locally |
| RA0.4a | Reconcile Catalogue admission boundary, source-owned records, producer eligibility and optional DatasetID semantics | Policy candidate prepared; review and native permission qualification pending |
| RA0.5 | Exact-runtime checks, managed pre-push gate and reviewed PR | Protected-main and bound PR routes rehearsed locally. Qualify current required checks on local runners; a required platform without a qualified local runner remains open. Official current-head receipts and PR review pending. |
| RA1.1 | Read the proposed test site's permissions and schema with its owner | Existing fictional registry and episode Lists were read; a later separate one-List pilot also has private schema and item readback. Read-only episode reconciliation preserves the predecessor chain. Further native qualification retains the existing List owner. |
| RA1.2 | Qualify JSON and XLSX as alternative creation routes in separate empty scopes | Pending RA1.1 |
| RA1.3 | Verify native field IDs, types, choices, defaults, required, unique/index, UTC handling, edit/deny, no-op reapply, restore and rollback | Pending RA1.2 |
| RA1.4 | Accept native form/views, steward cross-field validation, privacy and support | Pending RA1.3 |
| RA2.1 | Seed approved private candidate inventory; confirm participation from evidence and clinical owners | Pending RA1.4 |
| RA2.2 | Establish capture, reporting, variation, governance, review and joining pipeline | Pending RA2.1 |
| RA2.3 | Apply steward-assisted admission policy to external registry descriptions and independently useful local data products; review metadata access separately | Optional; does not block RA1 or mirror participation rows |
| RA3 | Add Teams, selected standard workflow, Decisions/Approve links and dashboard only when useful; email remains off | Pending RA2, separate owner consent |
| RA4 | Annual minor review and three-yearly major review; measure outcomes and burden | Review-cycle preparation is tracked separately; registry-specific obligations and urgent issues retain their own timing |

Earlier elapsed estimates for RA1–RA3 are historical rather than commitments. RA4 follows the selected annual minor and three-yearly major cycle. Source preparation is not operational deployment.

See [implementation and acceptance guide](../../../docs/clinical-data-catalogue/registry-participation.md), [domain contract](../../../portfolio/registry-participation.contract.v1.json) and [physical manifest](../../../portfolio/registry-participation.sharepoint.v1.json). Maintain this packet in the existing parent Conductor system, reconciling evidence after each gate; do not archive before acceptance.

See also [cross-module catalogue admission boundary](../../../docs/clinical-data-catalogue/dataset-admission.md) and its [machine-readable policy](../../../portfolio/catalogue-admission-policy.v1.json).

The related [TD typed-definition companion packet](typed-definitions.md) establishes the suite-wide definition convention; it does not block the independent registry List commissioning or change the RA0–RA4 acceptance.

## Workflow documentation

[Versioned workflow documents](../../../docs/clinical-data-catalogue/workflows/v1.0.0/README.md). Maintain the relevant standalone `.mmd` source and manifest with contract changes; qualify Mermaid rendering and semantic review separately from native flow acceptance.

## Wireframes and commissioning handoff

- RA0.4b: maintain versioned WireMD `.wireframe.md` documents, manifest, workflow/field references and structural checks. All 11 wireframes and 15 Mermaid diagrams rendered locally. Owner review remains pending.
- RA1.1–RA1.4: follow the [site-owner commissioning checklist](../../../docs/clinical-data-catalogue/sharepoint-commissioning.md). The earlier episode rehearsal was fictional; the later separate one-List pilot has private native receipts but does not by itself complete episode or role acceptance.
- [Wireframe index](../../../docs/clinical-data-catalogue/wireframes/v1.0.0/README.md). Preserve the native List MVP and separate optional UX layers.
