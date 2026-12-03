# NHCDC independent table bronze intake

The selected source is IHACPA's NHCDC public-sector appendix workbook, publication
edition 2023–24. Its 24 published table worksheets are separate datasets with
literal contracts and entry points. The Table List worksheet remains source
context. No parent importer, combined observation table or mutable checkpoint is
introduced. Native delivery and scheduled-intake acceptance remain pending.

Each child keeps every explicit cell in its own source worksheet as partitioned
Parquet, together with the complete unchanged XLSM original and source context.
The selected tables contain 115,588 explicit cells altogether; these include
headers, notes, source totals, hidden rows and styled blanks. These are source
cell counts, not hospital episodes or published business-row counts.

```sh
.venv/bin/python scripts/ppg_bronze_ihacpa_nhcdc_public_1_overview.py --output /absolute/private/nhcdc_overview
.venv/bin/python scripts/ppg_bronze_ihacpa_nhcdc_public_4_acute_cost_wghts.py --output /absolute/private/nhcdc_acute_weights
```

Use the corresponding literal `ppg_bronze_<dataset_id>.py` entry point and a
different private root for every selected worksheet. All 24 identities and
worksheet mappings are in `config/bronze/ihacpa_nhcdc_public_*.json` and the
[dataset register](../config/bronze/dataset-contracts.json). Python 3.15.1 and
qualified Polars 2 are used. Add `--capture /absolute/original.xlsm` for offline
recovery; offline conversion does not advance online source state.

## Full original and source meaning

`originals/<sha>/<publisher_filename>` contains all original bytes. The observed
workbook has 25 sheets, 89 package members and an inert `xl/vbaProject.bin`
payload. No Office application, macro, formula or external link is executed.
Macro bytes and member checksums remain in the original and package inventory.
A changed/unexpected macro-part inventory is held with its original retained.

Publication edition is provenance, not a uniform data period. Many source tables
contain several years. Contracted Care retains a source heading referring to
2019–2020 through 2021–22 inside the 2023–24 publication. It is not relabelled
as newer data. Source titles, classification versions, periods, totals, codes,
units, ratios and footnotes remain as published; no cost or funding calculation
is introduced. Parsed cell values are source values, not a computed cost model.

## Files and fidelity

Each batch manifest enumerates `records-*.parquet`, `context-*.parquet` and
`workbook-context.json` by checksum, content hash and row count. Record parts
contain only the selected source worksheet. They retain source coordinates, raw
type/lexemes, decoded shared strings, formulas/cached values, XML and row/cell
attributes. Missing cells are not invented. Explicit empty, missing, suppressed
and zero remain distinguishable. Context parts retain the selected worksheet's
formatting, merges, empty-row/non-cell metadata, all package XML and every other
worksheet as XML text. Other tables are not unioned into selected table records.

All part columns undergo full frame equality on initial Parquet write. Cached
replay verifies exact original/artifact hashes, schemas, per-part content hashes,
worksheet accounting and the inert macro inventory. Record keys combine child
dataset, source checksum, worksheet and cell address. Those coordinates identify
cells only within an immutable revision; no persistent clinical business key is
claimed. No source normalization or HHS crosswalk is created.

Independent acquisition state uses real HTTP ETag/Last-Modified validators after
checking the retained full original. Refresh stays pending on failure; schema,
title/period/classification or package changes retain their original and previous
good captures. Each child has its own exclusive lock; another owner's lock is
preserved. Unknown schema variants require explicit contract qualification.

Local manifests deliberately retain `prepared_local` and `native_verified: false`.
Those fields do not prove SharePoint delivery, a scheduled flow or an operational
daily intake. The selected annual asset supports revision checks; later annual
publications need their own source/edition qualification.

Source content retains IHACPA's CC BY 4.0 publication terms, attribution and stated
exclusions, separately from Apache-2.0 project code. Original retention does not
create broader rights over third-party material.

## Native commissioning — 7 November

All 24 tables have separate literal `_provision.mjs`, `_flow.py` and
`_worker.mjs` entry points alongside their source CLIs. Each has a reserved batch
List and library, separate source root, control schema, private binding, journal,
worker lock and native checkpoint. There is no family-wide importer or union.
The static workbook source requires originals and Parquet; these control Lists
represent intake states, not a replacement for published cost tables.

The private bindings under
`.local/bronze-nhcdc-native-20261107/<dataset_id>` reference the existing
qualified workload. The initial exact absence preflight passed for all 48
reserved stores. All 24 tables passed native delivery and zero-create
replay across 115,588 selected cells. Each has an independent schedule.
All 24 natural acquisition receipts passed and each job reported exit code 0.

Use the exact dataset binding to commission one table at a time. For example:

```sh
node scripts/ppg_bronze_ihacpa_nhcdc_public_1_overview_provision.mjs .local/bronze-nhcdc-native-20261107/ihacpa_nhcdc_public_1_overview/binding.json
node scripts/ppg_bronze_ihacpa_nhcdc_public_1_overview_worker.mjs --binding .local/bronze-nhcdc-native-20261107/ihacpa_nhcdc_public_1_overview/binding.json --stage-originals
```

The source verifier is available independently without source or checkpoint
writes:

```sh
.venv/bin/python scripts/ppg_bronze_ihacpa_nhcdc_public_1_overview.py --output /absolute/private/nhcdc_overview --verify-manifest /absolute/private/nhcdc_overview/batches/<batch_id>/manifest.json
```

It checks the exact contract/batch/path, full original, every Parquet schema,
content/byte checksum, selected-sheet accounting and inert macro inventory.
Existing immutable files are never recreated through this read-only route.

The worker stages the entire unchanged workbook as `.xlsm.source`, preserving
the binary macro payload and preventing Office document property promotion.
It verifies native IDs/ETags and byte hashes, plus the retained actual source
HTTP proof. A control pins the exact selected sheet, all 25 workbook sheets,
publication edition, contract SHA and `opaque_bytes_never_execute` policy.
Publication edition never replaces the original source data-period statements.

Each generator produces a **Stopped**, serial hourly standard SharePoint
metadata admission with failure alerts Off. Generate with actual owned List/
library IDs and the existing qualified SharePoint connection reference. Inspect
and read back actions, effects, definition and connection-reference hashes before
authorised activation; source tests alone do not qualify a native save or run.

After admission, the worker uploads every record/context part and workbook
context, then the immutable native manifest. Only complete byte/value/count/
identity reconciliation allows the guarded ETag control update to Complete.
`--verify-all` reads every completed capture and refuses missing or changed files;
`--acquire` performs the selected edition's daily-after-07:00 Brisbane check, and
`--acquire-now` requests an immediate source check. Each table still needs its
own qualified scheduled job and observed automatic run.

Uncertain creates are reconciled by readback on the next invocation, without a
blind repeated send. Partial delivery preserves previous complete batches.
Unknown contracts, changed sheet/edition/macro policy, source drift and native
throttling remain visible holds. The source CLI cleans up its own acquisition
lock on normal exit/SIGTERM; other owners' locks are preserved.

Six source checks, one flow check covering all 24 tables, and four Node checks
passed. The Node cases cover independent scopes, complete cell/context/macro
inventories, uncertain upload recovery, completed-file drift and unstable ETags.
All 24 real batches passed worker-facing read-only verification with unchanged
artifact mtimes. Native delivery and timer evidence are tracked per table.
