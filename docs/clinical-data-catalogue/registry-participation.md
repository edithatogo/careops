# Clinical registry participation extension — SharePoint-first

**Status:** source candidate. Any native installation, policy adoption, verified organisation participation and operational acceptance require their own evidence. Owner: CareOps Catalogue. Source is organisation-neutral. The existing two-List/one-Library catalogue remains a separately selectable M1 release, with unchanged IDs.

## Configuration authority

- [Clinical Registries solution and ownership boundaries](../../portfolio/clinical-registry/solution/README.md) cover the separate development package, private settings, SharePoint authority and promotion checks.
- [`registry-participation.contract.v1.json`](../../portfolio/registry-participation.contract.v1.json): grain, semantics, assurance and portability.
- [`registry-participation.sharepoint.v1.json`](../../portfolio/registry-participation.sharepoint.v1.json): physical fields and choice sets. One independently selected `Catalogue_RegistryParticipation` List.
- [`registry-participation.fixtures.v1.json`](../../portfolio/registry-participation.fixtures.v1.json): explicitly fictional examples; not evidence of any hospital's participation.
- JSON Site Scripts are the preferred repeatable provisioning format; XLSX is the preferred human-led initial import; CSV/JSON are interchange. Only the SharePoint List owns live operational records. Neither a worksheet's validation nor a formatted status enforces native security or a clinical decision.

## Local source and generated files

With the existing exact repository-local Python 3.15.1 and qualified tooling, from repository root:

```sh
.local/ci-env/bin/python portfolio-scripts/standard_bootstrap.py --module careops-registry-participation --output .local/registry-setup-001
.local/ci-env/bin/python portfolio-scripts/registry_import.py --output .local/registry-import-001
.local/ci-env/bin/python portfolio-scripts/run_tests.py --runner unittest --mode focused --tests-root portfolio-scripts/checks test_standard_bootstrap.py test_registry_import.py
```

The compiler emits Site Script JSON, desired inventory, plan and CSV dictionary. The separate import tool emits deterministic fictional XLSX (named table), CSV and JSON; no extra dependency and no real data ingestion. It validates records offline; it does not enforce the same rules on native Lists edits. Do not commit generated binaries or operational records. Source review and pinned tests are prerequisites, not native approval.

## Choose exactly one creation route for a given target List

For a site with an episode register, use the existing records. Run `portfolio-scripts/registry_episodes.py SNAPSHOT --output NEW_PRIVATE_JSON` with the repository interpreter. The private snapshot includes the web ID, read time, both List counts and the registry and episode rows, including their native keys and item versions. Each predecessor link retains its own dates, role and agreement evidence. An open or most recent episode alone cannot establish participation. The index reports the state recorded by the source.

Use `--mapping PRIVATE_JSON` when the steward has verified a facility and service crosswalk. Bind the file to `webId` and `episodeListId`. Each row in `bindings` needs its `ParticipationKey`, `RegistryKey`, `ScopeKey`, `OData__UIVersionString`, `RegistrySourceID`, `FacilityCode`, `ServiceCode` and `EvidenceReference`. Unmapped episodes stay visible with a blank relationship key. The bootstrap compiler refuses to overlay the episode schema found in an observed inventory.

**JSON route (preferred repeatable setup):** a separately authorised administrator registers the generated Site Script and site design against an approved test site using the supported Microsoft process. Verify field names/GUIDs/types, choices/defaults, uniqueness/indexes, built-in Title and actual permissions. Reconcile actual readback before reapply; preserve existing data. Add native views/form layout, versioning, retention and access controls under the existing governance process. Never claim the compiler sets every native control.

**XLSX route (site owner):** in an approved empty test site choose New → List → From Excel. Select `RegistryImport` as the table. Choose column types explicitly. Preserve code/UUID columns as text, including `001` and `002`; interpret UTC date/time serials explicitly and verify stored values. Select or configure choice vocabularies, required/unique fields, indexes and versioning from the canonical dictionary. File upload may save the workbook in Site Assets; review site and file permissions. The synthetic rows are test fixtures only; never promote them as operational evidence. Do not apply JSON-generated GUIDs over a workbook-created list without a reviewed mapping/migration. For a production list, start with an empty approved schema or approved seed records held privately.

**Ownership:** one row per registry/facility/service relationship. `ParticipationID` remains fixed; `ParticipationKey` is a unique canonical composite of source, facility and service codes. Facility/service identifiers are from the organisation's approved taxonomy, not staff names. `DatasetID` is an optional verified link to the catalogue. Do not duplicate approvals, committee decisions, incidents or actions. A SharePoint text field alone does not validate UUIDs, cross-record links or authority; restrict editing to accountable stewards pending native validation and workflow qualification.

## Catalogue admission boundary

Apply the [dataset admission policy](dataset-admission.md). The optional `DatasetID` identifies the admitted external registry description; the participation relationship remains authoritative in this List. A local extract or independently governed aggregate may be separately admitted with its own identity. The register may itself be described as one dataset, without mirroring participation rows. External catalogue discovery is not evidence of local participation, custody, availability or permission.

## Views and minimum governance

| View | Filter (verify native fields/indexes) |
| --- | --- |
| Active | ParticipationStatus = active |
| Evidence unconfirmed | ParticipationStatus = unconfirmed (not a negative finding) |
| Joining pipeline | JoiningDecision = investigate or defer; filter by JoiningPriority |
| Review due | NextReviewDate on/before today, or missing for active relationships |
| Assurance exceptions | AssuranceStatus = amber/red, or active not-assessed |
| Material variation | VariationStatus = under-review or unwarranted |

Use native List views and forms first; use Teams as a front door only. Group fields by identity/evidence, governance, performance, decisions and review. RAG requires documented human assessment; not-assessed is distinct from green. The latest capture counts are tied to a half-open period [start,end); unknown is blank and zero eligible has no completeness ratio. Preserve historical review receipts or add a time-series review list only after a demonstrated requirement. Link to restricted evidence rather than duplicating patient-level or practitioner-level data. Acute safety concerns use existing incident and escalation systems without waiting for a registry review.

## Implementation order and acceptance

- RA0: source reconcile, versioned contracts, synthetic fixtures, compiler, import and focused regressions. Verify source gates before publishing. No native writes.
- RA1: authorised test List only; create, find, filter, edit and review; test duplicate rejection, date roundtrip, incompatible-ID refusal, denied access, version restore and safe recovery. Confirm native validation or steward review for cross-field rules. Test Excel and JSON in distinct empty scopes.
- RA2: approved organisation-only baseline; verify participation with authoritative evidence; identify accountable leads; assess governance, capture, timeliness, benchmarking, variation and review dates. Keep unconfirmed distinct from not participating.
- RA3: introduce Teams and one measured standard-connector workflow only if justified. Link Decisions/Approve/PPG/Incidents and existing task authorities rather than replicating them; email remains Off. Power BI and Dataverse are optional after acceptance; no premium baseline.
- RA4: annual minor review and three-yearly major review; retain approved private snapshots, measure data completeness, review coverage, variation follow-up and cost. Existing registry-specific reporting obligations and urgent issues retain their own timing. Owner assignment need not block local preparation. No claim of accreditation without organisational evidence.

```mermaid
flowchart TD
    A[Versioned JSON contract] --> B[Existing bootstrap compiler]
    B --> C[Site Script and desired inventory]
    A --> D[Typed Excel fixture]
    C --> E[Approved empty test site JSON route]
    D --> F[Separate approved empty test site Excel route]
    E --> G[Native schema and permission readback]
    F --> G
    G --> H{Matches schema or reviewed mapping?}
    H -->|No| I[Stop and reconcile]
    H -->|Yes| J[Steward acceptance and controlled pilot]
    J --> K[Clinical governance review]
```

Microsoft references: [Site Script schema](https://learn.microsoft.com/en-us/sharepoint/dev/declarative-customization/site-design-json-schema), [site design PowerShell](https://learn.microsoft.com/en-us/sharepoint/dev/declarative-customization/site-design-powershell), [create a list from a spreadsheet](https://support.microsoft.com/en-gb/sharepoint/lists/data-and-lists/create-a-list-based-on-a-spreadsheet).

`AnnualFeeAUD` is an optional explicitly AUD-normalised comparison measure; preserve source currency and conversion evidence in the private source reference and leave blank where an approved conversion is unavailable. It must not silently represent NZD or another currency.

## Workflow documentation

[Registry and Catalogue workflows (Mermaid)](workflows/v1.0.0/README.md). Maintain the relevant standalone `.mmd` source and manifest with contract changes; qualify Mermaid rendering and semantic review separately from native flow acceptance.

## UI design and commissioning

[Versioned WireMD wireframes](wireframes/v1.0.0/README.md); [manual SharePoint commissioning](sharepoint-commissioning.md). Design-only; native rendering, permissions and owner acceptance remain separate.
