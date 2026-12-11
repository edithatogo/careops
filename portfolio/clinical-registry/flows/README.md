# Clinical registry flow previews

These two local Power Automate source artifacts prepare the ARCR refresh and the annual/major review. They have manual button triggers and built-in data actions only. They are labelled `sourceOnly: true` and `deployable: false`; the CLI does not enforce those labels, so never interpret a successful dry run as permission or readiness to import them.

| Source | What it prepares | What remains |
| --- | --- | --- |
| [ARCR refresh preview](arcr-refresh-preview.source.json) | Reads the output of the local source comparison, separates changed and held registries, retains source attribution, and identifies site and website leads for review. | Qualify the SharePoint connector action and a native flow, including multi-site behavior, recovery and access. The preview neither fetches ARCR nor updates a list. |
| [Annual and major review preview](annual-review-preview.source.json) | Reads locally prepared due groups, presents the annual questions and identifies groups needing the expanded major questions. It includes a separate system-stewardship question and unresolved exceptions. | Qualify the additive review history, exact record links, recipient access and any future delivery route. The preview creates no request, mailbox draft or email. |

Both artifacts expect the JSON output of the corresponding local CLI in the manual `PayloadJson` input. Use fictional data only in any initial native test. The draft contains no schedule, SharePoint connector, outbound HTTP or email action. No owner assignment is required for local preparation. Existing registry reporting obligations and urgent escalation retain their own timing.

PAC's documented CLI returned the operation and required parameter names for `GetItems`, `PatchItem` and `HttpRequest` from an existing same-account SharePoint connection. A separate read of the selected list's connector table schema returned all 42 base and 21 overlay field names. These are metadata reads: they did not test a flow, item access through that connector or tenant action policy. The observed `PatchItem` parameters did not include an ETag/`If-Match` input; `HttpRequest` returned only its top-level parameters. Do not use an unconditional item update as a substitute for the required conditional write. Qualify the nested HTTP parameters, policy, no-retry behavior and recovery with fictional records before a native update candidate is selected.

## Local inputs

### Fresh ARCR staging

The [snapshot normalizer](../../../portfolio-scripts/registry_arcr_normalize.py)
checks a pinned, complete guarded SharePoint inspection against the expected
List ID, native item count and each item's exact version. The
[stager](../../../portfolio-scripts/registry_arcr_stage.py) then fetches the
public ARCR page once, checks its response and 15-column shape, and writes a
private bundle containing the page, target, extracted source, comparison,
proposal and hash manifest. A missing source row is held; it is never a deletion.
The target and source must be at most 24 hours old when a bundle is verified.

Use the selected exact-target read guard first. Its private inspection and the
configured List ID provide the inputs below. Replace `<repo-python315>` with
the verified repo-local Python 3.15.1 executable and the other placeholders with
values from that private read. All outputs stay under the ignored `.local` path.

```sh
<repo-python315> -IB portfolio-scripts/registry_arcr_normalize.py \
  --inspection '<private-inspection.json>' --inspection-sha256 '<inspection-sha256>' \
  --expected-list-id '<configured-list-id>' --output-dir .local/arcr-target
shasum -a 256 .local/arcr-target/receipt.json
<repo-python315> -IB portfolio-scripts/registry_arcr_stage.py \
  --target .local/arcr-target/target.json --target-receipt .local/arcr-target/receipt.json \
  --target-receipt-sha256 '<receipt-sha256>' --output-dir .local/arcr-stage
shasum -a 256 .local/arcr-stage/ready.json
<repo-python315> -IB portfolio-scripts/registry_arcr_stage.py \
  --verify-dir .local/arcr-stage --ready-sha256 '<ready-sha256>'
```

Keep the independently recorded receipt and manifest hashes with the private
evidence. The stager is an operator-run public page capture, not a documented
ARCR API, unattended feed or deployed flow. A complete saved inspection and
normalization receipt do not prove a later item is unchanged.

The [conditional update logic](../../../portfolio-scripts/registry_arcr_apply.py)
accepts only a verified bundle and source-owned fields. Fictional tests cover
whole-registry version checks, stale versions, interrupted writes and recovery
using the post-write version. A separate fictional direct SharePoint REST test
confirmed a matching ETag update, a stale ETag rejection and conditional
rollback. This module has **no SharePoint transport or apply CLI**: its adapter,
multi-site native execution and Power Automate flow remain to be qualified.
An uncertain or partial write must be reconciled before any retry. Microsoft
documents the [SharePoint `If-Match` and 412 behavior](https://learn.microsoft.com/en-us/sharepoint/dev/sp-add-ins/working-with-lists-and-list-items-with-rest).

### Saved captures

The [ARCR capture adapter](../../../portfolio-scripts/registry_arcr_capture.py) extracts the 15 published columns and their links for the source IDs already present in a complete, privately retained target snapshot. It checks both input hashes and the exact table shape. It neither downloads the page nor infers site participation. A selected ID absent from the page stays absent so the comparison can hold it; the adapter refuses an empty match or changed schema. Supply the actual capture time with a timezone and write to a new ignored path:

```sh
.local/registry-python315/bin/python -IB portfolio-scripts/registry_arcr_capture.py \
  --html <private-arcr-capture.html> --html-sha256 <html-sha256> \
  --observed-at <source-capture-time-with-timezone> \
  --target <private-target.json> --target-sha256 <target-sha256> \
  --output .local/<new-source.json>
```

Replace the placeholders with quoted paths and literal values. The adapter is a manual local staging aid, not a scheduled acquisition or a SharePoint connector.

The [ARCR comparator](../../../portfolio-scripts/registry_arcr_preview.py) consumes pinned private source and target snapshots and reports changed field names and holds. It does not emit update values. The separate [ARCR proposal CLI](../../../portfolio-scripts/registry_arcr_proposal.py) uses those same inputs to prepare source-owned values, captured ETags and field preimages in a private file. A conflict or clearing a previously populated source field holds the whole registry for review, a missing source row never causes deletion, and local service, site-role, owner and website fields are excluded. A later rollback would need the ETag returned by a successful write; the old captured ETag alone is insufficient. The proposal never calls SharePoint.

The [review preview](../../../portfolio-scripts/registry_review_preview.py) consumes an explicit observation with `asOf` and nonempty `records`; each record has `registryKey`, `siteKey`, an `areaKey` or null, a `contactRefs` array, and `lastMinorCompleted` and `lastMajorCompleted` dates in `YYYY-MM-DD` or null. The dates represent actual completed reviews, not planned dates or inferred ownership. `contactRefs` are supplied stable local references, not ARCR national contacts. Their authority and access are not established by this local preview.

The [review-history helper](../../../portfolio-scripts/registry_review_history.py)
validates response states, explicit completion dates, report links and event-key
replay. It derives the latest minor and major dates independently and creates a
manual grouped-request plan. Separate participation IDs allow two services at
the same registry and site to remain distinct. The [typed review Lists](../review.sharepoint.v1.json)
separate requests from history. Their selected pilot provisioning and fictional
storage tests have private native receipts; the helper itself does not persist a
record, enforce rules in SharePoint or send a message. The preview is still not
a native flow.

The supplied [fictional review observation](examples/annual-review-input.fictional.json) produces two due groups and four explicit exceptions. Its pinned SHA-256 is shown below. Use a new ignored output path for each run:

```sh
.local/registry-python315/bin/python -IB portfolio-scripts/registry_review_preview.py \
  --input portfolio/clinical-registry/flows/examples/annual-review-input.fictional.json \
  --input-sha256 e971753a1ae9812549c3f79d6dc2b674ba379a37c2c37aa5531465d745aa7001 \
  --output .local/review-preview-your-run.json
```

The helper derives annual and three-yearly anniversaries separately, retains unknown dates as exceptions, refuses future completion dates and duplicate registry/site records, and groups only records with the same area and exact supplied contact set. It does not merge different contact sets merely because they share an area. It writes only to a new ignored `.local` path. That grouping is a privacy precaution, not proof of a person's SharePoint access.

The [fictional ARCR source](examples/arcr-source.fictional.json) and [target](examples/arcr-target.fictional.json) produce one changed registry with two site rows. The comparator flags the changed source-site text for review; it does not alter local participation.

```sh
.local/registry-python315/bin/python -IB portfolio-scripts/registry_arcr_preview.py \
  --source portfolio/clinical-registry/flows/examples/arcr-source.fictional.json \
  --source-sha256 2a6c50ec2b890fb052af8dc566defe3604e66d2bd5890e5cc5413dc2e9e42420 \
  --target portfolio/clinical-registry/flows/examples/arcr-target.fictional.json \
  --target-sha256 743d9e04acc05530df137f0f7dc11570c3a42844af73ece82fbbf9ddc7ed6778 \
  --target-observed-at 2026-12-07T09:59:00Z --output .local/arcr-preview-your-run.json
```

To prepare a private proposal for the same fictional capture, use the same arguments with `portfolio-scripts/registry_arcr_proposal.py` and a different new output path. Its output contains source values and preimages and must remain private. The current flow preview consumes the comparison, not that proposal. It can show a source change that the separate proposal subsequently holds for review, so inspect both. Transporting values to a future native flow and protecting its run history remain unqualified.

## CLI and focused checks

The isolated CLI used for this work is `power-automate-cli` 0.3.0, from the tagged [Wals-pro CLI](https://github.com/Wals-pro/claude-power-automate/tree/v0.3.0), commit `d6352f20c133defcdbde8abbf418e19a6a772d80`, installed locally under `.local/power-automate-python315` with Python 3.15.1. Its upstream MIT licence remains with the ignored local source; the source artifacts here are project-owned Apache-2.0. The selected Python dependencies included `requests` 2.34.2 and `jsonschema` 4.26.0; the local environment passed `pip check`.

The offline dry-run uses a fictional environment ID and no Azure CLI on `PATH`. The CLI checks the outer `definition` and `connectionReferences` objects and serializes a create request; it does **not** validate the designer, connector actions, expressions, permissions or Power Automate runtime. The explicitly invoked [local qualifier](validate_local.py) checks both definitions against Microsoft's [2016-06-01 workflow schema](https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2016-06-01/workflowdefinition.json), retrieved 7 December 2026, SHA-256 `7795118ae8a8dcfe7bdf0b84229be08cde8bc7ebd9eeac9e6c372746c520499d`, and performs both offline CLI dry runs. The separate source tests verify the preview-only action boundary and fictional input contracts without requiring that local CLI or schema cache.

```sh
.local/power-automate-python315/bin/python -IB portfolio/clinical-registry/flows/validate_local.py
.local/power-automate-python315/bin/python -IB -m unittest discover \
  -s portfolio-scripts/checks -p test_registry_flow_sources.py -v
.local/registry-python315/bin/python -IB -m unittest discover \
  -s portfolio-scripts/checks -p test_registry_review_preview.py -v
.local/registry-python315/bin/python -IB -m unittest discover \
  -s portfolio-scripts/checks -p test_registry_arcr_proposal.py -v
```

The explicit local qualifier requires the fingerprinted schema at `.local/microsoft-workflowdefinition-2016-06-01.json` and the isolated CLI environment; ordinary source tests do not. Source schema validation and a local dry run are not a native import, a flow run, or operational acceptance. Before any future connector action is authored, obtain its exact operation metadata through a qualified CLI route; confirm the selected environment, solution, connection, list permissions and recovery independently. Email sending remains prohibited under the standing user instruction.
