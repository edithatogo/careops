# Repository protection, runtimes and ALM — 18 October 2026

> Historical planning baseline. Local Gitleaks/publication enforcement and stable project Python 3.15.0 were subsequently delivered. See [current workflow baseline](workflow-documentation.md) and the ALM track reviews; the dated audit table below is not current runtime status.

## Commission and baseline

The user commissioned incorporation and commit of this plan. This increment is
planning only: it does not publish the repository, enable hooks/CI, upgrade shared
runtimes, change authentication, move native components or deploy solutions.
The [Conductor track](../conductor/archive/ppg_repository_alm_20261018/index.md)
contains executable tasks. Preserve active lifecycle files and native writers.

The following observations were collected in the preceding read-only audit on
18 October; recheck affected state at execution rather than repeating a broad audit.

| Area | Observed state | Implication |
|---|---|---|
| GitHub | No Git remote configured; authenticated intended owner could not resolve the expected repository | Local commits are not verified GitHub publication. Missing versus inaccessible remains unresolved; do not overwrite or invent a replacement remote. |
| Gitleaks | 8.30.1 installed; no active pre-commit/pre-push hook, CI workflow or publishing-script scan gate | Installation provides no enforcement. History scan exited 1 with three apparent false positives: two fictional identity hashes and one prose match. Review exact findings before narrowly documenting exceptions. |
| Data separation | .local/private/outputs/receipts ignored and no tracked files under those prefixes | Useful protection, but not evidence that all tracked text/history is confidential-data-free. |
| Python | Default 3.11.6; python3.15 resolves to 3.15.0a8; 948 setup checks pass under that alpha | Stable 3.15 compatibility is unqualified. Passing setup checks is not full application or tenant acceptance. |
| Document utility | net10.0 target, Open XML 3.5.1 pinned with package lock; selected SDK 11.0.100-rc.1 | Pin and qualify a suitable stable SDK; do not change a shared installation during active work. |
| Other tooling | Node 26.12.0 and PAC 2.13.1 observed | These are installed versions, not a claim that every dependency is latest or supported for every operation. |
| Solution coverage | No complete reconciled component inventory; migration solution/publisher unselected | Do not claim all artefacts belong to a verified ALM solution. Existing pilot membership may differ. |
| Dataverse authentication | PAC and M365 CLI reads failed with AADSTS70043 refresh-token expiry/sign-in-frequency checks | Authentication gap, not an established permission denial. Earlier SharePoint/Graph success does not prove current Dataverse access. |

Detailed scan and attempted solution-read receipts remain private in
`.local/alm-audit-20261018/`. Never commit raw scan matches, credentials, tenant
bindings, operational policy content or exported production data.

## Priority and value

| Sequence | Task | Value / complexity | Independence and completion evidence |
|---|---|---|---|
| 1 | ALM-01 Publication protection | High / low–medium | Local first; block publication on scan failure/missing scanner and test with a harmless synthetic secret. No tenant prerequisite. |
| 2 | ALM-02 Runtime reproducibility | High / low–medium | Isolated project runtime qualification; retain working interpreter. No global upgrade or active-flow change. |
| 3 | ALM-03 Artefact inventory | High / low for local, medium for native reconciliation | Inventory existing files/receipts immediately; hold only live membership fields on authentication. |
| 4 | ALM-04 GitHub synchronisation | High / low–medium | Requires ALM-01 and explicit publication scope; verify identity/privacy and compare remote/local commit after push. No force push. |
| 5 | ALM-05 Solution coverage | High / medium | Exact target and existing rights required; no new environment, publisher or capacity assumed. Preserve existing components until migration/recovery is qualified. |
| 6 | ALM-06 Release discipline | High / medium | Version, checksums, deployment settings and recovery evidence; use scripts/manual release where supported. |
| 7 | ALM-07 Pipeline eligibility | Conditional / high | Assess only after repeated releases justify it; absent premium/Managed Environment/admin rights defer pipelines alone. |

This priority is for repository/ALM work, not a stop on the existing low-complexity
queue/navigation/measurement work. ALM-01 precedes any GitHub publication; neither
native solution enumeration nor a full pipeline is a prerequisite for local value.
Keep one automation and one workflow/template increment, and do not interrupt an
in-flight native operation. ALM-04 may proceed independently of native ALM-05.

## Publication protection

Use installed Gitleaks with a versioned configuration, staged-content pre-commit
check, pre-push/history check, CI and a fail-closed gate in the existing publishing
script. Inspect existing hooks first and compose rather than overwrite them.
Document hook installation for each clone; local hooks are bypassable, so do not
claim a local hook alone is an enforced server policy. Verify available GitHub
branch/ruleset and secret-scanning controls rather than assume private-repository
plan entitlement. CI runs after upload and therefore cannot alone prevent release.

Review the three findings against exact historical content; use narrow rule/path/
fingerprint exceptions with rationale, never whole-directory suppression or an
unreviewed baseline. Test rejection of a synthetic credential-shaped fixture and
acceptance of the documented fictional hashes. Keep real matches private.

Add a separate tracked-file and history review for personal data, confidential
policy text, tenant URLs/IDs, operational receipts and binary documents. Gitleaks
is not a general confidentiality/DLP guarantee; .gitignore does not untrack files
or remove historical content. Never rewrite history or rotate credentials merely
because a detector flags text; confirm the finding and use a scoped recovery plan.

## Runtime policy

Prefer stable supported releases with explicit project selection, lock files and
recorded qualification. Python 3.15.0 stable was released 9 October 2026; the local
3.15 alpha is not that release. Qualify stable 3.15 in isolation, run setup plus
representative offline importer, reporting, template and lifecycle tests, and
retain the existing minimum-supported contract until compatibility is proven.
Do not run tests that can mutate tenant data under the label of a runtime check.

Pin a stable SDK compatible with the net10.0 utility and use locked dependency
restore. Assess updates for compatibility/security and value, not newest-version
count. CLI versions/auth caches and shared Node/.NET/Python installations are
shared operational dependencies; coordinate before changing them. Preserve the
current known-working versions and precise rollback instructions.

## Artefacts and solution boundary

Inventory logical artefact, kind, owner, environment alias, source path, native
identity reference (private), solution membership/evidence date, dependencies,
deployment method, runtime state, version/hash and recovery method. Distinguish
local source, deployed definition, saved output and accepted runtime behaviour.
Reuse the workspace manifest and existing receipts rather than build a second
operational registry. Report unknown membership explicitly.

Eligible Power Platform flows/apps, connection references and environment-variable
definitions belong in a cohesive PPG solution where supported. Reuse an appropriate
existing publisher/solution after exact-target verification; avoid one solution per
flow or a cross-project catch-all. Separate solutions only for real ownership or
independent release boundaries. A solution is not an archive of every project file.

SharePoint lists/libraries/views, Teams navigation, document templates and content
need separately versioned provisioning/configuration and recovery coverage.
Operational records and confidential documents remain in approved Microsoft storage;
Git contains sanitised schemas/scripts/templates, not real policy packages.
Solutions do not contain Dataverse table data. Record references to externally
owned source/publication systems; never migrate or write the upstream register.

## Authentication, release and governance

Follow [the qualified CLI route](operating-context.md#cli-first-route--18-october-2026).
Reuse intended-account sessions and supported app/tenant/flow mappings. Coordinate
shared authentication renewal with active writers. For supported verification
URL/code steps use the internal browser; password/MFA/new consent remain with the
user. Never transfer tokens or cycle app IDs around access-policy denials.
After renewal verify identity and exact target before enumerating solution
components. An unavailable Dataverse route holds native reconciliation only.

Use unmanaged development source and managed releases to nondevelopment targets
where the actual environment/licence arrangement supports that model. Keep unpacked
sanitised source in Git, immutable versioned build artefacts in approved storage,
and private target values outside Git. Connection references are transportable
bindings, not portable credentials; verify target ownership and connections.

Each release records commit, solution/version, component inventory, source/build
hashes, dependency order, configuration, deployment receipt, smoke/readback evidence
and recovery procedure. Reconcile drift before importing. An import success is not
end-to-end acceptance. A previous solution import is not automatically a safe rollback:
check component removals, schema/data consequences and recovery first. Keep issued
history and human edits intact. Technical release is separate from policy approval.

Record accountable solution/connection owners and backup support arrangements
without assigning people or creating service accounts by inference. Use existing
least-privilege roles and DLP settings; document gaps without granting rights.
Revalidate external connectors, licences and ordinary-user access for affected changes.

Native pipelines are conditional: Microsoft documents premium use rights for
Managed Environments and requirements for pipeline target environments. No new
Managed Environment, licence, consent or pipeline-host provisioning is commissioned.
Use qualified export/unpack/pack/import scripts and deliberate release receipts
where available; defer a large ALM Accelerator/CoE deployment until justified.

## CLI coverage for remaining work

| Work | CLI boundary |
|---|---|
| Queue fields/views/filter formatting, metadata and configuration | Implement and read back through qualified CLI; visual usability remains separate |
| Follow-up calculations/previews, measures and observation templates | Fully CLI-capable using existing inputs; no sending implied |
| Provenance/edition-link checks and missing-data analysis | CLI-capable; authoritative currency remains a human judgement |
| File/version inventory, exports and copied-fixture byte recovery | CLI-capable; preserve originals and actual output links |
| Flow definitions/runs/recovery | Qualified CLI operations; inspect native output when required |
| Solution inventory/export/unpack/deploy | CLI-capable after target auth/permission and supported-operation qualification |
| Word rendering/editability and ordinary-user navigation | Native UI/user evidence required alongside CLI |

## Official sources checked 18 October 2026

- [Python 3.15.0 stable release](https://www.python.org/downloads/release/python-3150/)
- [Gitleaks](https://github.com/gitleaks/gitleaks)
- [Microsoft solution concepts](https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm)
- [ALM basics](https://learn.microsoft.com/en-us/power-platform/alm/basics-alm)
- [Pipelines, licences and deployment limits](https://learn.microsoft.com/en-us/power-platform/alm/pipelines)

## Current qualification

Use existing source inventory and locked tools to validate the package. Verify the private export revision, exact bindings and target environment separately before native work. Preserve stopped flows, existing operators, runs and recovery journals. The deployment's dated receipts include the measured scopes of the separate read and recovery cases.


## Retained deployment evidence

<a id="developer-managed-target-boundary-qualified--22-october-2026"></a>
<a id="disposable-developer-copy-binding-boundary--22-october-2026"></a>
<a id="isolated-managed-configuration-deployment-qualified--22-october-2026"></a>
<a id="isolated-target-binding-and-one-connected-output-qualified--22-october-2026"></a>
<a id="maximum-alm-route-under-observed-rights--22-october-2026"></a>

The dated installation record and exact selected-row receipts are retained with the deployment evidence. Follow this plan for the reusable contract and task sequence.
