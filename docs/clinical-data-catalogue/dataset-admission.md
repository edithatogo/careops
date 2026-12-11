# CareOps Catalogue — admission and authority boundary

**Status:** proposed cross-module policy; source-only. Applies to datasets and reusable information products exposed by independently operated CareOps modules. It does not admit a dataset, certify the source, deploy an adapter or approve disclosure. Read with `architecture.md` and the versioned [admission policy](../../portfolio/catalogue-admission-policy.v1.json). The existing Catalogue M1 and registry-participation RA1 are not dependent on automatic cross-module integration.

## Separate inventories and systems of record

- `portfolio/repos.json` and module catalogue: software/capability inventory. A module being installed or represented in Git does not imply a deployed, populated or approved dataset.
- Native module/source systems: authoritative records, processing, permissions, retention, business decisions and corrections. A module must remain usable independently of Catalogue.
- Catalogue: authoritative *discovery metadata*, stable dataset/resource identifiers, stewardship, definitions, provenance references, review and access routes. It is not the authority for individual source records or source permissions.
- Technical configuration, dependency inventory, runtime manifests, audit logs and intermediate artefacts: remain in their relevant engineering or operational inventories unless deliberately admitted as durable reusable information products.

## Admission decision

Ask whether the candidate is a coherent, durable or reproducible dataset/product that someone should be able to discover, with a defined purpose, grain, accountable owner, canonical source, lifecycle/version, classification, access route and sufficient metadata to understand its fitness for use. The source owner approves admission; information governance determines which audience may see even the metadata. Use a restricted metadata record where discovery is justified but broad disclosure is not. If metadata is unsafe even for the proposed audience, do not create that entry; leave it with its source. Access to a catalogue description does not grant access to a source or resource. Unverified candidates may be listed as external reference/proposed assets, never as locally held, verified or available data. No automatic source harvesting or blanket inclusion by module.

| Decision | Meaning |
| --- | --- |
| discoverable | Owner-approved metadata for the approved audience; link to source by default. |
| restricted-discovery | Minimise metadata and enforce actual access in an approved restricted catalogue scope; no sensitive detail in broadly visible title, URL or description. |
| source-only | No independent catalogue entry: transactional rows, ephemeral scratch files, transient logs, unpublished working analyses, implementation details or metadata whose disclosure is not approved. |
| prohibited | Credentials, secrets, bearer links, unapproved identifiable records or confidential exports in the catalogue or Git. |

A restricted catalogue entry may describe the existence of an approved clinical source, not copy its identifiable rows. The catalogue is not a data lake, clinical record, credentials register, research-data access approval system, release authority or replacement for the source system's records management.

## Dataset versus resource versus operational record

Create an independent dataset entry for a separately meaningful product with distinct purpose, cohort/grain, steward, access boundary or lifecycle. Attach a data dictionary, source link, report, semantic model, API description or approved distribution as a resource if it is another representation of the same dataset. Make a derived aggregate a separate dataset if it has an independent consumer purpose and ownership/lifecycle; otherwise use a resource or lineage reference. Use a stable source-qualified ID and optional source revision to deduplicate; do not key on filenames or paths. Never create catalogue entries for each patient, employee, incident, grant application, meeting, approval or action. Reusable reports and research outputs may be admitted without individually cataloguing each case or source row.

## Producer examples — candidates, not an inventory of available native datasets

| Producer | Candidate catalogue grain | Source-only / exclusion |
| --- | --- | --- |
| RIMS | Research activity and publications collections, curated bibliometric products, methodology, approved reference distributions | individual publications/authors/grants/studies as operational register rows, temporary matching results |
| Workforce | workforce data products, model definition, approved aggregate feeds; separately catalogue a feed only if independently valuable | individual employee records; private source snapshots; do not create 66 entries automatically for the 66 feed files |
| Finance / Costing | approved semantic models, cost/capacity methods and assumptions, reusable aggregate outputs | ledger transactions, private working files and individual requests |
| Incidents / Process | approved aggregate safety products, process/event-log definitions and conformance products | individual incidents, case events and identifiable investigation evidence |
| Decisions / Approve / Clinical Hub | governed register or collection metadata, approved analytics and reusable reporting resources | decisions, approval events, minutes, individual correspondence and actions remain in their native systems |
| PPG | policy collection metadata and authorised controlled resource links | policy source/version and approval lifecycle owned by PPG |
| Medical Job Planning / Registration Assurance | proposed dataset definitions or approved future aggregate products; label synthetic/partial source distinctly | job-plan and practitioner records, verification evidence; no live-deployment claim from code |
| Sim | durable reusable scenario definitions, reproducible results and model methods | temporary runs, caches and intermediate artefacts |

The catalogue module and participation register may themselves be described by a catalogue entry for discovery, but do not recursively mirror their rows or create self-referential resources. The participation List remains authoritative for local registry/facility/service relationships.

## Registry-specific boundary

An external ANZ registry may have one catalogue dataset/collection entry describing its published scope, operator and permitted resources. This does not establish participation or local data access. `Catalogue_RegistryParticipation` independently records the local relationship and supporting evidence. Its optional `DatasetID` refers to the matching external registry description if already admitted; it is not a prerequisite. A locally owned extract/cohort or derived quality product has its own catalogue identity only if independently admitted, with lineage to the external registry when appropriate. The entire participation List may be discoverable as a governed operational-register dataset, separate from both the external registry and any extract. SharePoint holds participation status and latest approved aggregate assurance; it never holds identifiable registry data under this contract. No synchronisation of local operational rows to Git.

## Medallion and retention

Bronze/Silver/Gold/Platinum are logical quality/provenance or publication stages. Do not catalogue every pipeline stage or file by default. Catalogue the reusable source/curated products and approved outputs, with versioned provenance links. A raw source may be described in restricted metadata even when the bytes remain elsewhere; a Gold label does not grant access and Platinum requires verified release authority. Classifications, permissions, disclosure controls, retention and rollback are separate gates. Sensitive small cells, linkage/re-identification risk and embedded report metadata need source-owner review.

## Required metadata and lifecycle

Existing core fields remain unchanged. For admission, the steward records dataset identity and source-qualified identity, kind, purpose, grain, owner, clinical/domain code where relevant, source/revision, access classification and permitted audience, lifecycle and last verification. Add coverage/time, lineage, quality/limitations, contact route, retention basis and resource access route as applicable using existing descriptions, approved resources and references first; introduce extra fields only with a demonstrated need and separate schema review. Unreviewed is not verified. Withdrawal updates the catalogue reference and follows the source retention/permission policy; it does not delete source records. Periodically reconcile duplicates, stale links and ownership changes. Source-qualified IDs and restricted readbacks remain in approved private environments.

## Implementation and evidence

1. Apply the policy through steward-assisted admission using native Lists and links; optional producers are not a core dependency.
2. Review existing module products with owners before generating a real candidate inventory. Distinguish conceptual, synthetic, configured, deployed and verified operational states.
3. For a later optional read-only producer adapter, map stable IDs and approved metadata only, validate duplicates, access/denial, revision and withdrawal, and test with the source unavailable. No automatic publication, duplicate writers, patient-row transfer or write-back to modules.
4. Preserve the existing Catalogue M1 and registry RA1 acceptance; test policy examples during source review and actual permissions/metadata leakage during native commissioning. Record the approved owner, policy version and rationale privately. This policy does not implement enforcement by itself.

Typed data definitions describe source assets whether or not they qualify for catalogue admission. A JSON descriptor, XLSX dictionary or CSV file is not itself evidence of independent discovery value. See [typed definitions](typed-definitions.md).

## Workflow documentation

[Catalogue admission and authority workflows (Mermaid)](workflows/v1.0.0/README.md). Maintain the relevant standalone `.mmd` source and manifest with contract changes; qualify Mermaid rendering and semantic review separately from native flow acceptance.

## UI design and commissioning

[Versioned WireMD wireframes](wireframes/v1.0.0/README.md); [manual SharePoint commissioning](sharepoint-commissioning.md). Design-only; native rendering, permissions and owner acceptance remain separate.
