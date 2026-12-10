# Microsoft ALM and agent skills continuation — 3 December 2026

Status: proposed plan only. Source/runtime/native qualification remains open.
Parent: [suite CI/CD](index.md). Receiving base: `28d03a7a239fbafcd2b129ac7432705858cfeb66`.
Dependency: PR [#384](https://github.com/edithatogo/careops/pull/384) must
pass its current-head protected checks and be received first. This plan
candidate is stacked on the reviewed public destination policy, not authority
to merge or deploy before that policy is qualified.

## Scope and principles

SharePoint-first, premium-optional; third-party reuse before bespoke
development; harness-driven development. Use the existing module owners,
qualified source/tenant routes and shared suite harness. Ubuntu-first; choose
Windows only for an upstream tool that actually needs it. Use synthetic fixtures
only in public source, no real operational data, credentials, tenant identifiers,
private evidence or source history. Preserve all existing checks, the Python
3.15.1 pin, source inventories, privacy review controls and protected merges.
Do not imply native or operational acceptance from an install, version print,
help command, static lint, source test, or pinned skill.

## Reconcile before changing code

- PR #383 admitted the Frontier quality gate, superseding closed unmerged
  #369. Reuse the canonical `portfolio/power-platform-alm.json` inventory
  and scorer. [#386](https://github.com/edithatogo/careops/pull/386) at
  `77d56662dcfbe1beb26845a751fbd5d367caa48b` owns PAC-02, the
  offlineQualification roots, Costing package parity and content-aware
  round trips. Preserve PAC-01–06. Do not introduce a second solution inventory
  or quality scorecard. Keep Approve scaffold distinct from native readiness.
- [#370](https://github.com/edithatogo/careops/pull/370) at
  `2c14fe8ff2f22ed2121051c5aab10d09169dd6bc` owns Power BI release,
  TE2/BPA, PBIR Inspector, DAX, publisher and native evidence. It is draft
  and not mergeable on its inspected base. Reconcile its source, privacy
  controls and pinned reusable workflows without losing qualified code.
  **Required correction before admission:** absent or empty automatic target
  must mean no deployment. Gate dev as well as UAT/prod on explicit approved
  selection; prove unset, invalid, dev-only and protected production cases
  without native credentials or actual publishing. Default manual dev is
  not permission to write. Preserve existing protected environment and
  workload-identity boundaries. Keep the REST publisher until a compatible,
  locked SDK demonstrates equivalent behavior on the pinned runtime.
- RIMS already contains PnP provisioning and M365 discovery routes. PPG
  and Clinical Hub contain guarded M365 clients. Finance has a pbi-tools
  what-if strategy; qualify the missing hosted tool path rather than create
  a second deployment pipeline. Process already records five Microsoft/PnP
  skill source commits. Migrate to shared root pins only after provenance,
  host discovery and optional use are independently proved.
- Other concurrent source lanes retain their owners. The shared plan is
  additive in this continuation; it does not edit either existing PAC/PBI
  plan or source branch. Recheck exact main and active PRs before each
  implementation or merge.

## Candidate tools and ownership

| Tool | Disposition and acceptance |
| --- | --- |
| [PnP PowerShell](https://github.com/pnp/powershell) | Extend existing SharePoint provisioning and readback; exact module and host, synthetic idempotency, drift, recovery, denied-access checks; no native writes. |
| [CLI for Microsoft 365](https://github.com/pnp/cli-microsoft365) | Consolidate RIMS/PPG/Clinical Hub read clients on compatible qualified pins; avoid new REST wrapper when upstream supports operation; retain workload scope and auth. |
| [fabric-cicd](https://github.com/microsoft/fabric-cicd) | Optional deployment backend. Existing #370 lock records incompatibility of 1.4.0 with 3.15.1; preserve REST until compatible lock and functional parity. |
| [Fabric CLI](https://github.com/microsoft/fabric-cli) | Optional discovery, inspection and readback; qualify exact executable and metadata with local controls. |
| [Tabular Editor CLI](https://github.com/TabularEditor/CLI) | MIT-licensed skill only; executable preview/licence qualification separate. Do not require trial or paid-only software. |
| [Microsoft TOM](https://learn.microsoft.com/en-us/analysis-services/tom/introduction-to-the-tabular-object-model-tom-in-analysis-services-amo) | One reviewed locked NuGet dependency, supported .NET host; offline metadata validation. |
| [TMDL serializer](https://learn.microsoft.com/en-us/analysis-services/tmdl/tmdl-overview) | Same TOM package/lock, official parser and round-trip controls; no bespoke grammar. |
| [Tabular Editor 2](https://github.com/TabularEditor/TabularEditor) | Reuse #370 rule set and Windows qualification; valid model and deliberate BPA failure. |
| [pbi-tools](https://github.com/pbi-tools/pbi-tools) | Retain Finance CLI; verify exact distribution, AGPL-3.0 obligations and source-only what-if parity. |
| [Pester](https://github.com/pester/Pester) | Qualify exact PowerShell testing module; run existing positive/negative fixtures. |
| [PSScriptAnalyzer](https://github.com/PowerShell/PSScriptAnalyzer) | Qualify exact analyzer package, known-bad control and real selected scripts; no finding suppression. |
| [Power Query language services](https://github.com/microsoft/powerquery-language-services) | Reuse published parser/services with one locked npm profile and malformed M control; no hand-written parser. |
| [Power Platform Actions](https://github.com/microsoft/powerplatform-actions) | Existing official GitHub integration. Marketplace listing is the same tool. Expand after exact action/PAC parity; never duplicate installed engine. |
| [Microsoft Fabric Skills](https://github.com/microsoft/skills-for-fabric) | Shared optional skill submodule, not deployment authority. |
| PAC | Keep working 2.13.1; qualify 2.16.1 independently in existing PAC-04 lane with #386 scorer. |
| PACX | Retain Approve qualified fork and boundary; no replacement for a native refusal. |
| [Power Platform Build Tools](https://github.com/microsoft/powerplatform-build-tools) | Optional Azure DevOps 2.0.162 profile, installed extension/task/PAC readback and manual offline pack/unpack. No automatic pipeline registration or enterprise provisioning. |
| [Power Platform CLI Wrapper](https://github.com/microsoft/powerplatform-cli-wrapper) | Upstream reference to shared action/task semantics, not another direct runtime dependency. |

Terraform Power Platform, Terraform Fabric and Microsoft365DSC remain
conditional/deferred until an owned infrastructure/configuration need and
separate scope are demonstrated; no tenant-wide administration in core.

## Work packages

| ID | Implementation | Acceptance and sequence |
| --- | --- | --- |
| MS-ALM-01 | Receive this plan, reconcile existing source and owners. | Protected plan merge after #384; exact current main and inventory. |
| MS-ALM-02 | PnP/M365 shared pins and existing client consolidation. | Qualified locked tools; positive/negative source controls; retain module contracts. |
| MS-ALM-03 | SharePoint descriptor/site-script compiler, list and document readback/versioning, backup/recovery. | Invented records only; idempotent apply, drift, partial failure, restore, denied access; native owner approval separate. JSON portable representation; CSV/XLSX supplementary, not full-fidelity document backups. |
| MS-ALM-04 | Finance pbi-tools gap; TE2 plus TOM/TMDL validation with #370. | Exact tools; actual supported source parse/round trip; malformed control. |
| MS-ALM-05 | BPA, Power Query M, model/report binding, DAX checks. | Reuse #370 checks, npm lock, real negative cases; source parse not refresh. |
| MS-ALM-06 | Eight immutable optional skill gitlinks, root routing and attribution. | Separate PR after plan merge; verify licence, exact Git tree, inventory, host discovery. No copied upstream code or recursive checkout. |
| MS-ALM-07 | fabric-cicd and fab; optional publisher/readback parity. | Exact package/runtime/source, synthetic parameter/failure/recovery; retain one publisher. |
| MS-ALM-08 | Protected native acceptance. | Explicit approved site/workspace, readback and identity; no live test or writes authorised here. |
| MS-ALM-09 | PAC/Actions/Build Tools; reuse PAC-01–06. | See detailed tasks below; coordinate #386. |
| MS-ALM-10 | Conditional infrastructure assessment. | No provider or tenant policy until independently scoped and approved. |
| MS-ALM-11 | Pester/PSScriptAnalyzer for existing PowerShell. | Package integrity, real pass/fail controls; existing checks stay until parity proven. |

### MS-ALM-09 details

1. Reconcile observed root and retained standalone Actions routes; do not
   count nested workflows as active root executions. Use exact action and PAC
   pin inventory, including PAC-02 and the current source scorer.
2. Review the two previously observed action revisions:
   `59c0b2abadc26618ca914c689ab9dc399da4d6bb` (v1.9.2)
   and `6e91314a9c6e694ea5c894fe8c40e09d73aa892b`.
   Keep PAC override 2.13.1 until parity with a newer candidate is demonstrated.
3. Qualify [PAC 2.16.1](https://www.nuget.org/packages/Microsoft.PowerApps.CLI.Tool/2.16.1)
   with exact package integrity, supported runtime and same source roots/
   variants using the existing scorer. No ambient executable shadowing or
   unverified runtime downgrade.
4. Replace redundant pack/unpack logic only after parity; retain the Costing
   selector, Decisions package identity, module-specific tests and refusal.
5. Add missing package-version, exact package-byte/settings/SBOM receipts,
   not another scorer or mandatory native gate.
6. Checker, who-am-i, import/export, publish, upgrade, recovery and other
   native routes need explicit approved scope and identity. No ordinary
   public PR may authenticate or publish; keep logs and outputs bounded.
7. Qualify optional Azure DevOps Build Tools 2.0.162, source commit
   `2bae6ceee921e16177ed1718f8b8c9831810ce19`, bundled PAC 2.14.1.
   An @2 task selector is not an immutable extension pin. A manual
   offline pack/unpack example is not hosted qualification; do not enable
   a service connection or register a pipeline without separate authority.
8. Inspect shared CLI Wrapper source
   `e6d3ef0d40b9f18b19951b851128a112bb18ba22` for compatibility;
   no third installer, vendoring or premium dependency.

## Exact upstream skill candidates

All eight commits and listed licence files were read at the exact revisions.
Selected SKILL.md paths were verified in complete upstream Git trees.
The license references below describe the skill source, not the tool binary
or independent third-party content. Do not run upstream code merely because
it is pinned.

| Root path under .agents/plugins/ | Repository | Exact gitlink | Licence |
| --- | --- | --- | --- |
| dataverse-skills | microsoft/Dataverse-skills | `1966192f0bee20216f1b58cf11f8b0c4b0e3edb8` | MIT, LICENSE |
| power-platform-skills | microsoft/power-platform-skills | `aed70bfca39805db167e6bf08364d8bf55c49592` | MIT, LICENSE |
| skills-for-fabric | microsoft/skills-for-fabric | `bc42aaf734771bf752c1d7082dd91e5a6ca72b9f` | MIT, LICENSE |
| microsoft-skills | microsoft/skills | `2130750147dee0311215099ddf36647ba1e0f006` | MIT, LICENSE |
| cli-microsoft365 | pnp/cli-microsoft365 | `41515e723c0ce7dafb33245178681a037ee30e32` | MIT, LICENSE |
| fabric-cli | microsoft/fabric-cli | `2c58d3519b7b828a01ead3e4273fb530177f6df6` | MIT, LICENSE |
| tabular-editor-cli | TabularEditor/CLI | `d63412d846e1b586cd62c15b2aeb713f0dce6753` | MIT, skills/te-cli/LICENSE only |
| pnp-powershell | pnp/powershell | `928edb67fe6a2ac03d20c9d57beebbe97ea15dcc` | MIT, LICENSE |

Keep original Conductor and Sim gitlinks. Use real mode-160000 entries and
`.gitmodules` with update = none, no floating branch, and exact source
inventory. PnP includes a nested gitlink: do not recurse. Candidate skill
pins are not binary versions or evidence of an agent host loading them.
Use existing root skill routing and selected explicit checkout only. Inspect
third-party text as untrusted and respect source, licence, approval and
native boundaries. PnP's permissions and WhatIf skills are for source
auditing, not permission to administer a tenant or assume dry-run safety.
Retain upstream attribution and existing module provenance until successful
migration; do not remove historical copies before parity.

## Delivery and evidence

Receive in small separately reviewable increments: plan; skill pins and
source routing; PowerShell/PnP/M365 qualification; offline semantic-model
and Power Query gates; optional Fabric and PAC integration. Reconcile with
existing PAC/PBI owners rather than competing changes. Use existing
`harness/Test-Harness.ps1`, focused parent tests and existing CI contracts.
Pin package/runtime/source versions and integrity, record exact selected
input/output and failure cases. Keep normal PR checks required, no new
always-on expensive duplicate check. For each increment retain actual
current-head checks, review disposition, protected merge and receiving-main
readback. Distinguish proposed, source-admitted, runtime-qualified, native-
qualified and operationally accepted. Do not mark completed from documentation
or candidate artifacts. Keep pending failures and optional host limits explicit.

Current reconciliation notes: PAC-02 comment
[7374837592](https://github.com/edithatogo/careops/pull/386#issuecomment-7374837592);
Power BI receiving review
[7374838629](https://github.com/edithatogo/careops/pull/370#issuecomment-7374838629).
No tenant, email, deployment, credentials or repository protection changes.

## PowerShell source qualification candidate — MS-ALM-02/11

The optional shared entry point is [Test-MicrosoftPowerShell.ps1](../../../harness/Test-MicrosoftPowerShell.ps1), with
[synthetic controls and maintained-source tests](../../../harness/tests/MicrosoftPowerShell.Tests.ps1).
Use a clean, network-disabled process and review exact PowerShell, Pester,
PSScriptAnalyzer and PnP module packages, complete dependency integrity and
supported host before execution. Invoke from the root with
`pwsh -NoProfile -File harness/Test-MicrosoftPowerShell.ps1` and the four
mandatory exact version parameters. The script does not install modules,
authenticate, dot-source application code or invoke PnP cmdlets. It checks
actual imported versions, an intentional Pester failure, native parser and
analyzer controls, seven maintained scripts and statically named PnP command
metadata. Any absent command, parser error, analyzer finding or skipped test
blocks candidate qualification. No suppressions or parallel required gate.

The selected PnP source tree does not expose the RIMS indexing command.
Issue [#391](https://github.com/edithatogo/careops/issues/391) records the
existing owner handoff and expected list-scoped property readback. No native
script has been changed or run. Static discovery is not actual permission,
parameter-set or idempotency qualification. Current candidate source has not
been executed in PowerShell; exact module/runtime locks, real execution,
finding remediation and protected acceptance remain open.

## Azure DevOps Build Tools candidate — MS-ALM-09.7

[Manual offline profile](../../../portfolio/azure-devops/powerplatform-offline.yml)
uses the v2 tool installer, pack and unpack tasks against the existing Approve
unmanaged scaffold. The selected source, task names and inputs were checked
against the [official task documentation](https://learn.microsoft.com/en-us/power-platform/alm/devops-build-tool-tasks)
and Build Tools v2.0.162 source
`2bae6ceee921e16177ed1718f8b8c9831810ce19`. No pipeline, Azure DevOps project,
service connection or source mirror has been registered. No native import,
checker, publishing or artifact upload is included.

The profile is deliberately optional and not a GitHub Actions workflow.
A future authorised operator must verify the installed extension, actual
task versions, resolved PAC executable, isolated runner and approved source
before manually qualifying it. A major selector of @2 and the hosted image
label do not constitute immutable runtime pins. Compare the produced package
and unpacked semantics through the existing PAC-02 comparator before claiming
parity; a scaffold pack is not a native release. No new pack/unpack engine
or competing inventory. Keep the existing working PAC pin unchanged.

The parent source-contract test refuses automatic triggers, unexpected
tasks, credential persistence and non-temporary output locations. Four
synthetic tests passed under the local older Python; actual repository tests
and Azure DevOps execution remain unqualified.

## PAC action consistency — MS-ALM-09.1/09.2

The existing parent regression discovery now includes
[test_pac_action_pins.py](../../../portfolio-scripts/checks/test_pac_action_pins.py).
It reads the working PAC version from Approve's existing tooling manifest and
checks the eight observed root and retained standalone workflow routes.
Each observed official action must use the reviewed per-route SHA; installation
must explicitly select the working PAC version before later action calls in
that job. A floating or different revision, ambient PAC selection or previously
unreviewed action kind refuses the contract. New root routes require explicit
review. This is static source consistency, not workflow execution, conditional
path analysis, native authorisation, or an effective version readback.

Four isolated synthetic controls passed under Python 3.13.5 after the initial
missing implementation failed. The actual repository test and full supported
runtime acceptance remain pending. The working PAC 2.13.1 and existing two
action revisions are unchanged. Consolidate only after PAC-02 is received and
the exact new version is qualified under PAC-04. No duplicate solution scorer,
native execution or new installer.

## Power Query parser candidate — MS-ALM-05

[Qualification entry point](../../../harness/powerquery/qualify.cjs) uses the
official parser and language-service APIs from the published 5.0.0 release
(tag v5.0.0, peeled commit `6359742ef49021ba7c24fc1c1245ec17f96deb06`).
The newer inspected development source is 6.0.0; its published package was
not established. Keep 5.0.0 as the initial candidate, not a promoted pin.

Prepare a separate clean package directory with exact
`@microsoft/powerquery-parser` and `@microsoft/powerquery-language-services`
5.0.0 dependencies. Generate and independently review the complete npm lock,
all resolved registry origins, SHA-512 integrities, licence notices and
vulnerability results before installing with npm ci and ignored lifecycle
scripts. Use a reviewed exact Node runtime (upstream consumer minimum 22).
No lockfile was fabricated: registry access was unavailable during authoring.
In a network-disabled process run
`node harness/powerquery/qualify.cjs <reviewed-package-directory> <exact-node-version>`.
The script verifies package-lock metadata and installed versions, not installed
file integrity; the independent locked install receipt remains required.

It reads the existing public source inventory, not operational query data.
At the inspected tree 90 standalone documents in Finance and RIMS are selected,
including native test expressions. The one Incidents multi-query paste guide is
explicitly reported as excluded, not treated as parsed. Its queries need a
separate reviewed document boundary. Embedded TMDL M expressions are not yet
covered. Results contain path/status only, without expression text, AST or
raw diagnostics. The real parser must pass a valid expression and reject a
malformed one, and the language service must find a synthetic document symbol.
No query is evaluated, refreshed or sent to a service. Cross-query names and
library-aware diagnostics remain separate; do not treat a no-library result as
a complete semantic-model check.

Four synthetic Node 22.16.0 orchestration tests passed after a failing initial
test run. Run `node --test harness/powerquery/qualify.test.cjs` independently.
Actual upstream-package controls, all selected M parse results, supported
runtime lock, source remediation and receiving-main checks remain pending.

## TOM and TMDL round-trip candidate — MS-ALM-04

[Source](../../../harness/tmdl/Program.cs) uses the official Tabular Object
Model and TMDL serializer, not a custom grammar. The candidate direct package
is [Microsoft.AnalysisServices 19.118.3](https://www.nuget.org/packages/Microsoft.AnalysisServices/19.118.3).
Its project is a [template](../../../harness/tmdl/TmdlProbe.csproj.template),
not an active unlocked project. Copy only these reviewed files to an isolated
build directory, name the template TmdlProbe.csproj, and select an exact
reviewed .NET 10 SDK. Generate the NuGet dependency lock as a separate
candidate operation, review licence, origin, package integrity and OSV
results, then restore in locked mode and build with no restore. No package
lock has been fabricated or admitted. Execute the built application in an
isolated network-disabled process with the absolute reviewed CareOps root.

The candidate builds a fictional model, checks its serialization round trip
and insists that malformed syntax and an unresolved metadata reference are
refused. It selects seven complete model folders (including two Finance
live-export snapshots) from the current reviewed inventory: 159 TMDL
documents. Six RIMS partial configuration fragments are explicitly reported
separately; they need their owning context, not a fake standalone database.
A newly encountered fragment or unexpected source scope is refused. Files
are copied to isolated temporary inputs; only tracked TMDL files are copied.
Each complete model is deserialized, serialized, deserialized again and its
TOM JSON compared, with no data-source connection, model refresh or DAX
execution. Exact TOM JSON equality is a conservative candidate assertion;
investigate legitimate serializer normalization if it fails, do not waive it.
No raw model text or error line is emitted. A per-folder result does not
establish native or operational readiness.

The .NET runtime and NuGet registry were unavailable during authoring.
The source and synthetic controls are uncompiled and unexecuted; full
package lock, build, actual positive/negative controls, receiving models,
review and hosted source qualification remain open. Coordinate #370 and
retain Finance's existing export-contract tests.

## Shared offline source CI — MS-ALM-02/05

[The source-only workflow](../../../.github/workflows/microsoft-alm-offline.yml)
reuses the four RIMS synthetic M365 guard suites already declared in its
standalone quality workflow, which is retained source rather than an active
parent workflow. Clinical Hub's existing parent workflow already runs its
correspondence guard; the PPG package workflow already discovers the cited
evidence reader tests. Do not duplicate those tests in this job or introduce
another native authentication route.

Only relevant ordinary pull requests trigger the new parent job, on a
disposable hosted runner with read-only permissions, no persisted checkout
credentials, no submodule fetch, no service credential or package installation.
Reuse the exact Node 26.12.1 candidate and pinned setup action already used
in PPG. The Power Query orchestration fixtures run without upstream packages;
actual Microsoft parser and language-service qualification is still separate.
The RIMS suites use fictional SDK bindings and injected transport; they are
not live reads and do not qualify an installed M365 SDK version or permission.
No new required check or protection change is made here.

The two synthetic workflow-policy tests passed on local Python 3.13.5
after the initial missing implementation failed. The committed profile check
runs through existing parent discovery; actual Node CI evidence is pending.
After source receipt, regenerate the existing dependency inventory through
its owning process. Do not promote any package or modify operational
configuration from this job.
