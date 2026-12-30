# Power BI project delivery

The two required PR checks are **PBIP rules** and **PBIP pipeline tests**. They run on pull requests and merge groups. A release change merged to main validates that exact revision and promotes through the last environment selected by the repository variable `PBIP_AUTO_PROMOTE_THROUGH`. Its values are `dev`, `uat` and `prod`. An unset variable selects production. The full sequence publishes and tests dev, publishes and tests UAT, then publishes to production. Each stage waits for all its semantic models to refresh. An environment reviewer can hold a stage using GitHub Environment protection. Manual dispatch on main defaults to dev. Select UAT or production as the last environment when a longer run is intended. GitHub serializes this workflow and retains the latest pending run when several pushes arrive during a promotion.

**Python runtime.** PR validation, the isolated publisher and DAX tests use the repository pin, 3.15.1. The workflow uses the Fabric REST backend because `fabric-cicd` 1.4.0 requires an earlier Python. The optional SDK backend requires a compatible hash-locked release. After publication and refresh succeed, a GitHub job output provides the completed refresh receipt to the DAX job. The next environment waits for a successful DAX job. [Publisher metadata](https://pypi.org/project/fabric-cicd/1.4.0/)

The publisher creates or updates reviewed item definitions through the Fabric item APIs. It publishes models before reports and reads exact item IDs from the create result or the verified workspace inventory. A tenant that permits service-principal API publishing can use this workflow with workspace Git integration disabled. A submitted Fabric operation ID is printed for recovery if a write takes longer than the polling window. [Microsoft Fabric item API](https://learn.microsoft.com/en-us/rest/api/fabric/core/items/create-item) · [Fabric operation polling](https://learn.microsoft.com/en-us/rest/api/fabric/articles/long-running-operation)

On protected `main`, the promotion workflow publishes to `dev` and runs DAX tests in two jobs that bind directly to that environment. Only the publishing step reads the source bindings. The DAX step uses the completed refresh receipt and its own environment credentials. Keep credentials scoped to the consuming steps. Do not copy them to repository scope or enable blanket secret inheritance.

Validation, UAT and production still use reusable workflows pinned by commit SHA. The required Security gate checks their published ancestry, file contents and typed inputs. It also compares the direct dev jobs with the pinned stage, including action revisions, secret mappings and refresh handling. When updating a reusable definition, merge it first, then pin its published revision and align the corresponding dev steps.

PR checks use synthetic data. Before a dev-only merge, confirm that `PBIP_AUTO_PROMOTE_THROUGH` is `dev`. After the merge, inspect that push run for a successful dev publish, refresh and DAX tests with UAT and production skipped. Verify outcomes without printing credentials, source bindings or model rows.

## Release source

Place deployment-owned PBIP projects anywhere under `src/`. Keep each `.pbip`, its `.Report/definition.pbir`, enhanced `.Report/definition/`, `.SemanticModel/definition.pbism` and TMDL `definition/` together in source control. Both items need a Fabric `.platform` with the actual type, display name and unique logical ID. Report bindings use a relative `byPath` to a model in the release. Multiple reports can share a model. Item display names must be unique within their type and target workspace. The supplied Workforce tests use names from the existing maintained model. Add at least one substantive suite under each additional model's exact display name in `tests/dax-tests.json`.

The PR check runs its synthetic controls if both revisions precede the introduction of `src/`. Removing the only release project fails validation. The deployment workflow requires real source. Keep tenant bindings, private feeds and local Power BI caches outside the tracked release.

### Workforce

The deployable edition is `src/Workforce/Workforce.pbip`. Its source is the reviewed `modules/careops-workforce` tree at Git tree `c5a2302be670cc3d7a398e1933faef664fd24006`. The module's `source-lock.json` identifies the input files. Review future module changes against that edition before bringing them into the release.

The registered corporate theme uses the four colors approved from the Workforce palette. Categorical slicers use the button slicer. Four calendar controls use the range-capable filter slicer and retain their continuous date selection. Two weekday-by-hour matrices use data bars and display their numeric values. The dev review covers range selection, filter behavior, accessible names, keyboard order and the readability of each page. Three pages exceed the advisory visual budget.

The model reads 66 compressed CSV feeds from the configured SharePoint site's Documents library. The Workforce owner verifies the headers and file hashes against the approved stage manifest using the module's `alm.py --bind` procedure. Keep its configuration, feeds and receipt in the private deployment lane.

For a first deployment, set the environment variable `WORKFORCE_SHAREPOINT_CONNECTION_ID` to the approved shareable Fabric connection for that site. The publisher checks the connection's ID, connector type and site, then binds each published model that uses the SharePoint source parameter. It reads the binding back before submitting a refresh. A subsequent deployment reuses the binding when it already matches. An environment with a previously configured model can omit this variable to retain its existing connection. [Microsoft connection binding API](https://learn.microsoft.com/en-us/rest/api/fabric/semanticmodel/items/bind-semantic-model-connection)

## Report and model rules

Import the approved `fluent2-corporate.json` into each report. Its active custom theme must resolve through the registered resource package to the checked-in file. Inspector checks six-digit literal color overrides, legacy cards and slicers, alternative text on visuals and groups, and numeric `position.tabOrder`. The page budget is a warning at 16 non-decorative containers. Mark intentional decoration with the schema-supported visual annotation `{"name":"decorative","value":"true"}` and configure its exclusion from keyboard navigation in Desktop. Every container still needs an explicit tab order. Authors verify rendered contrast, focus sequence, meaningful text and screen-reader behavior as part of WCAG review. [Microsoft accessibility guidance](https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-accessibility-creating-reports)

Tabular Editor 2 applies the supplied level-3 BPA rules to every TMDL model. Measures can use static or dynamic formats. The financial precision rule recognises monetary names and currency formats. Annotate other fixed-precision fields with `NumericKind=FixedDecimal`. Declared keys, relationship endpoints and additional columns annotated `ForeignKey=true` must be hidden.

## Environment replacement and tests

Use the source tokens in the appropriate quoted TMDL connection parameters. The publisher applies `parameter.yml` to the definition payload and takes each replacement from the active GitHub Environment. This supports separate SQL sources and Lakehouse SQL endpoints.

| Source token | Value in the selected environment |
| --- | --- |
| `__PBI_SQL_SERVER__` | `SQL_SERVER` |
| `__PBI_SQL_DATABASE__` | `SQL_DATABASE` |
| `__PBI_LAKEHOUSE_SQL_ENDPOINT__` | `LAKEHOUSE_SQL_ENDPOINT` |
| `__PBI_LAKEHOUSE_ID__` | `LAKEHOUSE_ID` |
| `__PBI_WORKSPACE_ID__` | The verified target `FABRIC_WORKSPACE_ID` |
| `__PBI_SHAREPOINT_SITE__` | Environment secret `WORKFORCE_SOURCE_SITE` from the verified private binding |
| `__PBI_SHAREPOINT_FOLDER__` | Environment secret `WORKFORCE_SOURCE_FOLDER` from the same binding |

Before publishing, the dev job checks the target inventory, workspace identity and capacity. An access denial stops the release. If a read returns HTTP 401 or 403, check the named operation, the service principal sign-in, the Fabric tenant settings and the assigned workspace or connection role. A successful sign-in alone does not grant API access. Keep response bodies and credentials out of logs.

Before refresh, the publisher reads back the deployed model IDs and report bindings. On shared dev capacity it submits one standard refresh per model with no enhanced options or email notification. It polls [refresh history](https://learn.microsoft.com/en-us/rest/api/power-bi/datasets/get-refresh-history-in-group) for the exact accepted request ID. An unrelated completion cannot satisfy this gate. Dedicated dev capacity, UAT and production retain transactional enhanced refresh and poll the individual request.

Only a completed refresh for each model can produce the receipt for DAX. The publisher never resubmits a refresh or switches methods after an error. If interrupted after submission, look up the printed refresh ID in the target workspace before restarting a stage. Items published before a later failure may already exist in that workspace. Recover a released definition by promoting its reviewed source revision in a main-branch revert.

DAX assertions use `row_count`, `non_blank` or `number`. Numeric comparisons accept `eq`, `gt`, `ge`, `lt` and `le`. Scalar tests require exactly one row and the named response column. A renamed DAX column such as `"Variance"` is returned as `[Variance]`. Query errors, partial responses and blank numeric results fail the stage. The GitHub step summary contains test outcomes and excludes returned data. [Execute Queries in Group](https://learn.microsoft.com/en-us/rest/api/power-bi/datasets/execute-queries-in-group)

## Setup checklist

- Review the release projects, corporate theme and model assertions. Set the repository variable `PBIP_AUTO_PROMOTE_THROUGH=dev` for a dev-only automatic rollout. Select `uat` or `prod` once that stage has its workspace, publishing identity and sources. Explicit manual dispatch selects its own last environment.
- Create GitHub Environments `dev`, `uat` and `prod`. Restrict deployment to main. Store the secrets `AZURE_TENANT_ID`, `AZURE_CLIENT_ID` and `AZURE_CLIENT_SECRET` in each environment.
- Set `FABRIC_WORKSPACE_ID` to the distinct target workspace GUID in each environment. Set the four source variables in the table wherever their tokens are used.
- For Workforce, set the two SharePoint environment secrets in the table and retain the feed-verification receipt for that stage. Configure `WORKFORCE_SHAREPOINT_CONNECTION_ID` for automatic binding. Give the publishing principal the User role on the selected connection and verify the data access granted by its stored credentials.
- In Fabric tenant settings, enable **Service principals can call Fabric public APIs** and **Semantic Model Execute Queries REST API** for the service principal's security group. The Execute Queries API reference also calls the second setting **Dataset Execute Queries REST API**. Grant appropriate workspace and item access through Fabric. For app-only access, Microsoft recommends omitting Power BI delegated and application permissions from the app registration. [Tenant settings](https://learn.microsoft.com/en-us/fabric/admin/tenant-settings-index) · [Service principal setup](https://learn.microsoft.com/en-us/power-bi/developer/embedded/embed-service-principal)
- Assign the principal Contributor or higher in each target workspace. Verify write/refresh and semantic-model Read and Build access, and configure data-source credentials or gateway connections. Test models in `dev` and `uat` must support app-only Execute Queries, which excludes models with RLS or SSO enabled. Shared dev capacity permits eight refresh requests per day including scheduled refreshes. UAT and production require enhanced refresh support. [Query restrictions](https://learn.microsoft.com/en-us/rest/api/power-bi/datasets/execute-queries-in-group) · [Refresh requirements](https://learn.microsoft.com/en-us/rest/api/power-bi/datasets/refresh-dataset-in-group)
- After the validation workflow is on main and both checks have run, add **PBIP rules** and **PBIP pipeline tests** to the existing required checks for main. Qualify the first release in dev with its actual data and verify its GitHub job summary.
