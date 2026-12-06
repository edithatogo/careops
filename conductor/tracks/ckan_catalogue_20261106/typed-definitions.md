# TD — suite-wide typed-definition companions

Parent: `ckan_catalogue_20261106`, coordinated with the standard-suite integration track and the registry RA0–RA4 packet. Catalogue owns discovery, not the original module schema or its operational data.

| Task | Evidence / exit | Status |
| --- | --- | --- |
| TD0 | Inventory 38 tracked CSVs; classify original files and identify owners and existing native design | Inventory reconciled against `54cd401a` in the commissioning worktree |
| TD1 | 18 shared typed descriptors, explicit provenance and unknown constraints, structural descriptor schema | Descriptors integrated locally. Owner review pending |
| TD2 | Reconcile exact CSV order/blob identities and RIMS native design; generate JSON/CSV/XLSX dictionaries without changing original consumers | Focused Python 3.15.1 checks passed and all 18 dictionaries regenerated locally |
| TD3 | Update agents/skills/CI; test drift, unknown constraints, denial of implicit deployment, catalogue separation | Focused checks passed locally. Official self-hosted Actions pending |
| TD4 | Review 11 provisional definitions with owners; separately assess reusable research producer schemas and optional gitlinks | Pending |
| TD5 | Approve native creation only after actual tenant reconciliation, authorisation and acceptance | Optional native qualification; not a source gate |

No scope change to Catalogue M1 or Registry RA1. Preserve the existing managed publication gates. No track may be marked complete or archived before evidence and owner acceptance. See `docs/clinical-data-catalogue/typed-definitions.md`.

## Workflow documentation

[Versioned workflow documents](../../../docs/clinical-data-catalogue/workflows/v1.0.0/README.md). Maintain the relevant standalone `.mmd` source and manifest with contract changes; qualify Mermaid rendering and semantic review separately from native flow acceptance.

[Typed-definition review wireframe](../../../docs/clinical-data-catalogue/wireframes/v1.0.0/10-typed-definition-review.wireframe.md) is a design document, not a new required runtime.
