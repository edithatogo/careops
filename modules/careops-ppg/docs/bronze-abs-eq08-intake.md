# Separate quarterly LFS occupation source intake

`abs_lfs_occupation_quarterly` retains the full ABS EQ08 workbook and every
publisher Data 1 row. It is independent of the monthly LF API dataset, with its
own original/batch namespace, discovery, HTTP captures, lock and source state.
The reserved flow is `bronze_abs_lfs_occupation_quarterly_intake`. Native stores,
flow, recurring job and native acceptance remain pending.

The observed latest-release page links the March 2026 workbook. Its 801,208
source rows cover 159 mid-quarter months, August 1986 through February 2026.
Those are observed source properties, not an inferred release-calendar SLA.

```sh
.venv/bin/python scripts/ppg_bronze_abs_lfs_occupation_quarterly.py --output /absolute/private/eq08
```

The Python 3.15.1 CLI discovers exactly one same-publisher EQ08 link from the
maintained latest-release page. Ambiguous/foreign links hold the intake. Each
new or revised source URI/body is retained as an immutable publication capture.
Real ETag/Last-Modified validators are used only after verifying the retained
original and exact same source URL.

For diagnosed offline recovery, add `--capture /absolute/original/EQ08.xlsx` and
`--source-url` with its exact qualified publisher release URL. Offline conversion
does not advance online source state or prove source currency. Use a distinct
root; another owner's lock is preserved. Normal CLI SIGTERM unwinds its own
cleanup, without removing an existing stale lock from another process.

## Source grain and meaning

Data 1 is the long-form source table: mid-quarter month, sex, state/territory and
occupation label, with employed total in thousands and hours actually worked in
all jobs in thousands of hours. Preserve every hierarchy/total row the publisher
supplies. No age dimension or newer classification is inferred. Table 1 is the
publisher's presentation, retained as context rather than unioned into a second
observation grain.

Data 1 declares ASGS 2011 and ANZSCO 2013 v1.2. The presentation sheet separately
states ASGS 2016. Both source statements remain unchanged. The pipeline does not
resolve that conflict, reclassify codes or create an HHS crosswalk. Full source
occupation labels, including any leading-zero prefixes, remain intact.

Excel date serials and the workbook's 1900/1904 date system are retained.
`MonthIsoText` is only a mechanical calendar representation; fictional Excel
leap-day, fractional/non-month date values or unqualified representations hold
the capture. Numeric measure lexemes remain strings; missing/empty, suppression
markers, zero and cached formula values are not recomputed or coerced. No FTE,
benchmark, forecast or derived summary is produced.

## Originals, parts and recovery

The complete unchanged 56,035,700-byte workbook remains at
`originals/<sha>/EQ08.xlsx`. The observed package has 32 members and no VBA payload.
Every package member is checksum-inventoried. XML outside Data 1, including the
presentation and pivot cache, remains in bounded context chunks. Binary assets
remain in the full original. No formula, macro, link or pivot refresh is executed.

The qualified snapshot has 117 record and six context Parquet parts, 132 context
records and 177,631,394 total Parquet bytes. The largest part is 3,289,029 bytes.
The manifest enumerates every artifact by SHA-256, content hash and row count.
All six source columns, cell types/raw lexemes/decoded values, formula/cache XML,
row attributes and explicit extra styled cells remain available. Source headers,
metadata, formatting and the full workbook stay accessible for interpretation.

Natural keys use the publisher month/sex/state/occupation dimensions and their
declared header/vintage, without row order. Duplicate keys hold the new source;
no row is silently dropped. Each file/release revision has explicit immutable
batch/observation identity. Bounded process-local SQLite validates keys and
orders records; every source frame and complete Parquet roundtrip is compared.
Source/archive/storage bounds hold failures with the original retained.

A real fresh discovery and conditional recheck returned HTTP 304; complete
cached schemas, artifact/content hashes and record/context counts reconciled,
reusing the same batch. Five focused tests cover exact values/date systems,
classification/header holds, duplicates, archive macros, original retention,
conditional replay, drift and another owner's lock.

Local manifests retain `prepared_local` and `native_verified: false`. They do
not prove SharePoint delivery or an ongoing timer. This is a static workbook
product: its contracted stores are original plus Parquet, rather than a required
API observation List. Source content retains ABS CC BY 4.0 terms/attribution and
exceptions separately from Apache-2.0 code.

## Dedicated native delivery package

The source verifier, provisioner, stopped flow builder and worker are prepared
locally. Reserved titles are `Bronze ABS EQ08 Batches` and
`Bronze ABS EQ08 Files`; the former is an intake control List. This static product
retains the unchanged full workbook, all 117 record and six context Parquet parts,
workbook context, actual HTTP provenance and a completed-batch manifest. It does
not create an API observation List or share monthly LFS state.

Read-only local verification uses the repo-local Python 3.15.1 interpreter:

```sh
.venv/bin/python scripts/ppg_bronze_abs_lfs_occupation_quarterly.py \
  --output /absolute/private/eq08 --verify-manifest /absolute/private/eq08/batches/BATCH/manifest.json
```

It verifies the exact source URI/body/contract identity, every artifact hash,
complete Parquet schemas and content/row counts, with no fetch, state update or
missing-batch creation. On the actual 801,208-row batch it preserved size and
nanosecond mtime for every source/state/artifact file. Native-input verification
also reconciled all 124 artifacts and the actual 56,035,700-byte HTTP source proof.

Qualify the exact native targets using `node tools/bronze/eq08-preflight.mjs PRIVATE_BINDING`. The literal
provision entry point is
`node scripts/ppg_bronze_abs_lfs_occupation_quarterly_provision.mjs PRIVATE_BINDING`.
Retain native store/schema/effects readback before staging originals with the
literal worker and its `--binding PRIVATE_BINDING --stage-originals` options.

Build the separate stopped metadata admission with
`.venv/bin/python scripts/ppg_bronze_abs_lfs_occupation_quarterly_flow.py --binding FLOW_BINDING --output NEW_FLOW_JSON`.
Its standard SharePoint route admits only exact same-publisher monthly release
paths for `EQ08.xlsx`, with pinned sheet, contract, workbook policy and control
preimage. It runs hourly and serially, with notifications off. Save/read back and
pin its definition plus connection references; qualify activation before starting
it. The CLI then validates the full workbook and every Parquet part before the
immutable manifest and ETag-guarded Complete checkpoint.

`node scripts/ppg_bronze_abs_lfs_occupation_quarterly_worker.mjs --binding PRIVATE_BINDING --verify-all`
verifies all completed batches without silently recreating their missing native
files. Uncertain writes stop for readback, without automatic resend. `--acquire`
attempts separate source discovery once per Brisbane day after 07:00. An existing
Complete checkpoint is acceptance reuse; a new full physical replay requires
`--verify-all`. Unknown contracts/batches, drift, missing files and foreign locks
remain explicit recovery holds.

Native commissioning passed the exact target absence check, provision,
original and HTTP proof staging, Started admission and real recurrence.
Delivery and zero-create replay verified 801,208 rows and all 124 artifacts.
The dedicated 300-second job completed its first natural acquisition with
HTTP 304 and exit code 0. Exact object, definition and connection pins and full native receipts
remain in the private binding root.
