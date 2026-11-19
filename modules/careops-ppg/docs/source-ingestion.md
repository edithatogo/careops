# Source ingestion — bounded constraints for QW1/QW3

> Current workflow baseline: [versioned register and status reconciliation](workflow-documentation.md). Dated qualification sections below retain their original scope; read the current baseline before treating an earlier limitation as current.

The attached XLSB snapshot was inspected in earlier work, not live in this setup.
It had 985 main-sheet rows, 25 columns, 15 worksheets, no native Tables, a VBA
project and two external-workbook link parts. Counts/ranges are snapshot facts,
not permanent validation constants. The main sheet is `Master Document Register`.
Preserve both `Audit Approach` columns by ordinal; preserve ambiguous dates and
review-history text before any normalization. `config/source-field-map.csv`
retains all 25 original headings and mappings from v0.4.

1. Acquire original bytes using permitted SharePoint metadata/content reads.
2. Retain the snapshot and process a separate working copy; do not execute VBA or
   refresh external links. Qualify XLSB actions against that copy only. The qualified QW3 route uses its existing Excel Online Business action and
   Office Script against an isolated copy. Recheck exact-target availability
   before changing that route; introduce no new connection or runtime.
3. Use the existing permitted fallback if needed. Renaming XLSB to XLSX is not
   conversion. Do not create a new service to solve an unproven connector problem.
4. Preserve persistent IDs and qualified aliases. Source row order, shared `ID#`
   and a title similarity score are not identity. Changed version-bearing aliases
   are reconciliation candidates, not automatic merges.
5. Update imported facts only. Local case owners, deadlines, drafts, feedback,
   decisions and notes remain team-owned. Material upstream changes create a
   reconciliation task against the case's pinned baseline.
6. Missing rows are exceptions, not retirement. Keep histories/numbering/report
   sheets out of active counts; preserve their raw source for later work.
7. Use one serial worker; account for every row, read back intended results, and
   commit a successful checkpoint only after completion. Partial writes remain
   visibly partial and do not claim to be an unchanged last-good live List.

Initial manual import and repeat/local-edit tests precede scheduling. The requested
cadence is hourly metadata checks, imports on change, and daily full reconciliation.
Do not create an unrelated reminder in ChatGPT; this cadence belongs to the existing sole
Power Automate importer. QW2 remains independent of this schedule.

Detailed action-level designs are in the user's v0.4 source package. Reuse those
only for this track; they do not make the earlier 5-List layout mandatory for QW1.


## QW3 review and operating state — 27 October 2026

The original source-sync systems build is technically complete: native acquisition,
isolated extraction, source-only reconciliation, replay/failure/recovery, changed
copy and hourly/daily cadence were qualified in the owning track. The 17 October
elapsed-day observation and earlier baseline counts remain dated evidence.

A fresh read-only audit confirms the same importer is Started with hourly Brisbane
recurrence, concurrency one and normal qualification flags off. The latest five
runs are Failed. The latest run's extraction output reports
`stale_or_invalid_source_absence_acknowledgement`; its durable failure receipt
records zero attempted writes, zero writes and zero readbacks. The preserved last
successful checkpoint is dated **21 October 2026**, with 985 readbacks and zero
writes. Current failures do not establish a fresh successful reconciliation.

This is a source/identity authority hold: an absence acknowledgement bound to an
earlier snapshot must not silently authorise another snapshot. Reconcile the
actual source absence and obtain the required exact-snapshot evidence through the
existing identity route and owner before resuming acceptance. Do not invent or
extend an acknowledgement, retire a missing item, weaken a guard or advance the
checkpoint. No source, catalogue, flow, schedule, connection, permission or
business decision was changed by this review.

The local Python adapter now validates every operation's field set, canonical
unique identity and row ordinal before any target read or patch. Malformed plans
produce a durable zero-write failure and release the worker lock, so a later valid
run can proceed. Nineteen source-sync and fourteen affected identity tests pass
on repository Python 3.15.1. This is a local adapter correction; the separately
implemented native cloud definition was inspected and preserved.

See the [archived QW3 review](../conductor/archive/qw3_safe_source_sync_20261013/review-20261027.md).
Technical archive completion does not claim a current source refresh or remove
operational holds. Exact flow bindings, run outputs and receipts remain private.
