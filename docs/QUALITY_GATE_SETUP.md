# Frontier Quality Gate

The workflow checks applicability on pull requests targeting `main`, main pushes and manual dispatch. Relevant source/tooling changes and manual dispatches run the full offline solution baseline; unrelated changes skip packing explicitly without dropping the workflow check identities. No deployment or flow activation occurs.

Reviewed root/mode/scaffold profiles live in `portfolio/power-platform-alm.json`. Missing or unclassified roots and incomplete expected package variants fail closed, even when Checker is disabled. The round trip compares XML using the existing Costing comparator, parsed JSON, and exact other component bytes. The comparison admits XML formatting, the existing entity-collection and root-component ordering rules, and absence versus an exactly empty dependency or relationship declaration. It does not ignore nonempty dependency declarations, component attributes or content. Actual PAC serialization differences require narrow regression-tested qualification. An empty reviewed scaffold is not deployable.

## Source coverage

- The workflow discovers solution roots from tracked `Other/Solution.xml` files. The current roots are CareOps Approve, Costing, Decisions Workspace, Improvement and CareOps Process. Costing supplies both managed and unmanaged variants. The gate uses Improvement's existing builder to materialise two flow definitions before packing.
- The gate verifies package type, manifest identity, root components and the component file inventory after `pac solution unpack`. Export-declared missing dependencies fail Structure. Set `FRONTIER_REQUIRE_MANAGED=true` to require a managed release variant for every solution. Managed packaging and effective Dataverse layers are separate checks. Inspect installed dependencies and unmanaged overlays in the intended environment before deployment. [PAC solution commands](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution)
- Standalone workflow definitions are scanned alongside solution workflows, including RIMS source under `portfolio/rims/flows` and `modules/careops-rims/config/flows`. The governance scan flags anonymous or unverifiable HTTP trigger authentication, embedded connection instance IDs, unresolved connection references and broad privileges in exported Dataverse roles. [HTTP trigger authentication](https://learn.microsoft.com/en-us/power-automate/oauth-authentication)
- Canvas checks read tracked YAML or unpack `.msapp` packages with PAC's `SourceCode` layout. They flag more than 500 controls, missing `App.OnError`, more than five collection calls in `App.OnStart`, literal URLs or GUIDs, and likely non-delegation. Confirm delegation in the Maker editor against the actual connector. [Canvas source format](https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/power-apps-yaml)
- The connector linter checks tracked `*.swagger.json` files for Swagger 2.0, HTTPS, local references, unique operation IDs, response definitions and declared authentication. The Microsoft certification process adds functional and submission checks. [Custom connector certification](https://learn.microsoft.com/en-us/connectors/custom-connectors/certification-submission)

## Offline release evidence

The source job captures a clean tracked Git revision before packing. Following
successful round trips it inventories each already-built ZIP with the existing
bounded SPDX helper and compares its manifest to reviewed source. PAC
`solution create-settings --solution-zip` reads that same package offline.
Missing or additional logical identities, nonempty bindings, unknown schemas
or a changed package refuse release qualification. The XML settings profile
covers declared environment variables and connection references, including
recognized archive members; additional schemas need a reviewed adapter.

The same runner binds package, settings and SPDX bytes to the checked-out
source revision, without a second pack or any tenant write. Public CI emits an
aggregate result and does not upload ZIPs, settings, SPDX inventories or PAC
logs. Only an explicitly authorized private Checker run retains complete
release evidence. Its Checker job verifies each downloaded ZIP's exact
SHA256 before cloud analysis. A scaffold is nondeployable; digest and SPDX
evidence do not establish a signed release or native acceptance.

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

Install PAC 2.13.1 and use the repository's Python 3.15.1 interpreter. The Linux CI jobs provision the .NET 10 SDK required by their PAC install. From the repository root, create the virtual environment if needed and install the locked dependencies. The source inspector uses Git's tracked inventory and reads the working copies of those files. Add new files to the index before inspecting them. [PAC installation](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction)

```bash
if [ ! -e .venv-careops-ci ]; then
  uv venv --python 3.15.1 .venv-careops-ci
fi
.venv-careops-ci/bin/python --version
uv pip install --python .venv-careops-ci/bin/python --require-hashes -r requirements-ci.lock
pac help | sed -n '/^Version:/p'
frontier_dir="$(mktemp -d)"
.venv-careops-ci/bin/python .github/scripts/evaluate-frontier-score.py inspect \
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
