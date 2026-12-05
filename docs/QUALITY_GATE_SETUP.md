# Frontier Quality Gate

The workflow checks applicability on pull requests targeting `main`, main pushes and manual dispatch. Relevant source/tooling changes and manual dispatches run the full offline solution baseline; unrelated changes skip packing explicitly without dropping the workflow check identities. No deployment or flow activation occurs.

Reviewed root/mode/scaffold profiles live in `portfolio/power-platform-alm.json`. Missing or unclassified roots and incomplete expected package variants fail closed, even when Checker is disabled. The round trip compares XML using the existing Costing comparator, parsed JSON, and exact other component bytes. The comparison admits XML formatting, the existing entity-collection and root-component ordering rules, and absence versus an exactly empty dependency or relationship declaration. It does not ignore nonempty dependency declarations, component attributes or content. Actual PAC serialization differences require narrow regression-tested qualification. An empty reviewed scaffold is not deployable.

## Exact release evidence

Every eligible package is inventoried once it has passed the existing manifest
and semantic round-trip checks. The shared artifact inventory helper produces
an SPDX file inventory for the actual ZIP, and source evidence binds its SHA256,
inventory digest, version, type, component count, scaffold classification and
checkout revision. The workflow verifies the checked-out commit and clean
tracked state before inspecting. The caller of a local run must verify its
revision and working state; supplied revision labels alone are not attestations.
The Checker input is checked against the source job's exact ZIP digest before
analysis. Public CI does not upload release packages, logs or SPDX documents;
private retention remains restricted to an explicitly authorised Checker run.
File inventory is not resolved-dependency, licensing or deployment acceptance.

PAC generates deployment settings from each actual non-scaffold package with
`pac solution create-settings --solution-zip ... --settings-file ...`. The
validator uses the package's declared environment-variable and connection
reference identities, requires complete unique coverage and exact connector
identity, and refuses any nonempty binding or unsupported schema. For newer
PAC output, optional declared display-name, description, type and required-status
metadata must match the archive; source/generated defaults must remain empty.
Unknown fields still fail closed. The official minimal settings schema and
extended metadata shape reported in microsoft/powerplatform-build-tools
issue 1041 inform this candidate; actual tool-version behavior must pass.
Only
validated neutral settings are retained in the local release evidence; the
public workflow carries digest and counts, not the settings file. Scaffolds
are explicitly not applicable. This applies the existing Process neutral
settings boundary to the shared multi-solution release gate; it does not
replace the Process-specific deployment preparation or its owner checks.

Stacked PAC PRs receive the same offline Frontier tests against their immediate
base. Retargeting after parent integration must still obtain all receiving-main
checks; a stacked source result is not permission to merge into its parent.

## Source coverage

- The workflow discovers solution roots from tracked `Other/Solution.xml` files. The current roots are CareOps Approve, Costing, Decisions Workspace, Improvement and CareOps Process. Costing supplies both managed and unmanaged variants. The gate uses Improvement's existing builder to materialise two flow definitions before packing.
- The gate verifies package type, manifest identity, root components and the component file inventory after `pac solution unpack`. Export-declared missing dependencies fail Structure. Set `FRONTIER_REQUIRE_MANAGED=true` to require a managed release variant for every solution. Managed packaging and effective Dataverse layers are separate checks. Inspect installed dependencies and unmanaged overlays in the intended environment before deployment. [PAC solution commands](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution)
- Standalone workflow definitions are scanned alongside solution workflows, including RIMS source under `portfolio/rims/flows` and `modules/careops-rims/config/flows`. The governance scan flags anonymous or unverifiable HTTP trigger authentication, embedded connection instance IDs, unresolved connection references and broad privileges in exported Dataverse roles. [HTTP trigger authentication](https://learn.microsoft.com/en-us/power-automate/oauth-authentication)
- Canvas checks read tracked YAML or unpack `.msapp` packages with PAC's `SourceCode` layout. They flag more than 500 controls, missing `App.OnError`, more than five collection calls in `App.OnStart`, literal URLs or GUIDs, and likely non-delegation. Confirm delegation in the Maker editor against the actual connector. [Canvas source format](https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/power-apps-yaml)
- The connector linter checks tracked `*.swagger.json` files for Swagger 2.0, HTTPS, local references, unique operation IDs, response definitions and declared authentication. The Microsoft certification process adds functional and submission checks. [Custom connector certification](https://learn.microsoft.com/en-us/connectors/custom-connectors/certification-submission)

## Qualify a newer PAC independently

The working PAC 2.13.1 and exact .NET SDK pin remain unchanged. The Frontier
workflow runs PAC 2.16.1 on a separate hosted runner when its workflow or ALM
inventory changes, or when explicitly requested through manual offline
dispatch. It uses the same exact source revision, pinned action and scorer,
and checks the actual installed candidate version. Its independent package,
round-trip, settings and scorecard evidence must pass. The semantic projection
compares revision, package identities and component/member counts, settings
coverage, inspected counts and findings; archive, SBOM and settings byte
digests remain individually verified but are not assumed reproducible across
tool versions. Only a digest of the baseline projection crosses into the
candidate job; no packages or detailed candidate artifacts are published.
Both offline jobs explicitly select .NET SDK 10.0.403 in the disposable checkout
and verify the installed PAC executable and tool version. The SDK selector is
untracked, refuses symlinks and does not overwrite an existing selector. A
preinstalled newer SDK is not evidence of the qualified pin.
A requested candidate must succeed before the aggregate Frontier job passes;
a failed or unexpectedly skipped candidate blocks that run. A failure is a
candidate refusal, not permission to switch the working pin.
Do not combine candidate qualification with authenticated Checker. PACX remains
owned by the existing Approve fork toolchain and needs separate supported
platform qualification.

## Offline release handoff (not deployment)

Reassemble only an authorised private run's matching evidence and package
files under a local bundle directory: `source.json`, `packs/<id>.zip`,
`release/<id>.spdx.json` and `release/<id>.settings.json`. Establish the
source commit independently from the trusted run and check its qualification.
The following command verifies the exact artifact, reconstructs the bounded
SPDX inventory, revalidates neutral settings and checks source completeness:

```bash
.venv-careops-ci/bin/python -B .github/scripts/evaluate-frontier-score.py verify-release \
  --bundle "$frontier_dir/source" --package-id solution-001 \
  --expected-source-commit "$(git rev-parse HEAD)" --stage dev
```

Use an eligible non-scaffold package ID from the actual source evidence.
The verification refuses scaffold packages and requires managed packages
for test/prod; it does not permit a deployment. The CI preflight exercises
each eligible package and an appropriate offline stage. Do not upload the
bundle to public artifact storage or use local output as a signature or
independent provenance attestation. Actual targets, settings bindings,
dependency/layer readback, backup, recovery, native smoke/flow-state tests
and operational/delivery approvals remain with authorised native owners.
Reuse the existing Process preparation and N01/N10 rather than inventing
a second import or promotion route. No automatic deployment is introduced.

## Enable Microsoft Solution Checker

The gate runs offline by default. Checker is a separately authorised private-infrastructure operation: only an explicit main-branch dispatch on a private repository is eligible. Public-repository or other-ref requests fail closed without uploading packages, raw logs or Checker results. Do not enable credentials or provision a new identity under source qualification.

Register a dedicated single-tenant Queensland Health Entra application for Checker. Give it the **PowerApps-Advisor** application permission `Analysis.All` and obtain tenant admin consent. The action authenticates at tenant scope and retains analysis in run artifacts. Select the approved non-production Queensland Health Dataverse environment. [Checker authentication and permissions](https://learn.microsoft.com/en-us/powershell/powerapps/get-started-powerapps-checker?view=pa-ps-latest)

Create a GitHub environment named `frontier-solution-checker`. Store the following as **environment secrets**.

| Secret | Value |
| --- | --- |
| `CLIENT_ID` | Application (client) ID |
| `TENANT_ID` | Directory (tenant) ID |
| `ENVIRONMENT_URL` | Base HTTPS URL of the designated Dataverse environment |
| `CLIENT_SECRET` | Service principal client secret value |

Microsoft's pinned `check-solution` action v1.9.2 authenticates with a client secret. Its interface currently offers no OIDC input. It uses the **Solution Checker** ruleset and a zero-High threshold. The scoring script also enforces Critical and High from the returned SARIF. [Action inputs](https://github.com/microsoft/powerplatform-actions/blob/v1.9.2/check-solution/action.yml) · [Pinned action implementation](https://github.com/microsoft/powerplatform-actions/blob/v1.9.2/src/actions/check-solution/index.ts)

| GitHub variable | Configuration |
| --- | --- |
| `FRONTIER_CHECKER_GEO` | Approved regional Checker instance. For example, `Australia` if approved for these packages. |
| `FRONTIER_REQUIRE_MANAGED` | Set to `true` when qualifying managed releases. Unset allows unmanaged development packages. |
| `FRONTIER_UPLOAD_SARIF` | Set to `true` only if the repository supports third-party code scanning uploads. |
| `FRONTIER_RUNNER` | Optional qualified isolated Ubuntu runner for the authorised private Checker job only. Defaults to `ubuntu-latest`. |

PR source/scorecard jobs use hosted runners without Checker credentials. Restrict the separately qualified Checker environment to protected main with required approval. Use a fresh runner without shared PAC profiles because the action clears PAC authentication after each run.

Only after separate approval and qualification, request Checker on protected main in private infrastructure. Confirm complete package evidence before relying on the result. SARIF and detailed artifacts remain private; the public source workflow must not submit them.

## Run locally

Install PAC 2.13.1 and use the repository's Python 3.15.1 interpreter. The Linux CI jobs provision the .NET 10 SDK required by their PAC install. From the repository root, create the virtual environment if needed and install the locked dependencies. The source inspector uses Git's tracked inventory and reads the working copies of those files. Commit reviewed source first for release evidence; do not label dirty working copies as an exact revision. [PAC installation](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction)

```bash
if [ ! -e .venv-careops-ci ]; then
  uv venv --python 3.15.1 .venv-careops-ci
fi
.venv-careops-ci/bin/python --version
uv pip install --python .venv-careops-ci/bin/python --require-hashes -r requirements-ci.lock
pac help | sed -n '/^Version:/p'
git diff --quiet HEAD -- || exit 1
frontier_dir="$(mktemp -d)"
.venv-careops-ci/bin/python .github/scripts/evaluate-frontier-score.py inspect \
  --source-commit "$(git rev-parse HEAD)" --created-epoch "$(git show -s --format=%ct HEAD)" \
  --output "$frontier_dir/source"
```

Read `source/source.json` for file-level findings and `source/logs/` for PAC details. To reproduce an individual round trip, run `pac solution pack --folder <source> --zipfile <package> --packagetype <type>` followed by `pac solution unpack --folder <destination> --zipfile <package> --packagetype <type>`. Unpack an app with `pac canvas unpack --msapp <app> --sources <destination> --layout SourceCode`. [Solution CLI reference](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) · [Canvas CLI reference](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/canvas)

Use Microsoft **Power Platform Tools** for VS Code PAC tooling and the third-party **Power Platform Connector Linter** extension to catch spec issues while editing. Use `paconn validate --api-def apiDefinition.swagger.json` for Microsoft's local connector validation. [Power Platform Tools](https://learn.microsoft.com/en-us/power-platform/developer/howto/install-vs-code-extension) · [Connector Linter](https://marketplace.visualstudio.com/items?itemName=RichardWilson.powerplatform-connector-linter) · [paconn](https://learn.microsoft.com/en-us/connectors/custom-connectors/paconn-cli)

## Read the scorecard

Structure carries 20 points, Solution Checker 35, Canvas and Power Fx 15, custom connectors 10, and governance 20. Each check starts at 100% and loses 100 points per Critical, 40 per High, 10 per Medium and three per Low, down to zero. Informational findings carry no deduction. The weighted score excludes checks marked **Not applicable**, including disabled Checker. Unavailable analysis earns zero. Medium and Low findings stay visible for review. High or Critical findings and incomplete evidence for enabled checks fail the gate regardless of the score.

The Actions job summary and one updated comment on each eligible PR show the coverage and severity totals. Source-only runs pass evidence between jobs through workflow outputs and use no artifact storage. To score a source-only run locally, replace `--checker-result success` in the example with `--checker-disabled`. When Checker runs, the `frontier-scorecard` artifact retains detailed findings, JSON and consolidated SARIF. To reproduce a score from a completed Checker run, put the original artifacts in separate `frontier-checker-<package-id>` directories under one folder. Use `--checker-result success` only when the Checker jobs succeeded.

```bash
.venv-careops-ci/bin/python .github/scripts/evaluate-frontier-score.py score \
  --source "$frontier_dir/source/source.json" --sarif-dir "$frontier_dir/checker" \
  --checker-result success --output "$frontier_dir/scorecard"
jq -e .passed "$frontier_dir/scorecard/scorecard.json"
```

Decisions Workspace includes the Quick Start Guide as an HTML web resource. The app uses the platform's default icon and inherits its release channel. Keep these package choices when refreshing the source. [Model-driven app web resources](https://learn.microsoft.com/en-us/power-apps/maker/model-driven-apps/create-edit-web-resources) · [Release channel settings](https://learn.microsoft.com/en-us/power-apps/maker/model-driven-apps/channel-change)

## Run an interactive Maker review

1. Open **Power CAT Tools** in the approved Dataverse environment. For a new manual installation, confirm the environment permissions and licensing in Microsoft's setup guide, then install the Creator Kit core solution followed by the managed Power CAT Tools release. [Installation instructions](https://github.com/microsoft/Power-CAT-Tools/blob/main/SETUP.md)
2. In **Code Review**, start a review of the exact solution edition. Review the patterns, app checker results and formulas that apply. For **Upload Solution** with Canvas apps, Microsoft directs makers to export from an early release cycle environment so the package contains the YAML that the tool reads. [Code Review](https://github.com/microsoft/Power-CAT-Tools/blob/main/CODE_REVIEW.md) · [Canvas export compatibility](https://github.com/microsoft/Power-CAT-Tools#important-note)
3. In **Risk Assessment**, set the approved privilege and access-scope combinations in **Risk Settings**, then run a manual scan of the custom roles. Check live connector policy, flow bindings and Dataverse layers separately in the intended environment. Record how each material finding was addressed alongside the solution edition in the existing private review record. [Security roles risk assessment](https://github.com/microsoft/Power-CAT-Tools/blob/main/RISK_ASSESSMENT.md)
