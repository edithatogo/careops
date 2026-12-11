# Agent instructions

## Portfolio engineering principles — 3 December 2026

- **SharePoint-first, premium-optional.** For applicable administrative workflows,
  select standard Microsoft 365 connectors, SharePoint Lists, versioned document
  libraries and portable recovery snapshots. Premium capabilities must be explicit,
  separately qualified and removable. Test the standard path with them absent.
  Preserve approved authoritative systems and required security/transactional
  guarantees; record exceptions and manual fallback rather than weakening them.
- **Third-party reuse before bespoke development.** Remove unnecessary work;
  compare native capabilities, standard libraries, maintained external tools,
  existing qualified dependencies and existing CareOps code. Prefer the supported,
  appropriately licensed choice with the lowest total ownership burden. Record
  material choices, compatibility, exact pins, candidate tests and rollback;
  never introduce paid or preview-only dependencies into the standard core.
- **Harness-driven development.** Before implementation, define bounded ownership,
  allowable effects, invariants and executable acceptance checks. Reuse the existing
  targeted runner and module harnesses; exercise negative paths, absent providers,
  replay, recovery and access denial. Separate mapped controls from executed
  results and source qualification from native and operational acceptance.

See [standard-suite policy](docs/standard-suite.md), [portfolio workflow](conductor/workflow.md)
and [portfolio engineering receiving work](https://github.com/edithatogo/careops/issues/377).
Existing privacy, explicit email approval and protected merge controls apply unchanged.

## Modular suite delivery — 18 October 2026

Follow [the suite delivery queue](conductor/suite-delivery.md) and
[the module profile](.careops/module.json). Apply development-first, exact-pinned
qualification and low-hanging-fruit sequencing; this supersedes stable-only
dependency wording for new candidates. Preserve working runtimes until verified
promotion, private source boundaries, current native/file ownership and existing
enterprise authority. Optional integrations never become new MVP closeout gates.

## Publication and structured documents

Keep the public-source inventory explicit. Never push the previous private
repository's history, operational exports, local evidence or enterprise account
configuration into this repository. Keep deployment bindings in private profiles.
A green source check is not native runtime or operational acceptance.

Use the non-premium maintained Word/library-column/manual route first for agendas,
meeting packs/minutes, policies, procedures, guidelines, memos and reports. Retain
Copilot structured document generation and premium Word connectors as explicitly
selected optional profiles. See docs/standard-suite.md. Use maintained
Word templates and inputs from the authoritative source. Preserve source and
template versions, included record identities, output revisions, human edits,
unresolved concerns and issued history. Verify output, repeating/optional content,
links, access and retry/recovery before replacing a working document route.
Document generation does not approve content or authorise circulation. Qualify
availability and licensing through existing routes; record a specific gap and use
a supported fallback when required. No purchase, consent or tenant change is
implied. Preserve existing object/file ownership and in-flight work.

## Suite CI/CD

Follow docs/ci-delivery-contract.md and the existing suite CI Conductor track.
Keep immutable upstream commit pins, meaningful module tests and exact hashed
candidate locks. Do not compare annotated tag objects as source commits. Keep
canary results separate from release qualification. A hosted billing refusal
means not executed; never record it as tested success/failure. Retain native
object owners, and require all current-head checks before protected merge.

## Read-only email boundary

For agent work, use only an approved read-only email CLI. Do not open a mail app,
send, reply or forward email, create or edit mailbox drafts, or change mailbox
state. Earlier send approvals do not override this direction. Do not use a real
send to test a gate. Maintaining email-capable source does not authorise native
activation or transmission; preserve existing native owners and their state.

## Current dependency execution

Use the exact repository Python pin in .python-version through a repo-local
virtual environment; do not infer it from ambient python3 or an old environment.
Qualify newest upstream dependencies, including maintained development builds,
in isolation and update declarations, hash locks, CI and runner instructions
together. All active Python build, tool, development, test and CI execution uses Python
3.15 (the current exact patch pin). Older versions are historical evidence or
synthetic test inputs only; record and fix concrete upgrade incompatibilities. Do not replace an environment underneath a live job.

The Fabric REST publisher, PBIP validation and post-refresh DAX tests use the
repository Python pin. Any use of the optional `fabric-cicd` backend requires
a hash-locked release that supports that pin. See [Power BI project delivery](docs/power-bi-pipeline.md).

## Targeted testing

Follow [targeted testing](docs/targeted-testing.md). During edits, run the smallest
affected tests and reuse unchanged evidence. The executable parent entrypoint is
`portfolio-scripts/run_tests.py`; choose explicit unittest patterns or pytest
nodes. Failure-only mode never falls back to the full suite. Full integration
and coverage gates remain mandatory at coherent integration/release milestones.
Do not add speed-only skip/xfail markers, global reruns or incompatible plugins.

## Project-owned code licensing

Use Apache-2.0 for project-owned source, active package declarations and source
distributions. Preserve third-party licences/notices, copyright attribution and
independent pinned-module terms until their own qualified promotion. Original
source documents, datasets and private evidence retain separate rights and
publication boundaries; do not rewrite historical licence evidence.

## Power Platform authoring assurance — 30 October 2026

Identify authoritative source and its generator, inspect the relevant schema and
accepted connector example, edit parsed JSON, run focused validation, review the
semantic delta, then pack affected solution releases. Preserve tested generators;
structural changes use parsed objects regardless of line count. Never replace a
working flow with guessed connector fields. Preserve unknown properties.

Use the installed qualified PAC/CLI route and already-exposed Power Platform MCP
tools. Tool visibility and local help do not qualify native permissions. Retain
workload identity pins, guarded M365 entry points and authentication ownership.
Use native UI only for a specific missing capability, rendering or human login.

The offline power-automate-profile.json is a project-owned structural profile,
with the source WDL URL/hash and explicit Power Automate extension limits. It is
not a full expression compiler. Reports distinguish pass/fail/unverified/
not_applicable and never imply native deployment readiness. Preserve exact
connection references; parameter names alone do not prove environment variables.

Keep native inputs, component maps and pack outputs private. Public maps use
sanitized sources only. Read relevant dependency XML; ignore-file conventions are
search hints, not confidentiality controls. Sync an active Canvas authoring
session before local edits and use its supported current source route, not the
retired experimental Canvas unpack format.

Do not add blanket pack/check runs to every edit. Pack affected solution releases
and compare unpacked source; cloud Solution Checker is a separate authorized
operation. Keep output/replay/recovery evidence separate from all local checks.

## Repository destination and privacy — 3 December 2026

The repository owner has confirmed PUBLIC visibility for CareOps.
The approved identity and visibility are declared in
`.careops-security/destination-policy.json`; private deployments, operational
records, personal information, secrets and private recovery history remain
outside Git. A visibility mismatch still fails closed.

Local Git transfers must use the installed managed pre-push chain and exact
offline Presidio model. Preserve Gitleaks, document reviews, all required CI
checks and the exact finding/rejection controls. Update registered checkouts
through the existing managed installer; never disable or bypass hooks.

Use the CLI for repository work. Before transfer, review the exact outgoing
bytes, paths, diff, base commit and approved public destination. Review the
entire new material, commit message and PR text for private content, secrets,
operational data and unreviewed third-party material. Record the source base,
changed paths, content identities, review outcome and limits in the delivery
receipt. Do not use a connector or direct API upload to bypass a refused guard.

Use an isolated branch and normal PR, not direct main writes, force pushes,
or unreviewed uploads. A reviewed public upstream gitlink may be added only
after source, rights, commit and inventory review; it grants no recursive
publication or execution authority. Changes
to privacy policy, scanners, review controls or branch protection require
specific owner approval; routine source authorisation is not approval.
CI is a backstop after transfer,
not proof of pre-transfer scanning. Require exact-head privacy, public-source,
security and all applicable tests before protected merge.

Review technical false positives only at exact blob/finding scope; no automatic
historical baseline, directory exemption or fabricated approval. Follow
[privacy setup and review](.careops-security/README.md); preserve in-flight work,
existing runtimes and the installed legacy chain. CI uses read-only credentials
and is a backstop after upload, not proof of pre-transfer protection.

## SharePoint declarative provisioning and import

For new native Lists/Libraries, use versioned typed JSON manifests and generated supported Microsoft Site Scripts as the reusable deployment standard. Select the existing adapter in `portfolio-scripts/standard_bootstrap.py`; use the `sharepoint-declarative-provisioning` skill. Prefer typed XLSX with a named table for human-led Lists import, and CSV/JSON for interchange. Excel type inference and formatting do not preserve native field IDs, defaults, choice constraints, uniqueness, indexes, permissions or authority. Never apply generated identities over an existing inferred schema without actual readback and a reviewed mapping or migration. Keep private bindings, real records, native receipts and generated workbook binaries out of Git. Maintain the no-native-write and no-email defaults, exact-runtime source validation and managed pre-push gate. Apply the proposed Catalogue admission policy to reusable information products: source-qualified metadata by default, owner-approved audience, no replication of operational rows, and no mandatory Catalogue runtime.

## Typed definitions and CSV compatibility

Reconcile existing CSV definitions to the source-owner contract. Prefer versioned typed JSON descriptors and structural JSON Schema; generate XLSX/CSV field dictionaries with types, constraints, provenance and explicit unknowns. Preserve original CSV consumers and hash-bound fixtures. Review provisional logical types with the owner; never infer native types, field IDs, permissions or catalogue admission. Run the typed-definition reconciliation gate and document source-only or excluded paths. See docs/clinical-data-catalogue/typed-definitions.md.

## Versioned workflow documents

Maintain standalone Mermaid (.mmd) workflow source alongside authoritative contracts and Conductor work packets. Use the versioned workflow index and manifest under docs/clinical-data-catalogue/workflows/v1.0.0 for this extension. On material changes reconcile workflow semantics and source references, update the manifest and qualify rendering and native behaviour separately. No diagram establishes an active flow, authority or deployment. Preserve other module-owned workflow inventories. Maintain versioned WireMD .wireframe.md screen sources, manifest and workflow/field links. Source checks do not establish renderer or native UX acceptance.
