# ABS complete dataflow source capture

Four separate source contracts and literal CLI entry points retain the selected
complete SDMX dataflows. This increment captures unchanged original HTTP bodies
and validates full transport, CSV structure and metadata. Parquet preparation and observation-key validation are implemented as a separate
step. Full SharePoint List delivery and recurring acceptance remain pending.
No native completion or qualified ABS runtime is claimed.

| Dataset | Pinned dataflow | Full response observations |
| --- | --- | --- |
| abs_erp_sa2 | ERP_ASGS2021 1.0.0 | 4,145,325 |
| abs_lfs_monthly | LF 1.0.0 | 434,496 |
| abs_census2021_age_sa2 | C21_G04_SA2 1.0.0 | 912,186 |
| abs_census2021_occupation_sa2 | C21_G60_SA2 1.0.0 | 894,300 |

The ERP identifier is retained for compatibility; its selection includes all
published region types: AUS, STE, GCCSA, SA2, SA3 and SA4. Both selected Census
dataflows also include these source region types. No SA2-only reduction, Queensland
filter, shortened time range or observation cap has been introduced. Exact periods,
classification/vintage, source codes, values and attributes remain in the originals.

```sh
.venv/bin/python scripts/ppg_bronze_abs_erp_sa2.py --output /absolute/private/abs_erp
.venv/bin/python scripts/ppg_bronze_abs_lfs_monthly.py --output /absolute/private/abs_lfs
.venv/bin/python scripts/ppg_bronze_abs_census2021_age_sa2.py --output /absolute/private/abs_census_age
.venv/bin/python scripts/ppg_bronze_abs_census2021_occupation_sa2.py --output /absolute/private/abs_census_occupation
```

Use a different root per dataset. The selected repo-local runtime is Python
3.15.1. Public API GETs require no new client, consent, premium connector or API
key. The collector accepts only each pinned `/all?format=csv` query and exact
versioned metadata reference. It rejects first/last-observation, period-limit or
unqualified updated-after substitutions in the source contract.

## Unchanged originals and full response checks

The APIs support gzip transport. Each complete response body is retained byte for
byte at `originals/<sha>/<dataflow>.data.csv.gz` or the corresponding structure
XML filename; identity responses omit `.gz`. The gzip is the publisher's original
HTTP content encoding, not a recompressed local substitute. HTTP URL, method,
request format, encoding, response metadata, retrieval time, byte count and SHA-256
are retained. Keep originals immutable; decompress a copy when needed.

The four data bodies total 53,825,368 compressed bytes and 402,847,721 decoded CSV
bytes. Their 6,386,307 observations were checked through CSV EOF and the gzip
CRC/trailer. Metadata originals retain complete referenced structures/codelists.
The parser verifies exact agency/dataflow/version, the dataflow's DSD reference,
ordered dimensions and declared CSV attributes. Every CSV row must have the full
column count, exact dataflow identifier and nonempty dimension codes. Counts are
source-capture accounting, not a clinical/statistical summary or a List count.

Streaming keeps memory bounded; compressed/decoded byte and free-space guards
retain incomplete downloads as partial files. Unknown content encoding, malformed
CSV, wrong metadata/reference/version, changed schema, truncation or exhausted
source-storage bounds hold the capture without advancing its local source state.
No retry hides the first failure. No public source is modified.

## Capture state and next implementation

Each dataset has its own acquisition lock, source state, attempts, original files,
transport receipts and capture manifests. A capture deliberately records
`captured_source_only`, `parquet_prepared: false`,
`sharepoint_list_verified: false` and `native_verified: false`. `last_captured`
is a local source checkpoint, not a dual-destination success watermark. Prior
good captures and every acquired original remain available after a failed refresh.

Add `--receipt /absolute/private/captures/<capture>.json` to verify a retained
complete capture without another network request. It must belong to the same
contract/root and prove the exact full source URLs. Offline inspection does not
advance online state. Never remove another owner's acquisition or SDK lock.

Next: complete the full matching dedicated List and native stores/flow/job per
dataflow. List volume, indexed/paged queries, recovery and ongoing runtime remain
unqualified. The retained raw and Parquet manifests are local evidence only.
A difficult large List is not permission to aggregate, sample or drop source rows.
Gzip byte hashes and response row order alone will not be treated as observation
revision identities. API delta/deletion behavior remains unqualified; no source
absence is treated as deletion.

The [ABS API user guide](https://www.abs.gov.au/statistics/application-programming-interfaces-apis/data-api-user-guide)
documents the GET, CSV and observation/update modifiers. Modifier availability
does not establish dataset-specific delta semantics. Source data retains ABS
Creative Commons Attribution 4.0 terms and stated exceptions, separately from
Apache-2.0 code. No HHS joins, inferred classifications, calculations, summaries,
silver/gold output or notifications are introduced.


## Full observation Parquet and stable revision identity

After a complete source capture, prepare all observations using the same literal
entry point and independent output root:

```sh
.venv/bin/python scripts/ppg_bronze_abs_erp_sa2.py --output /absolute/private/abs_erp --prepare
.venv/bin/python scripts/ppg_bronze_abs_lfs_monthly.py --output /absolute/private/abs_lfs --prepare
```

The default input is that dataset's `last_captured` receipt. Add `--receipt` to
select an exact retained capture. Preparation does not make another network
request. It validates the complete source URLs, version/DSD, original hashes,
CSV EOF/CRC and captured count again while reading the full source. Both capture
and preparation honor the same exclusive dataset lock.

Each source key includes dataset, agency, dataflow/version and every ordered
publisher dimension/code pair, including period. A duplicate dimension/period
key holds the new preparation and preserves its original; observations are never
silently deduplicated. Process-local SQLite scratch has a 3 GiB page limit in RAM,
not a shared or persistent disk database. Source storage bounds remain enforced.

Logical batch identity combines the contract, complete sorted source content and
semantic SDMX structure. Gzip framing, CSV response order, XML framing whitespace,
unordered code/artefact collection order and the SDMX transport Header do not
create observation revisions. Dimension positions and every meaningful structure/
code/label text and attribute remain in the fingerprint; changed values, attributes
or classification labels create a separate retained batch. All original metadata,
including its Header, stays unchanged and remains linked to its source capture.

Every source CSV column remains a Parquet string. Numeric source lexemes, codes,
leading zeroes, empty values and suppression markers are not converted, trimmed
or recomputed. Parts also retain `BronzeDatasetId`, `SourceKey`, `ObservationKey`,
`BatchId` and exact `SourceRecordJson`. The observation key combines source key
and logical batch for explicit revision membership. No classification, geography
or clinical crosswalk is applied.

`batches/<batch>/manifest.json` enumerates bounded `records-*.parquet` and
`schema-context.json` artifacts. Initial write checks full source-to-frame and
Parquet equality. Full validation then checks every row, source key, source JSON,
part schema/hash/count and sorted content against the complete source. Unchanged
replay verifies existing immutable parts and creates no replacement Parquet.
Each additional response still retains its own originals and a preparation
receipt linking it to that same logical observation batch.

The `list_payload_rows` helper in `ppg_bronze_abs_prepare.py` streams every source
column and record identity from an exact verified part. It does not generate a
large JSON summary or discard source rows. Source field encoding, actual native
List values/scale/recovery and completed-batch queries must still be qualified
against the dedicated List.

Preparation manifests record `prepared_local`, `source_key_uniqueness_verified`,
`list_payload_prepared_local`, `native_verified: false` and
`sharepoint_list_verified: false`. `state/preparation.json` keeps local prepared
and pending states separate from raw capture state and any future native success
watermark. Failure leaves the previous prepared batch available. No missing
observation becomes a deletion, and earlier completed source revisions remain.


## Current local acceptance and interrupted ERP recovery

LFS, Census age and Census occupation have fully verified prepared Parquet for
434,496, 912,186 and 894,300 observations respectively (14, 24 and 25 parts).
Real fresh-source acquisition and complete replay reused each existing batch
without replacing Parquet artifacts. Census metadata response bodies changed,
while their semantic structures and observation batches remained identical.

ERP has all 4,145,325 observations in 125 staged parts. The initial preparer exited
after writing its manifest but before final validation/promotion. Its PID is gone.
A separate read-only pass verified every artifact, schema, row/key/content hash
and original link, and confirmed the stage stayed unchanged. Its abandoned
acquisition lock is retained under the supplied AGENTS.md rule; explicit release
permission is pending. The ERP preparation checkpoint and subsequent fresh-source
replay remain incomplete. Never treat a staged manifest as a promoted checkpoint.

All four outputs total 188 physical Parquet parts and 571,034,542 bytes, including
the verified ERP stage. Originals stay unchanged. Source keys are unique; this
does not establish any native List, SharePoint output or recurring acceptance.
Six focused preparation checks cover exact source fields, order/gzip/Header
independence, value/label revisions, duplicate-key holds, artifact drift, lock
preservation and normal CLI termination cleanup.

The CLI now unwinds its own finally blocks on normal SIGTERM, preserving originals
and releasing only its own matching dataset lock. Hard termination can still
leave a lock/stage requiring owner review; there is no automatic stale-lock
removal. Current ERP and SDK locks have not been removed or bypassed.


## Full ABS payload memory qualification — 7 November

The actual complete Node/Python loaders passed in separate Node processes with
a 3,072 MiB JavaScript heap limit; no rows/parts were sampled or written to a
JSONL staging file. Monthly LFS loaded 434,496 rows/14 parts with observed peak
heap 353,884,920 bytes; Census age loaded 912,186/24 with 598,136,208 bytes;
Census occupation loaded 894,300/25 with 611,016,120 bytes. Private exact-batch
receipts and the runner remain in `.local/bronze-abs-memory-20261107`.

This qualifies complete payload-array loading only. It does not qualify the
additional native readback arrays/maps, reconciliation memory, List thresholds,
ERP's larger staged batch or unattended runtime. Those remain open. No source
file, native object, auth state, existing lock or other-owner scope was changed.


## Complete ABS reconciliation memory check — 7 November

Actual full prepared payloads passed zero-write reconciliation against two
independently JSON-serialized simulated native readbacks, including complete
source field/identity and Notes/ID comparisons. Separate Node processes used a
3,072 MiB heap limit: LFS 434,496 rows observed 1,044,098,528 heap bytes; Census
age 912,186 observed 1,912,009,880; Census occupation 894,300 observed
1,952,158,032. All 2,240,982 rows verified, with no native writes or requests.
Private exact-batch results are `.local/bronze-abs-memory-20261107/reconciliation-verification.json`.

This qualifies the in-process full-array reconciliation model, including
independent readback object/string allocation. It does not qualify actual
SharePoint pagination/thresholds/permissions, network overhead, ERP's larger
batch or the unattended driver. These native/scale/operational checks remain
open. No source file, native object, existing lock, auth state or other-owner
scope was changed.
