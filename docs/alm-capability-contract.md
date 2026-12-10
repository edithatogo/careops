# CareOps ALM capability and deployment contract

**Contract version:** 1.0 candidate — 3 December 2026. **Status:** proposed, not native qualification or deployment authority. Integrate with the existing S4 deployment separation, PVR, PAC-01–06, MS-ALM and Power BI delivery lanes. Do not introduce a second deployment engine or duplicate the existing deployment envelope and native settings schemas.

## 1. Public-first source authority

The reusable, rights-cleared CareOps repository is the sole upstream authority for generic source. New reusable features, fixes, schemas, components, tests, workflows, generic analytics, and installation tools **must** be developed in that repository through the reviewed pre-transfer and protected PR route. Private deployment projects consume immutable, verified upstream releases; they do not maintain divergent copies of generic source or push private history upstream. An institutional requirement that warrants a generic change becomes a sanitised upstream issue and synthetic regression, then a released upstream change and a private version upgrade. No reverse dependency, credentials or private repository discovery in public CI.

The private institution-controlled repository owns environment selections, authorised binding files, permitted institutional policies/branding, site provisioning overlays, institution-specific analytic projects (including their affiliation selection, report instances and research protocols), and approved promotion workflows. Generic harvesting, normalisation, deduplication, bibliometry, calculation, report schemas, Power Query components, and workflow implementations stay upstream. Public examples are fictional, with retained legitimate third-party attribution. Institution-specific datasets and real outputs stay in approved data stores, not Git by default. Apache-2.0 applies to project-owned rights-cleared source; preserve third-party licences and provenance. Existing publisher/schema identities remain stable, including approved legacy compatibility exceptions.

Use the existing `portfolio/deployment-profile.schema.json` and module-native contracts. In addition to the selected source commit, a deployable release must have a verified module version, artifact digest, source-to-artifact provenance, dependencies and settings contract version, acceptance and rights evidence. A source selection envelope is not a release or a native approval. Resolve relative binding references only inside the approved private root; reject path escape, symlink, duplicate or undeclared bindings, missing or stale release settings. Keep actual bindings and diagnostic values private. Credentials and tokens reside in the approved identity/secret store, not either Git repository.

## 2. Capability disposition

For each selected module/environment, record each applicable capability as REQUIRED, CONDITIONAL, NOT_APPLICABLE or DEFERRED with a reason, owner, licensing/permission decision, exact source/artifact and acceptance receipt. REQUIRED means must be qualified before that module is released/deployed; CONDITIONAL becomes required if the selected architecture or environment uses it. NOT_APPLICABLE requires rationale; DEFERRED is not qualified. A missing feature or entitlement never silently passes. The following rows establish minimum dispositions, not claims that features are implemented.

| ID | Capability | Standard M365 | Premium / native solution | Acceptance contract |
|---|---|---|---|---|
| ALM-01 | Git source, protected PRs, exact source inventory | Required | Required | Reviewed pre-transfer scan, exact commit, independent review, required checks, receiving-main receipt. Public CI receives synthetic inputs only. |
| ALM-02 | Solution-aware authoring, preferred solution, owned publisher and component naming | Conditional | Required | Native components in the intended solution, stable logical IDs/prefix and unique names; no blind GUID or publisher changes. Document legacy exceptions. |
| ALM-03 | Solution segmentation, dependency inventory, independent release | Conditional | Required | One module/package owner; shared solution only for actual dependency. Validate dependency closure, versions, absent optional modules and standalone installation. |
| ALM-04 | Unmanaged development; managed downstream solution artifacts | Conditional | Required | Exact inventory, pack/unpack equivalence, managed artifact supported by native source/export and actual import test; scaffolds not described as complete solutions. |
| ALM-05 | Native update/upgrade/patch, layers, managed properties | Conditional | Required | Distinguish update from deletion-capable upgrade. Inspect dependencies, layers and removal impact; rehearse data-safe upgrade/recovery before activation. Private extension layer only where supported. |
| ALM-06 | Environment variable definitions, supported data-source variables, connection references, deployment settings | Required typed private profile for standard connectors; native where applicable | Required | No populated current-value export or target resource binding in public source. Generate neutral settings via PAC where supported; exact logical references, types, connector mapping, target connection identity and owner. Refuse missing, stale and invalid bindings; no secrets in settings files. |
| ALM-07 | Solution-aware parent/child flows, connector and custom connector contracts | Conditional | Conditional | Explicit input/output schema, connector dependency and permissions, error handling/idempotency, DLP classification, no hardcoded target endpoints. Test disabled features and no side effects. |
| ALM-08 | PAC CLI, SolutionPackager and qualified Canvas source round trip | Conditional | Required | Reuse PAC-02/04 exact tool pins, pack/unpack and compare component graphs. Unpack MSAPP before scanning. Qualify actual supported source format; no silent component loss. |
| ALM-09 | GitHub Actions and optional Azure DevOps Build Tools | Required GitHub offline checks | Required one qualified build path | Reuse pinned action and CLI versions, least privilege, locked toolchain, reproducible/digest-bound output, signed attestations when supported. Optional second backend must demonstrate parity; no duplicate mandatory CI. |
| ALM-10 | Native Git integration | Conditional | Conditional | Developer environment only, controlled staging/sanitisation before public transfer, branch-based review. No direct maker push of unreviewed native exports or private binding state to public Git. |
| ALM-11 | Native Power Platform pipelines and host; GitHub private promotion alternative | Conditional | Conditional | Use native pipeline where entitled and appropriate, with same artifact promoted in order through target stages. Pipelines are not cross-tenant; use private approved CLI/CI route where needed. Link pipeline export to the accepted upstream artifact/source, refuse drift. Do not operate two competing promotion engines. |
| ALM-12 | Delegated deployment, gated extensions, deployment approval/readback | Required approved private identity and gate | Required | Explicit stage approval, service principal only where supported, connector-specific identities/roles and expiry; no public runner credentials or untrusted PR on private runner. Pre-export and pre-deployment checks where supported. Existing explicit human email approval is separate. |
| ALM-13 | App/flow checker, Solution Checker and managed environment checker enforcement | Conditional | Required platform quality review | Run offline static checks first. Only sanitised, separately approved payload may reach Checker; severity disposition and exceptions bound to exact artifact. No claim from skipped Checker. |
| ALM-14 | Synthetic functional, integration and UI tests; optional native test tooling | Required | Required | Existing pytest/Pester/SDK, property and negative controls; use Test Studio/Test Engine or equivalent when qualified. Two fictional deployments, equivalent business logic and different target bindings; denied access, missing bindings, retries, rollback and no live writes. |
| ALM-15 | Environment strategy, routing, environment groups/rules and managed environments | Conditional | Conditional | Distinct development, test/UAT, production (and pipeline host if used); entitlement, region, tenant policy, isolation, security groups, capacity and non-default production target verified privately. Do not treat premium features as baseline Standard requirements. |
| ALM-16 | DLP, connector policy, security roles, app sharing, least privilege | Required approved policy | Required | Tenant owner confirms approved connectors/identities, role matrix, access boundaries, audit and restricted export. Check app/flow activation, policy denial and no cross-institution binding. No assumed tenant permissions. |
| ALM-17 | Secret management, identity, cert/credential rotation | Required | Required | Use approved secret vault/identity; Key Vault references where entitled and supported; no passwords, tokens, actual tenant metadata, or bound packages in public source/logs. Validate secret/reference availability without printing values. |
| ALM-18 | Configuration/data migration, reference data, retention and backup/restore | Required | Required | Solutions are not ordinary record backups. Use approved data migration/readback only; synthetic replay, row/key counts, schema mapping, recovery and restore tests. Never infer safe rollback from re-import alone. |
| ALM-19 | SharePoint Lists/Libraries/columns, site scripts/PnP and standard connectors | Required when SharePoint is selected | Conditional | Reuse existing descriptors, provisioning and source ownership; idempotent create/update/readback, safe private bindings, JSON canonical export; CSV/XLSX supplementary, Parquet optional premium; preserve document content/version/metadata separately. |
| ALM-20 | Power BI/Fabric, PBIP/PBIR/TMDL/M/DAX, deployment pipeline, parameters | Required when reporting selected | Conditional | Reuse #370/MS-ALM offline validators, pair report/model references, source parameters, refresh/connection roles; private workspace promotion and refresh approval. Native Power Platform pipelines do not replace this route. Optional Fabric backend only on qualified entitlement and parity. |
| ALM-21 | Release metadata, SBOM/NOTICE, version, digest, provenance, package settings | Required | Required | Existing PAC-03A/03B/05 release handoff, immutable per-module artifact and exact source pin, dependency/rights evidence and independent acceptance. Verify digest before deployment and readback after. |
| ALM-22 | Deployment monitoring, drift detection, audit and recovery | Required | Required | Private deployment receipt and installed component/version, configuration drift, failure/refusal, recovery rehearsal, run ID, approval and rollback decision. Reconcile changes upstream instead of editing production. |
| ALM-23 | Optional premium features (Dataverse, Copilot, AI Builder, custom connectors, premium formats) | Not applicable unless selected | Conditional | Explicit selection, licence and data policy; separate optional extension; default disabled; no new prerequisite for standard path or production authorisation. |
| ALM-24 | Historical privacy, confidentiality and publication rights | Required | Required | Existing DEID/PVR/R00 evidence, exact historical and current scope, artifact inspection, no raw findings in public issue/PR/log. Source clean is not history clean. No blanket exemption. |

## 2A. Private capability-disposition preflight

The existing deployment envelope stays version 1. An optional private sidecar
binds all 24 capability decisions to the exact validated profile, including its
stage, source commit, selected modules/extensions and binding-file references.
It contains `schemaVersion: 1`, `profileSha256` (SHA-256 of the canonical
profile JSON, UTF-8, sorted keys, compact separators) and `modules`. The latter
must name exactly the selected modules. Each module has `artifactSha256` and
`capabilities`, keyed by ALM-01–24. For each capability supply `disposition`
(`required`, `not-applicable`, or `deferred`), `status` (`qualified`, `pending`,
`blocked`, or `not-applicable`), a nonempty bounded `ownerRole` and `reason`, and
`receiptSha256` (nonzero SHA-256 for a qualified declaration; otherwise null).
Resolve conditional applicability before recording these dispositions. For a
selected native Dataverse extension the solution-specific controls ALM-02–05,
08 and 13 are required; selecting other premium features does not implicitly
require Dataverse. Always require the source controls ALM-01, 09, 14, 21 and 24;
for a non-local deployment also require ALM-06, 12, 16–18 and 22. ALM-19/20
are required when the selected architecture uses SharePoint/reporting, as
decided by the native owner. An optional deferred capability is not qualified.

Run the existing `portfolio-scripts/validate_delivery.py` command with
`--deployment-profile`, `--expected-source-commit` and `--alm-dispositions`
using an approved private checkout. Missing required qualifications, invalid
receipt references, unknown/missing capabilities and stale profile digests are
refused without printing private values. This checks declaration completeness
and consistency only; it does not authenticate evidence, inspect artifact bytes,
verify rights, resolve private bindings, or authorise deployment. Independently
match every claimed artifact/receipt digest to the existing qualified release
and owner approval evidence before native use. The optional preflight does not
replace PAC-05 or any existing mandatory controls.

## 3. Stage and acceptance contract

1. **Development:** upstream work on isolated feature branches with fictional fixtures and qualified pre-transfer review; maker export is a quarantined candidate until sanitised. Native owner confirms component inventory and identity. Use one declared module authority.
2. **Build:** use the existing dependency-aware checks and full coherent integration gates. Parse XML/JSON/YAML/Power Fx/M/TMDL; test expected component graph, neutral settings and absent optional modules. Produce immutable per-module release evidence, independently reviewed; no automatic public publication of generated native assets.
3. **Private selection:** pin a reviewed source revision and exact released artifact; validate selection and entitlement. Resolve only selected module binding files inside the private approved root. Reject unknown environment or identity, missing mappings, stale contract or digest mismatch before write.
4. **Fictional development/UAT:** verify separate RIMS and PPG cases, readback, permissions, data isolation, upgrade and failure recovery; no clinical or employee records, live email or automatic activation. Native test operation requires separate owner authority.
5. **Production:** use the approved private promotion path and same tested artifact; no build from private fork, direct production edits or unapproved feature activation. Validate actual stage, role, connections, DLP, backup/recovery, changes and approval immediately before operation. Retain restricted receipt and publish only safe aggregate status.

## 4. Migrate existing pre-operational infrastructure

No deployed operational use is assumed from the owner's direction; verify each target and external dependency with its native owner. Inventory every existing provisional flow, app, report, solution, site/list/library, configuration artifact, draft release, branch and historical institutional analysis. Classify portable source vs private overlay vs authoritative operational data vs third-party rights. Preserve component identities and exact source provenance. Stage a fictional private repository first; verify its access, retention and secret policy. Copy only approved rights-cleared institutional files and bindings via the qualified private route; verify receipt and functional equivalence before removing the institutional copies from reusable source. Do not copy private Git histories, retain duplicate source authorities, delete original assets, activate flows, change tenant resources or rewrite history in this migration. After private receipt and tested upstream reference, remove eligible public copies through normal review; assess previous disclosures separately. For real native resources, only change/recreate/retire under individually scoped owner-approved change control, with readback and recovery. Existing legacy identifiers stay unless a separately qualified identity migration is necessary.

## 5. Receiving integration

- The privacy foundation (#384) and deployment selection (#408) have been received. Current main requires the installed managed CLI pre-transfer chain, exact destination readback and normal protected integration. No connector upload is an alternative to that guard.
- Continue #408/S4 deployment separation and #388/MS-ALM on their existing stacks; reconcile #386/PAC-02 and #395/#397/#399/#401 release qualification and #370 reporting. Do not open a competing schema or CI workflow. Reconcile this contract's ALM-01–24 dispositions against the existing tracks, with one evidence owner per item.
- DEID-00 is evidence collection/triage, not a clearance certificate. Keep PVR-02/R00.08 restricted scope and unresolved cases open until terminal or explicitly accepted held dispositions, all coverage accounted, and independent review. Do not put private triage receipt details in this public contract.
- S4.2–4: verify private owner/access, prove fictional profiles, qualify release handoff, migrate existing authorised overlays, then retire duplicates. Establish institutional analytics separation in the existing RIMS owner lane. No native or repository administration action authorised by the contract itself.

## References

- [Microsoft ALM overview](https://learn.microsoft.com/en-us/power-platform/alm/overview-alm)
- [Solution lifecycle and publisher](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm)
- [Component dependencies](https://learn.microsoft.com/en-us/power-platform/alm/dependency-tracking-solution-components)
- [Solution layers](https://learn.microsoft.com/en-us/power-platform/alm/solution-layers-alm)
- [Deployment settings](https://learn.microsoft.com/en-us/power-platform/alm/conn-ref-env-variables-build-tools)
- [Dataverse Git integration](https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview)
- [Power Platform pipelines](https://learn.microsoft.com/en-us/power-platform/alm/pipelines)
- [Gated extensions](https://learn.microsoft.com/en-us/power-platform/alm/extend-pipelines)
- [Delegated deployments](https://learn.microsoft.com/en-us/power-platform/alm/delegated-deployments-setup)
- [GitHub Actions](https://learn.microsoft.com/en-us/power-platform/alm/devops-github-available-actions)
- [Environment strategy](https://learn.microsoft.com/en-us/power-platform/guidance/adoption/environment-strategy)
- [Environment groups](https://learn.microsoft.com/en-us/power-platform/admin/environment-groups)
- [Dataverse backup and restore](https://learn.microsoft.com/en-us/power-platform/admin/backup-restore-environments)
- [Fabric deployment pipelines](https://learn.microsoft.com/en-us/power-bi/create-reports/deployment-pipelines-process)
