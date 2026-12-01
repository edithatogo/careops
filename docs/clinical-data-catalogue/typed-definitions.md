# Typed data definitions and CSV compatibility

**Scope:** suite-wide source conventions, not a new data platform or a requirement to catalogue every asset. Source revision `82b8ec04ae32d36153d770a11d93c9794895dab3`.

## Authority and format

Keep the existing source-owner contract authoritative. For new data definitions prefer versioned typed JSON plus a structural JSON Schema. Generate XLSX field dictionaries and, where necessary, typed Excel tables for manual initial import. CSV remains a compatibility/interchange format. A native SharePoint physical manifest and generated Microsoft Site Script are a separate deployment boundary; neither a CSV heading nor an Excel workbook establishes native IDs, choices, required/unique/index settings, permissions or date/time handling. Do not silently infer any such settings.

Each definition declares its ID, version, owner, source path and blob SHA, source revision, record grain, type status, logical and native type where known, choices, defaults, required/unique/indexed flags, units, format and description. JSON `null` and blank dictionary cells mean **not declared/not confirmed**, not false, empty or unrestricted. `declared-native-design` means the existing RIMS JSON design provides the type; native tenant readback is still outstanding. `proposed-review-required` means logical types are suggested for owner review, with native types unset. Preserve exact identifier strings, leading zeroes, raw headings, date precision, timezone offsets, range text, lexical booleans and source-owned fixture bytes. Do not coerce historic data to satisfy a proposed schema.

The initial inventory contains 38 tracked CSVs: 24 source/configuration/template/fixture paths represented by 18 definitions; 14 dated research outputs retained and referred for producer-level schema review. Generated/private/native files and optional gitlinks are outside this inventory. Six PPG Autofill fixture files share one definition; keep their original hash-bound files unchanged. No bulk conversion of research results or automatic data admission.

## Reconciliation and output

`portfolio/typed-definition-inventory.v1.json` records the decision for every inspected CSV. `portfolio/typed-definitions/` holds the companion JSON descriptors; `portfolio/typed-definition.schema.v1.json` describes their structural contract. The original RIMS `lists.recreation.json` remains authoritative; companion declarations must be verified against it and all relevant CSV headings and source hashes. Unclassified added/removed tracked CSVs or changed source blobs must fail the reconciliation until the owner reviews and updates the relevant declaration. No auto-rewrite. Source checks must use the exact repository-pinned runtime. From the repo root in the verified environment:

```bash
python portfolio-scripts/typed_definitions.py
python portfolio-scripts/typed_definitions.py --output .local/typed-dictionaries-001
python -m unittest discover -s portfolio-scripts/checks -p test_typed_definitions.py -v
```

Output contains `.definition.json`, `.definition.csv` and `.definition.xlsx` field dictionaries; no business rows, no deployment, no access grants. Do not commit generated binaries, confidential inputs or native outputs. The separately supplied human-readable workbook package is a review artifact; it does not prove the pinned generator ran.

## Catalogue boundary

A definition can describe a source-only asset. Catalogue admission is independently reviewed under `catalogue-admission-policy.v1.json`. The producer owns the source and schema; catalogue references the approved data product, permitted metadata and source-qualified resource. Prefer one coherent dataset or product with resources and lineage, not a separate catalogue entry for every CSV, schema version, table or intermediate. No change to Catalogue M1 or the independent registry participation vertical slice.

## Acceptance and migration

1. Reconcile actual checkout and all source hashes; do not change existing data files, contracts or consumers merely to generate companions.
2. Review provisional types with module owners; fill verified constraints only. Derive further export schemas and fixtures where the producer needs them.
3. Compare source-derived JSON, XLSX and CSV dictionaries by exact field order, type, choice sets and unknown states. Use literal-safe cells and do not treat XLSX display formats as native types.
4. Run exact-runtime focused and applicable full source/security checks and managed pre-push gate. CI runs read-only; no tenant write, email or production export.
5. For selected native lists, reconcile actual tenant readback and qualify the existing provisioning route separately. No automatic migrations, field-ID changes or approval delegation.

## Workflow documentation

[Typed-definition generation and validation workflows (Mermaid)](workflows/v1.0.0/README.md). Maintain the relevant standalone `.mmd` source and manifest with contract changes; qualify Mermaid rendering and semantic review separately from native flow acceptance.

## UI design and commissioning

[Versioned WireMD wireframes](wireframes/v1.0.0/README.md); [manual SharePoint commissioning](sharepoint-commissioning.md). Design-only; native rendering, permissions and owner acceptance remain separate.
