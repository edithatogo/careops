# CareOps: standard core and optional capabilities

## Mandatory engineering principles — 3 December 2026

Apply the three portfolio principles in [AGENTS.md](../AGENTS.md). They are
requirements for selected capabilities, not claims of native implementation.

- SharePoint-first: typed Lists with stable domain IDs, versioned document
  libraries, indexed unique keys, explicit access and records classification.
  Use JSON recovery exports, CSV for portable analysis and optional XLSX for
  review; retain schema, relationships, revisions, tombstones and file manifests.
  Demonstrate restoration and document consistency, recovery objectives and
  independent failure-domain limitations. Version history alone is not backup.
  Optional Dataverse replication is one-way and cannot become a second editable
  authority. Preserve approved records destinations and existing transactional
  business/clinical authorities; record any exception, rationale and fallback.
- Reuse before bespoke: compare maintained third-party libraries and tools with
  existing project code; prefer the supported option that meets requirements at
  lowest maintenance cost. Assess licence, security, release health, runtime,
  transitive cost, exact pin/hash and rollback. Qualify previews in isolation.
- Harness-driven: specify outcomes and negative cases before implementation;
  reuse existing source tests, independent oracles and native readback. Prove
  optional-provider absence, access denial, replay, concurrent updates, partial
  failure and restore where applicable. Mapped controls, executed results, source
  readiness, native configuration and operational acceptance remain distinct.

Use one canonical writable owner, versioned configuration with private bindings,
progressive qualification, coverage/freshness telemetry and explicit degradation.
Do not add a separate platform or CI lane when an existing owner can qualify it.
[DocuSign reconciliation](../careops-approve/conductor/tracks/docusign_reconciliation_20261203/index.md)
is the first worked integration; [#377](https://github.com/edithatogo/careops/issues/377)
retains the receiving and evidence obligations.

Current direction, 8 November 2026. This decision supersedes the old polyrepo,
premium-first and Copilot-first setup guidance. It changes source architecture
and implementation priorities; it does not claim a new native deployment.

## Product and source boundaries

CareOps is one maintained source home with independently usable capabilities.
Source consolidation does not require one operational database, one release,
one tenant environment or installation of the whole suite. Every module and
submodule is optional. A logical parent describes product ownership, not an
installation dependency. Existing module paths remain stable during this change.

`portfolio/module-capabilities.json` records the current selection contract:
no modules enabled by default, a `standard-m365` default, explicit premium
extensions, source maturity and standard routes. `portfolio/repos.json` remains
the authority for physical source placement. Neither establishes native readiness.
The simulation module is outside this assessment and is unchanged.
Some standard routes are target designs rather than packaged native implementations;
consult each entry's `standardImplementation`. In particular, the dedicated Decisions
SharePoint register adapter and future Workforce/Interests packs remain to be built.

| Capability | Owns | Optional connections |
| --- | --- | --- |
| Approve | Requests, routing, response capture and escalation | Decisions, policy references and workforce requests |
| Decisions | Bodies, recommendations, decisions, conflicts at meetings and actions | Clinical Hub workspace, approvals and policy references |
| Committees (formerly Clinical Hub Core) | Optional Decisions workspace for papers, meetings, minutes, correspondence and follow-up | Can operate standalone; select an external or local decision provider |
| PPG | Policy/procedure/guideline identity, drafting, consultation, approval, issue, review and retirement | Standards mappings and accreditation evidence packs |
| Improvement | Initiatives, interventions, measures, benefits and review | RIMS research outputs, Catalogue dataset references, Costing and Process |
| RIMS | Research/publication records, attribution and reporting | Improvement initiative references and research dataset catalogue entries |
| Catalogue | Dataset descriptions, resources, ownership, access conditions and discovery | Clinical registries and every CareOps dataset; optional lineage and release ledger |
| Process, Incidents, Costing and Finance | Their existing analysis and reporting boundaries | Consume approved references or minimised snapshots |
| Interests, Workforce | Planned declaration/management of interests, credentialing administration, onboarding, job planning and outside work | Approve, Decisions, PPG and catalogue metadata |

Committees is a **logical submodule of Decisions with standalone delivery**. Clinical Hub is one instance; eight NSQHS second-edition starters are additional optional instances. The stable legacy capability ID remains `clinical-hub-core` while existing consumers are reconciled.
Keep `modules/clinical-hub-core` until package/build/import consumers are qualified
for a physical move. One meeting, action or decision has one authoritative owner;
the workspace links to it. It must not require installing Decisions to prepare
a meeting or maintain its own bounded workflow.

PPG is the policy management system. Standards and accreditation are selectable
capabilities; routine policy work must succeed with both absent. Preserve current
source mappings and tools while consolidating duplicated utilities behind a
versioned development package only when both consumers pass their standalone tests.

Improvement, RIMS and Catalogue form a useful chain: an initiative can link to a
study or publication, which can link to datasets and resources. Their status and
authority remain distinct. Research approval is not improvement completion;
publication is not dataset release; a catalogue entry is not permission to access.

## Private deployment repository boundary — 3 December 2026

Retain the modular monorepo as the canonical reusable source. Separate deployments
by Git repository and environment, not by copying the public source into a private
fork or requiring each business module to be a Git submodule. Sim remains an
independent pinned submodule; archived module predecessors remain read-only
provenance. Revisit extraction of one module only when distinct maintainers,
release cadence, external consumers or access/CI costs demonstrate a benefit.
Do not recreate dual source authorities. Independently installable packages and
versioned adapter contracts remain mandatory regardless of Git topology.

A private deployment repository (suggested name `careops-deployments`) consumes a
verified immutable CareOps source revision; the dependency never points back from
public CareOps to private configuration. Maintain a small profile file per approved
environment and private `bindings/` files in the native modules' existing formats.
The public [deployment envelope schema](../portfolio/deployment-profile.schema.json)
defines selection and file references only. It does not duplicate PAC environment
variables/connection references, PPG settings, RIMS reporting bindings, Decisions
ALM profiles or other module-native contracts. Use the existing registry to validate
module/extension IDs; keep native owners and existing approval gates.

All generic development, fixes, reusable workflows and tests belong upstream in
CareOps. Institutional deployments consume verified immutable module releases;
private-only work contains institutional bindings, policies, analytic projects and
report instances, not a second generic source authority. Submit reusable changes
upstream with fictional fixtures, then upgrade the private release pin.
Follow the [ALM capability and deployment contract](alm-capability-contract.md)
for mandatory applicability decisions, release evidence and private promotion.
Existing provisional infrastructure must be inventoried and migrated under the
same contract, with approved private receipt before retiring duplicate source.

Fictional illustration (the repeated-letter revision is not a real release):

```json
{
  "schemaVersion": 1,
  "source": {
    "repository": "https://github.com/edithatogo/careops",
    "commit": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
  },
  "stage": "development",
  "platformProfile": "standard-m365",
  "targetFile": "bindings/target.json",
  "modules": {
    "careops-rims": {"extensions": [], "bindingFiles": ["bindings/rims.json"]},
    "careops-ppg": {"extensions": [], "bindingFiles": ["bindings/ppg.json"]}
  }
}
```

Validate against a reviewed source checkout at the profile's exact revision, with
the existing hash-locked CI environment:

```sh
python portfolio-scripts/validate_delivery.py --deployment-profile /approved/private/profile.json --expected-source-commit VERIFIED_SOURCE_SHA
```

The validator checks schema and selection and returns fixed non-sensitive errors;
it neither reads referenced bindings nor connects to a tenant. A selected module
is an intention, not proof of source maturity, installed licence, rights or native
acceptance. Reconcile stale catalogue entries with the existing module owners.
The authorised private deployment owner must verify the actual checked-out commit,
reject symlinks or path escape before opening referenced files, validate each
binding against its existing native contract and exact release artefact, and
enforce explicit approvals before any write. Local profiles have no native target.
Do not write credentials, access tokens, operational exports, person records,
private history or unapproved health-service configuration to any Git repository.
Keep secrets in an approved secret store; a private repository is not permission
to store restricted material. Private validation must not upload raw binding
values, diagnostic text, snapshots or generated bound packages to public CI.

Use PAC-03B neutral settings and PAC-05 release handoff as the existing packaging
and verification route; resolve private bindings only at the authorised deployment
boundary. No new deployment engine, mandatory central database, auto-promotion,
tenant registration or repository-wide submodule conversion is required.

## Catalogue meaning

The catalogue is CKAN-inspired: **dataset -> one or more resources**. A clinical
registry is a dataset kind, not a separate competing catalogue. CareOps registers,
event extracts, reference datasets, analysis outputs and research datasets can
all be described. A record describes the dataset; it does not ingest patient rows.

Use stable domain UUIDs, owner/steward roles, description, purpose, schema/dictionary,
source-qualified identity, revision, coverage, access conditions and resource links.
Keep location/version bindings private. A restricted dataset may need a restricted
metadata entry as well as restricted file bytes. SharePoint permissions enforce
access; an `AccessClass` value does not. Optional lineage, vocabularies and release
manifests can follow when they solve a demonstrated requirement.

## Non-premium delivery contract

Non-premium means no additional premium dependency beyond the organisation's
held Microsoft 365 rights. It does not mean every Microsoft service is free or
every tenant permits every standard connector. Check the selected feature once,
record the result, and keep a working manual route.

| Function | Default route | Retained optional extension / limitation |
| --- | --- | --- |
| Structured records | Lists/SharePoint, native forms, typed columns, indexed views | Full Dataverse for workloads requiring its separately qualified guarantees |
| Intake | Native Lists forms or Microsoft Forms plus a standard flow | Premium apps and custom connectors only when explicitly selected |
| Routing and human responses | Standard SharePoint/Approvals actions or recorded manual response | No indefinite waiting flow; persist long-lived workflow state in the register |
| Papers, policies and letters | Maintained Word templates, library metadata and manual narrative editing | Copilot structured document generation and Word Online (Business) connector are optional |
| Follow-up tasks | Existing standard SharePoint/Basic Planner pattern | Planner premium features are a separate selection; task completion does not close the authoritative matter |
| Reporting | Native views, Excel and local/static reports | Power BI collaboration/sharing requires its own entitlement check |
| Integration | Versioned JSON/CSV/resource references and standard connector operations | Premium HTTP/custom connectors, service APIs and automation adapters |
| Assistance | Deterministic validation and human preparation | Local models, Copilot, AI Builder and other model providers are off by default |

Do not build a new core on Dataverse for Teams: Microsoft's published retirement
path makes it unsuitable as the long-term free workaround. Preserve historical
implementations and recovery records; migration needs its own qualified plan.
Do not delete existing Dataverse, custom connector, AI or Copilot source merely
because it is not selected. Label it, isolate its installation and test its absence.

The existing full-Dataverse credentialing register remains a separate optional
implementation. Lists can support administrative intake, checklists, declarations,
reviews and document preparation. They are not automatically equivalent to the
existing atomic decision/history/outbox, privilege and recovery contract. Keep
authoritative credentialing changes on the qualified existing system until a
selected replacement demonstrates the required behaviour.

## CLI ownership: one tool per job

| Job | Route | Required for ordinary operators? |
| --- | --- | --- |
| Source, branches, PRs | Git/GitHub; `gh` only with its own repository authentication | No |
| Offline schema generation and tests | Explicit repo-local Python 3.15.1 | No |
| Lists creation without tenant administration | Native SharePoint UI using the generated column dictionary | Setup only |
| Registered SharePoint site script/template | SharePoint Online Management Shell, already-authorised administrator | No |
| Existing scoped SharePoint reads/writes | The already-qualified CLI for Microsoft 365 or PnP route for that target | No; do not introduce a second login route routinely |
| Power Platform solution pack/unpack/import/export | Qualified PAC route; each native import separately scoped | No; PAC does not provision ordinary SharePoint Lists |
| Power BI workspace/report lifecycle | Existing qualified reporting tool and entitlement | No; separate from PAC and Power Automate licensing |
| Daily workflow | Lists, Forms, SharePoint, Word and Teams surfaces | Yes, selected native surfaces only |

Tool installation, local help and authentication are separate from permission to
operate on a target. PnP or CLI for Microsoft 365 may require an Entra application
and consent; they are not prerequisites to the manual setup route. Do not switch
clients to evade a native write hold. Reuse a qualified session rather than running
multiple CLIs against the same live operation.

## Lean governance and evidence

Use one delivery record per bounded change: purpose, owner, source revision,
selected profile, affected resources, test/result references, unresolved limits,
rollback and the final disposition. Link existing evidence instead of copying it
into every module, Conductor document and release pack. Record a material result
once and reuse it while its source, configuration and scope remain unchanged.

Routine source edits and reversible offline generation proceed under the task's
standing authority. Business approval belongs at a real decision, issue, release,
access change or materially new external effect. A committee decision must not
be followed by an invented second approval simply to copy its result into a list.
Security checks remain automated and fail closed. Keep only required protected
merge gates; optional modules cannot become release gates for an unrelated module.

Separate four useful states: source prepared, source verified, native configured,
and operationally accepted. A billing refusal means **not executed**. A checksum
proves bytes, not approval. Human edits, failed checks and missing observations
remain visible. Existing email-specific approval rules continue to apply.

## Roadmap and success measures

1. **Make installation predictable:** selected-module manifest, catalogue setup
   generator, documented CLI ownership and the same schema used for setup/readback.
   Measure time from clean checkout to usable fictional List and manual effort.
2. **Close source fragmentation:** execute the source migration plan, reconcile
   research predecessors and reuse HWCC requirements. Keep MCHS calculation logic
   external. Measure duplicate implementation and drift, not number of imports.
3. **Deliver connected records:** Improvement <-> RIMS <-> Catalogue references,
   policy/version links, and Decisions/Clinical Hub ownership with missing-provider
   tests. Measure repeated entry and time to find authoritative evidence.
4. **Deliver forms as small independent packs:** declarations/management of
   interests; onboarding; outside work; job planning; then the qualified credentialing
   pathway. Each works manually before optional automation is introduced. The term
   `COO` remains unresolved; do not silently relabel it or invent its form fields.
5. **Add optional depth:** standards/accreditation, richer analytics, advanced
   search, selected premium integrations and model assistance. Promote only where
   measured benefit exceeds entitlement, maintenance and assurance cost.

Use [the executable migration plan](source-migration-plan.md),
[SharePoint setup and archives](sharepoint-bootstrap.md), and
[portable security/CI](portable-ci-and-syndication.md).

## Current platform references

- [Standard SharePoint connector](https://learn.microsoft.com/en-us/connectors/sharepointonline/)
- [Power Automate licensing](https://learn.microsoft.com/en-us/power-platform/admin/power-automate-licensing/faqs)
- [Word Online (Business) connector classification](https://learn.microsoft.com/en-us/connectors/wordonlinebusiness/)
- [Planner connector and Basic plans](https://learn.microsoft.com/en-us/connectors/planner/)
- [Power Platform changes, including Dataverse for Teams](https://learn.microsoft.com/en-us/power-platform/important-changes-coming)
- [Power BI sharing licences](https://learn.microsoft.com/en-us/power-bi/collaborate-share/service-share-dashboards)

## Shared Committees and data-projection conventions — 4 December 2026

Reuse the H2 forum compiler, Decisions references and canonical F06–F16 flow
catalogue; no nine independent flow implementations. The eight NSQHS second-edition
starters and Clinical Hub are design profiles, not assertions of an adopted
committee or an accreditation requirement. Exact terms, membership, calendars,
standard edition/action applicability and bindings belong to approved private
configuration. Several forums can share a register and templates with distinct
stable identities. The common SharePoint manifest reuses the Catalogue bootstrap
compiler for optional new-site Lists and a Library with content types and columns.
Do not overwrite existing native names or allocate duplicate decision/action
registers; reconcile actual H2 resources first. Filtered views are not permissions.

Use one versioned typed projection from Lists, Library metadata and neutral
flow graphs (flow/action/edge/connection-reference identifiers; no credentials
or raw run history) to CSV, JSON and XLSX. Preserve identity, revision, source
scope, UTC watermark, missing/null semantics, data type, row count, digest and
classification. Exports remain derived, not editable authorities. Reuse existing
RIMS snapshot and flow adapters; use an approved standard connector or maintained
workbook/manual route where automated XLSX is unavailable. Prevent formula
injection in CSV/XLSX. Preserve raw values in controlled typed JSON; distinguish
absent, empty and denied. Parquet is optional premium delivery by owner convention,
not a claim the format needs a paid licence. Dataverse, Copilot and other licensed
services require explicit selection and entitlement; retain working standard routes.
Never upload operational exports to public Git. Qualify cross-format parity,
pagination, empty/missing/denied results, Unicode, version drift and restore.
