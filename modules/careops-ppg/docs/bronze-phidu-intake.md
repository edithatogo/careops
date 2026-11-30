# PHIDU workbook-cell bronze intake

Three separate products are selected: Queensland PHA, Queensland LGA, and the
Australian PHN/component-PHA workbook. Each retains the entire publisher workbook
and every explicit cell, including styled blanks, totals, cached formulas,
multirow headers, notes and hidden sheets. This is worksheet/cell grain, not a
harmonised indicator table or an HHS summary. Source data retains **CC BY-NC-SA
3.0 AU**, including its non-commercial/share-alike limits and PHIDU attribution.
The code's Apache-2.0 licence does not replace these terms.

Local acquisition/conversion and separate native delivery are implemented.
Native/timer acceptance is recorded separately in the track. Local manifests keep
`prepared_local` and `native_verified: false`; those alone never prove hosting.

From the bronze lane's repository root, use the qualified Python 3.15.1:

```sh
.venv/bin/python scripts/ppg_bronze_phidu_pha_qld.py --output /absolute/private/phidu_pha_qld
.venv/bin/python scripts/ppg_bronze_phidu_lga_qld.py --output /absolute/private/phidu_lga_qld
.venv/bin/python scripts/ppg_bronze_phidu_phn_pha.py --output /absolute/private/phidu_phn_pha
```

Use different roots and one writer per product. An existing acquisition lock holds
a second invocation; do not remove another process's lock. For recovery of a known
source original, add `--capture /absolute/private/original.xlsx`. Offline recovery
does not update the online acquisition watermark or establish publisher currency.

## Exact values and bounded physical parts

`originals/<sha>/<publisher_filename>` contains unchanged bytes. Immutable batches
contain `records-*.parquet`, `context-*.parquet`, `workbook-context.json` and a
manifest. Physical partitioning preserves the complete selection. Read record
parts as one source-cell dataset; context parts have a different schema and are
read separately. No part is silently omitted or replaced by a summary.

Record columns preserve dataset/batch/original identity, worksheet and package
part, cell address, row/column, original cell type, value-element presence, raw
value, decoded source text, formula XML, cell XML and cell/row attributes. Numeric
values, date serials, leading zeros, error/suppression strings and cached results
are never coerced into binary floats. Formulas, macros and external links are not
executed. No missing cells are invented; an explicit blank cell remains distinct
from an absent cell. Source cell keys use coordinates only within an immutable
workbook revision and make no cross-release business identity claim.

Context retains worksheet structure, merges, dimensions, empty rows, row metadata,
shared strings, styles/number formats, relationships and all other XML package
parts. Row-context XML excludes cells already stored in records. Large metadata
text is chunked without truncation. Exact binary/non-XML assets remain in the full
original, with every package part's checksum and size in the inventory.

Streaming worksheet parsing and bounded Parquet fragments avoid constructing the
complete workbook grid in memory. Every source/frame field is checked before
write, and every resulting Parquet part is read back. Cached replay verifies all
part identities, schemas, counts, content and byte checksums against the immutable
source/contract. Unknown sheets, corrupt packages, duplicate coordinates, unsafe
relationships or macro payloads hold conversion while retaining the original.

## Publisher URLs returned different observed workbook variants

Repeated GETs returned PHA workbooks with 103/102 sheets, LGA with 100/97 sheets,
and PHN/PHA with 103/102 sheets. All full originals are retained. Observed schemas
are explicitly versioned, and every sheet in each response is included. Unknown
variants still hold. Module names are not treated as interchangeable, and absence
in one capture never deletes previous captures or reconstructs missing indicators.

When an already hosted contract is extended, its exact earlier contract remains
frozen in the private binding. Earlier batches are replayed against that snapshot,
not reinterpreted under the new schema. A byte-identical source can reuse that
fully qualified batch after an extension. Frozen contracts must retain the same
dataset, publisher URL and licence; mismatches hold. Private inventories keep all
known batches and cannot shrink because an earlier source disappears from a poll.

Retrieval order does not establish publisher release order. Original document
properties and HTTP metadata are retained, but their dates are not promoted into
an independently verified publication date. The intake records an observed
capture, not a guarantee that the response is the newest publisher release.

## Refresh and recovery

Online acquisition saves private HTTP receipts and an independent
`state/acquisition.json`. Conditional requests reuse only an original whose bytes
still match its retained checksum. An HTTP 304 still requires complete cached
partition accounting. New bytes produce another immutable batch.

The refresh remains pending until full preparation and its receipt succeed.
Failed schema/ZIP/HTTP checks leave the previous good capture intact and cannot
make it look like a successful refresh. Originals, output data and detailed
receipts remain outside Git. Keep both qualified PHA variant batches in the
native deployment scope; deploying only the last observed response would lose an
already acquired publisher revision.

## Native delivery and normal polling

Each product has its own `Bronze PHIDU PHA QLD`, `Bronze PHIDU LGA QLD` or
`Bronze PHIDU PHN PHA` control List/library pair (Batches/Files suffixes), literal
hourly admission flow and independent local worker. The flow reads only original
file metadata through the standard SharePoint connector, binds the exact source
URL, schema/sheet count and control preimage, then admits it for full CLI validation.
Human failure alerts remain Off. No premium or notification action is used.

The library retains `original-<batch_id>.xlsx.source` unchanged. Download and rename
a copy to its publisher filename to open it as Excel. An immutable source-HTTP
receipt also retains acquisition URL, time, size, checksum and response metadata.
Within a batch-named folder, all record/context Parquet parts, workbook context
and native Complete manifest remain immutable. The control's `ParquetPath` is
that folder; read only `records-*.parquet` for the cell frame and context parts
separately. The manifest enumerates every part, count and checksum.

```sh
node scripts/ppg_bronze_phidu_pha_qld_worker.mjs --binding /absolute/private/pha/binding.json --acquire
node scripts/ppg_bronze_phidu_lga_qld_worker.mjs --binding /absolute/private/lga/binding.json --acquire
node scripts/ppg_bronze_phidu_phn_pha_worker.mjs --binding /absolute/private/phn/binding.json --acquire
```

Dedicated 300-second LaunchAgents run these commands. Public source acquisition
occurs once per Brisbane day after 07:00. Hourly cloud admission can add up to an
hour of latency. The Mac must be awake/logged in and its external data volume
mounted. Actual daily acquisition and wider directory acceptance remain open
until witnessed; this is an owner-local conversion runtime.

The default `Complete source captures` view shows only completed snapshots with
their schema, sheet/cell counts and output links. `All intake states` also shows
pending controls. These views do not identify a newest publisher release or
combine overlapping revisions. PHA retains both qualified variant captures.

Ordinary polling resumes missing work by reading actual existing identities and
files before sending anything. An unknown upload/create result is never blindly
resent; native Retry-After holds persist. Already-completed files are immutable,
and full replay refuses missing artifacts rather than repairing them silently.
Only a reconciled original, every Parquet/context part and immutable manifest
permit an ETag-protected Complete checkpoint.

`--acquire-now` forces a diagnosed public refresh; `--verify-all` verifies every
completed capture and requires unchanged checkpoints. Initial `--stage-originals`
is for owned destinations before a flow exists. Once a binding has a flow ID it
also requires the exact started definition/connection/alerts preflight. Keep
private bindings, frozen contracts, inventory, staging receipts, locks and journals with their
existing native owner. Do not move/prune the active worktree during integration.
