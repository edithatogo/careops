# Virtual clinical registry — reference design and contracts

**Status:** proposed architecture / decision record, 13 November 2026. No clinical integration, tenant deployment, consent waiver, HREC authorisation or research access is implied.

## Architecture decision

**Reuse the current data backbone**: Rhapsody → Databricks → MSSQL warehouse. Databricks remains the primary integration/transformation and data-quality plane; existing MSSQL reporting remains intact. Publish only authorised, curated Delta/SQL data products to Fabric/OneLake, with **Databricks Unity Catalog mirroring and OneLake shortcuts preferred only if compatible and approved**. Direct Databricks SQL/MSSQL consumption or selective mirroring is a tested fallback, not simultaneous uncontrolled replication.

Mermaid source:

```mermaid
flowchart TB
  Clinical["Clinical systems"] --> Rhap["Rhapsody — existing interfaces"]
  Rhap --> DB["Databricks — existing transformations, quality, lineage"]
  DB --> SQL["MSSQL DWH — retained operational consumers"]
  RED["Standalone REDCap / existing registry sources"] -. "approved bounded ingest" .-> DB
  Def["Git: registry-as-code definitions, tests, bundles"] --> DB
  DB --> Product["Approved curated registry data products"]
  Product --> Federation{"Approved Fabric integration route"}
  Federation -->|Unity Catalog mirror + shortcuts, where supported| OneLake["OneLake / Fabric"]
  Federation -->|Read-only direct SQL alternative| Cons["Governed semantic/SQL consumption"]
  SQL -.->|approved SQL view alternative| Cons
  OneLake --> Cons
  Cons --> Care["Identifiable care-management model"]
  Cons --> QA["Aggregate / purpose-limited research model"]
  Care --> Reports["Power BI / paginated / authorised Excel"]
  QA --> Reports
  Catalogue["Existing CareOps catalogue: metadata and links only"] -.-> Product
```

The logical Bronze/Silver/Gold medallion stages can remain in Databricks. Fabric does not require duplicate raw ingestion or a new warehouse. Fabric Gold consumption is an *authorised presentation boundary*, not automatic anonymisation. Any direct-care identity resolution must remain in a restricted clinical plane; DDM is cosmetic/inference-vulnerable and not the security perimeter.

## Platform responsibility and ownership

| Component | Owner role / contract |
| --- | --- |
| Rhapsody | Existing clinical messaging/interface ownership, source event identity and ingestion time; no registry-specific fork of live feeds. |
| Databricks | Existing transformation and validation authority; publish versioned, stewarded, purpose-limited clinical tables/views. |
| MSSQL DWH | Keep existing operational reporting and data contracts unchanged unless explicitly versioned/migrated. |
| Existing REDCap/state/national registries | Retain standalone collection, custodianship, consent, approved purpose and external sharing constraints. |
| Fabric / OneLake | Read-only authorised consumption/federation, separately enforced permissions, semantic model refresh and access audit. |
| SharePoint CareOps catalogue | Reference-only inventory; links to existing custodians, permitted uses, documents and data product versions. Not a clinical data store or an approval engine. |
| GitHub | Public synthetic code, definitions, declarative pipeline configuration and verification evidence **without patient data or private tenant configuration**. |

## Versioned contracts (initial proposal)

1. **RegistryDefinition v1** — registry ID and owner; clinical purpose; version; inclusion/exclusion predicates; coding systems and their versions; time windows; derived fields; validation plan; links to existing data-use approvals. Explicitly distinguish screening logic from clinically adjudicated truth.
2. **SourceDataProduct v1** — source system/qualified table; steward; grain and keys; field meanings; classification; authorised purpose; source/version/watermark; expected freshness; allowed linkage paths.
3. **TransformationRun v1** — `git_commit`, bundle/pipeline identifier, registry definition version, input source snapshot/Delta version, executed-at, rule version, output version, counts, missingness, drift metrics, validation result. Do not assume Delta time travel provides indefinite archival retention.
4. **ConsumptionPolicy v1** — clinical/research purpose, role/group, allowed rows and columns, permitted identification/re-identification, extraction formats, expiry, audit requirements, authorising custodian/decision reference. Do **not** encode individual credentials or approvals in public Git.
5. **RegistryIntegration v1** — whether registry is catalogued/described/connected/analysed; upstream owner; connection type; read-only contract; permitted consumers; explicit link to existing authorisation; offboarding route.

## Source, fork and release lifecycle

```mermaid
flowchart LR
  A["Approved main transformation + pinned data contract"] --> B["Git feature branch / isolated bundle target"]
  B --> C["Synthetic and authorised fixed-snapshot tests"]
  C --> D["Old/new cohort and quality differential report"]
  D --> E{"Contract + access tests pass?"}
  E -->|No| B
  E -->|Yes| F["Reviewed PR + pinned release manifest"]
  F --> G["Deploy to approved Databricks target"]
  G --> H["Publish authorised Fabric semantic model"]
```

A clinical scientist can fork *code* and definitions without forking an EMR feed or copying protected production data into Git. The PR reports logic changes and whether they affect eligibility, numerators/denominators, clinical outcomes, missingness or performance. Preserve old versions and migration mapping; require a separate release and clinical review when a definition changes measurement meaning. Store a durable, policy-compliant snapshot if prolonged reproducibility is necessary; Delta VACUUM/log retention are not indefinite.

## Security and failure modes

- Treat Unity Catalog and Fabric/OneLake as **separate enforcement domains**: mirrored shortcuts do not inherit every Databricks row/column policy. Deny by default until Fabric rights and data exposure are explicitly qualified.
- Avoid broad workspace Member/Contributor access for clinicians; configure semantic RLS/OLS and OneLake/SQL permissions for each reachable access route. Test using genuine role impersonation or approved test identities, not screenshots of filtered reports.
- Separate care-team worklists with identifiers from restricted QA/approved research cohorts. Retain small-cell suppression and re-identification risk review for remote FNQ subpopulations.
- A Power BI label, dynamic data mask or hidden report column is not data authorisation. Validate Excel/CSV/PDF export and direct endpoint routes individually.
- An unavailable source, stale watermark or failed linkage must be surfaced in the dataset fitness report; never silently label a cohort complete.
- No clinical alerting, device writeback, autonomous AI, research use or cross-organisation linkage until separately risk-assessed and authorised.
- Preserve Aboriginal and Torres Strait Islander data governance, community-specific confidentiality and appropriately scoped approval as relevant to proposed uses.

## Design decisions / non-goals

**D1:** Reuse source registries and their approvals; no mandatory migration.
**D2:** A catalogue records pointers, not duplicated patient records or decisions.
**D3:** Git, Databricks bundles and run manifests enable fork/diff/replay; separate deployment lifecycle from research use.
**D4:** Use Fabric capabilities only where current tenant/licensing/security supports them; direct MSSQL/Databricks SQL is an acceptable initial pilot.
**D5:** OMOP and FHIR are optional interoperability/research projections, not mandatory persistence schemas.
**D6:** Future frontier ideas (NLP, trials, digital twin, geospatial analyses) must not become MVP gates.

## Qualification evidence

Source acceptance: synthetic datasets, schema validation, pipeline unit/property tests, SQL/Power BI role matrix, deterministic replay and security-negative tests. Tenant acceptance: QH-approved environment, read-only connectivity, measured freshness, access verification, logs and permitted export behavior. Clinical acceptance: expert-adjudicated ascertainment, cohort definitions, approved use, documented limitations, quality outcomes. Each gate remains independently open until evidenced.

See [requirements](requirements.md), the [existing CareOps catalogue design](../clinical-data-catalogue/architecture.md) and [Conductor track](../../conductor/tracks/virtual_clinical_registry_20261113/index.md).

## Reference pilot: toxicology and toxinology learning-health-system diagrams

**Design only.** Generic, non-sensitive reference models for an acute toxic-exposure registry, aligned to the 2024 Australian CQR Framework, its logical design and security guidelines, and the 2026 prioritisation methodology. These are not clinical protocols, deployment bindings, approvals or evidence of live compliance. Keep institutional names, personnel, research submissions, sample records, and actual data-access decisions in approved private systems. Reuse the existing registry definition, source-data-product, transformation-run and consumption-policy contracts above. No protected data or samples travel through Git.

### Programme boundaries

```mermaid
flowchart TB
  A["Governed clinical registry programme"] --> C["Core quality registry: usual care"]
  A --> E["Population cohort: approved routine-data research"]
  A --> P["Opt-in prospective cohort: questionnaires and follow-up"]
  P --> B["Separately consented biospecimen and omics studies"]
  C --> Q["Clinical feedback and improvement"]
  E --> T["Epidemiology, equity and health economics"]
  B --> M["Clinical-laboratory translation"]
  Q --> R["Evidence-informed care and prevention"]
  T --> R
  M --> R
```

### Eligibility and purpose-specific permission

```mermaid
flowchart TD
  A["Screen usual-care exposure episodes"] --> B{"Meets defined clinical eligibility?"}
  B -->|No| X["Not in clinical denominator"]
  B -->|Yes| C{"Core use and access authorised?"}
  C -->|No| U["No unauthorised capture; permitted aggregate gap reporting only"]
  C -->|Yes| D["Minimum clinical data and quality outcomes"]
  D --> E{"Specific routine-data research covered by approvals?"}
  E -->|Yes| F["Controlled purpose-limited research extract"]
  E -->|No| G["Seek applicable new approval"]
  D --> H{"Permission to approach under approved recruitment pathway?"}
  H -->|No| I["No research contact"]
  H -->|Yes| J{"Valid prospective consent?"}
  J -->|No| I
  J -->|Yes| K["Authorised questionnaire and follow-up"]
  K --> L{"Specific specimen and analysis permissions?"}
  L -->|No| N["No additional research collection"]
  L -->|Yes| O["Qualified collection and approved analyses"]
```

### Hybrid information architecture

```mermaid
flowchart LR
  S["Existing clinical records and administrative sources"] --> G["Approved source integration and curated data products"]
  H["Legacy collection"] --> V["Authorised migration and validation"]
  V --> R["REDCap: specialist clinical fields and outcomes"]
  G --> R
  R --> C["Purpose-separated clinical registry"]
  R --> P["Restricted consent and contact records"]
  P --> F["Consented survey and follow-up"]
  P --> B["Specimen metadata and permissions"]
  B -.-> M["Approved biobank and molecular environment"]
  C --> Q["Quality reporting and outlier review"]
  C --> A{"Approved research purpose and custodian access?"}
  F --> A
  M --> A
  A -->|Yes| E["Minimised study extract or controlled workspace"]
  A -->|No| D["Deny access"]
  Q --> I["Clinical improvement and remeasurement"]
```

### Clinical-scientific translation

```mermaid
flowchart LR
  P["Clinical phenotype, severity, treatment and outcome"] --> A["Approved linked analysis"]
  S["Consented human specimens and timed host-response assays"] --> A
  V["Independently authorised toxin or venom characterisation"] --> A
  E["Exposure context and species certainty"] --> A
  A --> H["Mechanistic and biomarker hypotheses"]
  H --> L["Independent laboratory and clinical validation"]
  L --> C["Prospective evaluation and clinical governance"]
  C --> R["Assessment, treatment and prevention improvements"]
  R --> P
```

### Learning health system and outliers

```mermaid
flowchart LR
  A["Measure: defined denominator and valid outcomes"] --> B["Analyse: case mix, missingness and uncertainty"]
  B --> C["Verify: quality audit and clinical peer review"]
  C --> D["Report: appropriate confidential or public output"]
  D --> E["Act: named improvement owner and review date"]
  E --> A
  C --> F{"Urgent safety concern?"}
  F -->|Yes| G["Use existing authorised safety escalation pathway"]
  F -->|No| D
```

### Implementation and assurance

```mermaid
flowchart TD
  A["Define scope, regional need and readiness"] --> B["Map CQR principles and clinical outcomes"]
  B --> C["Confirm legal, ethical, custodian and site authority"]
  C --> D["Qualify hosting, access, migration and data quality"]
  D --> E["Activate bounded clinical pilot"]
  E --> F["Validate population capture and feedback loop"]
  F --> G["Extend prospective modules and approved partnerships"]
  G --> H["Evaluate impact, costs, equity and sustainability"]
  H --> A
```

### Qualification checklist

- Confirm evidence-based care pathways, measurable variation, population capture, systematic case definitions, foundational information infrastructure and clinical/organisational readiness (2026 CQR prioritisation threshold criteria).
- Keep person, exposure episode, encounter, exposure agent and observation distinct; reconcile transfers rather than counting them as new exposures.
- Use source-specific authorised access and explicit module permissions; neither CQR enrolment nor a catalogue record grants external research access. Separately verify sample and molecular data release permissions, transfer terms and recipient environment. A partner scientific role does not itself grant access.
- Validate case capture against approved independent sources, distinguish eligibility from permitted inclusion and report missingness and response bias. Avoid unsupported estimates of population incidence or comparisons of low-volume services.
- Complete the Commission's CQR self-assessment and business-operations and applicable system-hosting security assessment; qualify the local environment before migration or enrolment.
- Record current protocol/definition version, approved purpose, source lineage, assay timing and batch, analysis code and outputs in approved systems. Reconcile with existing registry and research workflows; prefer shared definitions over duplicate collections.
- Reuse existing clinical review, research governance and data custody functions. Establish the approved response to questionnaire distress and urgent safety findings before contact.

Reference documents: [Australian CQR Framework](https://www.safetyandquality.gov.au/data-and-measurement/clinical-quality-registries) and [logical design and infrastructure guideline](https://www.safetyandquality.gov.au/resources/australian-framework-national-clinical-quality-registries-2024-attachment-1-australian-cqr-logical-design-and-infrastructure-guideline).
