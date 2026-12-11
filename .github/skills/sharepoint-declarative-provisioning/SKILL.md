---
name: sharepoint-declarative-provisioning
description: Define, validate and commission reusable native SharePoint schemas with versioned JSON, generated Microsoft Site Scripts and typed Excel import fixtures; no tenant writes by default.
---

# SharePoint declarative provisioning

Use this skill for new Lists, Libraries, shared columns, views, site templates and migration preparation.

1. Identify the existing owner/module, supported native deployment route, classification and current field IDs. Read the selected module manifest and `docs/sharepoint-bootstrap.md`. Do not create a duplicate register or alter existing field identities.
2. Define the organisation-neutral domain contract and physical typed JSON manifest. Keep site bindings, operational data, private receipts and generated workbook binaries outside Git. Stable domain UUIDs and physical GUIDs are different. Use explicit types, defaults, choices, required/unique/index settings and authoritative ownership.
3. Use the existing `portfolio-scripts/standard_bootstrap.py` adapter, parsed JSON and supported Site Script verbs. Do not hand-edit generated scripts as a competing authority or invent connector actions. Preserve built-ins and unselected resources; fail on conflicts against actual readback.
4. Generate a typed XLSX table for manual Lists creation where useful, CSV/JSON for interchange, and a field dictionary. XLSX types aid inference; native SharePoint field IDs, required/unique settings, choices, permissions, indexes and views must be independently verified. An uploaded workbook may be retained in Site Assets. Never import confidential fixtures or assume an import recreates the JSON schema.
5. Use exact pinned repo-local Python, deterministic synthetic tests, safe literal text, read-only CI and the existing privacy gates. Review source, not generated operational data. No premium connector or Dataverse dependency for the core.
6. Commission only with separately approved native access. Excel-created schemas can have different GUIDs: reconcile via explicit adapter/migration, not an automatic overlay. Validate denied access, dates/timezone, field IDs, reapply, duplicate handling, versioning and rollback. A successful source test is not live qualification.
7. Maintain source/tenant/pilot/operating-effectiveness evidence separately; preserve human approval and no-email policy. Use existing authorities for decisions, risk and escalation.

For dataset-producing modules, apply `portfolio/catalogue-admission-policy.v1.json`: review independent discovery value, source owner and approved metadata audience; reference by default, retain operational rows at source, and do not make Catalogue a mandatory runtime dependency.

For CSV definitions, first reconcile the existing producer contract and classify original CSVs. Maintain versioned JSON descriptors plus generated XLSX/CSV field dictionaries. Preserve original CSV consumers and fixture hashes. Mark inferred logical types provisional and native types/constraints unknown until evidenced; no auto-deployment or automatic catalogue admission. Use `portfolio-scripts/typed_definitions.py` for the admitted definition inventory.

## Workflow documentation

[Versioned workflow documents](../../../docs/clinical-data-catalogue/workflows/v1.0.0/README.md). Maintain the relevant standalone `.mmd` source and manifest with contract changes; qualify Mermaid rendering and semantic review separately from native flow acceptance.

## UX documentation

Maintain versioned `.wireframe.md` sources in WireMD syntax, map them to authoritative fields and Mermaid workflow documents, and distinguish native MVP from optional UX. Require reviewed renderer output and site-owner usability acceptance before claiming native parity. Use the offline source inventory checks; no new runtime dependency by default. See `docs/clinical-data-catalogue/wireframes/v1.0.0/README.md`.
