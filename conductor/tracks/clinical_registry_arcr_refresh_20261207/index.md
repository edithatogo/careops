# ARCR source refresh and enrichment

**Status:** in progress. The operator-run comparison and no-change replay passed. Native staging and conditional updates remain unverified. [Specification](spec.md), [task plan](plan.md), [executable task ledger](tasks.json), [metadata](metadata.json), [source and system reconciliation](reconciliation.md). The companion [review-cycle track](../clinical_registry_governance_20261207/index.md) is independent of source comparison.

The [Australian Register of Clinical Registries](https://www.safetyandquality.gov.au/data-and-measurement/clinical-quality-registries/australian-register-clinical-registries) currently publishes a 15-column HTML table. No documented ARCR API or machine-readable download was established in the bounded search. A standard SharePoint flow can process a staged snapshot; acquiring the public page is a separate transport decision and must not be represented as a qualified native connector.

The user states that internal reuse is within the source terms. Retain the source attribution, link and applicable terms; keep operational data and source captures out of Git. No owner assignment is needed for local source comparison. The source includes a [local capture adapter](../../../portfolio-scripts/registry_arcr_capture.py), a [no-write comparison CLI](../../../portfolio-scripts/registry_arcr_preview.py) and a [comparison-only schema overlay](../../../portfolio/registry-participation.arcr-overlay.v1.json). The adapter extracts only IDs from a pinned complete target snapshot and never fetches or infers participation. Local output is a preview, not a native update.

A [manual flow preview](../../../portfolio/clinical-registry/flows/README.md) consumes the comparison without any connector or write. The isolated Power Automate CLI can validate the artifact's outer shape in a dry run; connector qualification and native update behavior remain open.

From the repository root, compare independently captured private observations with the repo-local Python 3.15.1 interpreter. Supply their separately recorded hashes and the target observation time; use a new output path under ignored `.local/` each time:

```sh
.local/registry-python315/bin/python -IB portfolio-scripts/registry_arcr_preview.py \
  --source <private-source.json> --source-sha256 <source-sha256> \
  --target <private-target.json> --target-sha256 <target-sha256> \
  --target-observed-at <timestamp-with-timezone> --output .local/<new-preview.json>
```

The CLI does not acquire data, connect to SharePoint, send messages or produce an update payload. Shell placeholders above must be replaced with quoted paths and literal values. The preview reports source field names and holds, not source values. Preserve the input and target observation receipts separately; a retained snapshot is not a current live read.
