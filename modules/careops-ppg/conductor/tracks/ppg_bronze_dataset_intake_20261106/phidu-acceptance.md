# PHIDU native intake acceptance — 7 November

All three independent native intake routes passed full original/Parquet/context
delivery, zero-create historical/current replay and actual automatic timer
acceptance. PHN/PHA retained both variants and its first automatic run exited
zero with two known/completed batches, no pending refresh and zero view writes.
This checkpoint does not close daily-after-07:00,
directory registration, main integration or other dataset families.

| Product | Observed full worksheet sets | Explicit source cells |
| --- | --- | --- |
| Queensland PHA | 102 and 103 sheets | 1,685,366 and 1,792,402 |
| Queensland LGA | 100 and 97 sheets | 568,577 and 529,029 |
| Australian PHN/component-PHA | 103 and 102 sheets | 6,081,359 and 5,699,958 |

These are source-cell inventory counts, including styled blanks, headers and
source totals. They are not counts of people, analytical observations or a union
of the overlapping workbook revisions.

## Original and output fidelity

Every capture retains the complete unchanged original and all explicit cells in
partitioned Parquet, plus worksheet/package context. Native readback checks file
identity, stable ETag, exact bytes and SHA-256. An immutable manifest enumerates
every record/context part, row count and checksum. A batch becomes Complete only
after the original, all parts, workbook metadata and manifest reconcile. Pending
and previously completed captures remain distinct and retrievable.

Originals use neutral `.xlsx.source` names, preventing Office property promotion
from changing their bytes. Publisher filenames remain in the manifest. Source
HTTP receipts retain actual URL, acquisition time, size and response metadata;
these are not replaced by the later upload time. All data remains under PHIDU's
CC BY-NC-SA 3.0 AU and attribution, separately from Apache-2.0 code.

Cells preserve original type, raw lexemes, decoded text, cached formula results,
explicit blank/value presence, cell XML and cell/row attributes. Merged headers,
styles/number formats, shared strings, hidden sheets, empty rows, notes, source
totals and all other package XML remain in context. Binary assets remain in the
checksum-verified original and part inventory. No formulas, macros, external
links, projections or statistical summaries are executed or recomputed.

## Real changed-source and historical-contract behavior

All three fixed publisher URLs returned different complete workbook variants.
Unknown worksheet sets were held, their originals and HTTP evidence retained,
and prior good captures stayed Complete. The observed full schemas were then
versioned without dropping or aliasing indicators. Retrieval order is not treated
as publisher release order or proof of the newest data.

For LGA and PHN/PHA, native delivery had already completed before another variant
appeared. Their exact earlier contracts remain frozen in private bindings.
Historical captures are validated and replayed using those snapshots; new schemas
do not reinterpret or overwrite prior output. Frozen contracts must match the
dataset, publisher URL and licence. Inventories retain all known batches.

The first LGA schema extension produced an additional contract-version batch of
the same 100-sheet original; it is retained transparently. Later byte-identical
acquisition can reuse an exact qualified frozen-contract batch. Thus native batch
counts and unique publisher-original counts are reported separately.

## Separate ongoing runtime

Each product has its own 16-field control List, document library, literal hourly
serial standard SharePoint admission flow, CLI worker and private inventory,
staging records, journal and locks. Cloud actions bind exact original metadata,
source URL, sheet schema/count and control preimage, with retry-none and ETag
guards. Definitions/connections are checked against complete native readback;
failure alerts are Off. No premium or notification actions were introduced.

Source cells remain in full Parquet; static-product control Lists are not passed
off as API observation mirrors. The default paged `Complete source captures`
view filters out pending batches; `All intake states` exposes them explicitly.
The `ParquetPath` is the batch folder, and its manifest identifies record and
context parts with their separate schemas.

Dedicated 300-second owner-local jobs poll for admitted work and check the public
source once per Brisbane day after 07:00. Hourly cloud admission can add an hour
of latency. The Mac must be awake/logged in and its external data volume mounted.
Natural daily acquisition and wider operating availability remain separate from
the technical commissioning checks.

Private native receipts and bindings remain under the three
`.local/bronze-phidu-*-20261107` roots, with external data roots recorded in the
handoff. Keep this worktree and its frozen contracts/journals with their active
owner. [Operator commands](../../../docs/bronze-phidu-intake.md) cover polling,
conditional acquisition, historical replay and pending-refresh recovery.
