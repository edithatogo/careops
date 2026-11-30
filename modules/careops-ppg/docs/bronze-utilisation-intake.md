# MBS and PBS bronze resource intake

MBS and PBS are separate products with literal CLI entry points and separate
contracts. Each selected resource/revision retains its own original, Parquet,
context and immutable local manifest. These are local acquisition/conversion
tools. Dedicated SharePoint stores, admission flows and recurring workers extend
this route; native/timer acceptance is recorded separately in the track audit.

From the bronze lane's repository root, use the verified repo-local Python 3.15.1:

```sh
.venv/bin/python scripts/ppg_bronze_mbs_item_monthly.py --output /absolute/private/mbs_item_monthly
.venv/bin/python scripts/ppg_bronze_pbs_item_monthly.py --output /absolute/private/pbs_item_monthly
```

Use different output roots. Each product has its own exclusive acquisition lock
and resource checkpoints. Do not remove an active lock or start a second writer.
An absent resource in CKAN remains selected at its previously qualified URL;
absence does not delete history. New matching releases are discovered within the
same pinned Services Australia package. Medicare enrolment and PBS ATC products
are excluded. Changed/missing publisher licence metadata holds intake.

The initial selection contains 34 resource files per product, including historical
half-year files and recent monthly files. Preserve each release independently.
Their coverage overlaps: summing or concatenating the files into an analytical
series would double-count observations. This intake performs no cross-release
union, deduplication, aggregation or HHS join. Selected files have published state
grain; they do not establish SA3, postcode, age or sex coverage.

## Output and source fidelity

- `metadata/<sha>.json` retains exact CKAN discovery bodies.
- `originals/<sha>/<publisher_filename>` retains unchanged original CSV bytes,
  including BOM, quoting and physical line endings.
- `batches/<batch_id>/records.parquet` retains all eight publisher fields as
  strings plus dataset/resource identity, source logical-record position,
  fingerprint-based key, duplicate occurrence and exact parsed field-array JSON.
- `context.parquet` retains preambles, headers and blank/whitespace records.
  Source-published unlabelled measure-only rows retain their empty dimensions and
  measure text in records, and are explicitly identified by source-record number
  in context as `unlabelled_measure_row`. No item, year or total label is invented.
- `csv-context.json` records the resource, headers and interpretation policy.
- `manifest.json` records checksums, counts, schema/contract identity and source
  attribution. `prepared_local` and `native_verified: false` are intentional.
- `captures/` retains immutable HTTP/body/metadata/batch provenance. Mutable
  `state/acquisition.json` indexes successfully prepared resources, durable
  selections and pending refresh attempts. A failed refresh keeps its prior good
  batch but cannot make that old revision look newly current.
- `inventories/` is written only after every selected resource has prepared.
  It proves local preparation, not a completed hosted intake.

Leading-zero/alphanumeric item codes, suppression, empty strings, thousands
separators, currency symbols, decimal text and embedded quoted line breaks remain
strings. UTF-8 with optional BOM and the exact eight-field header are qualified.
Unknown encoding, row widths, headers or textual footers hold conversion while
retaining the original. Source keys use resource/capture identity, row content
and duplicate occurrence; row position alone is never persistent identity.

Every field is checked through Parquet write/read. Conversion uses bounded
10,000-record fragments and ordered streaming consolidation, rather than loading
the complete historical corpus into one dataframe. The largest observed source
is 46.4 MB; the qualified per-response cap is 64 MiB. No truncation is accepted.

## Resume and revised releases

Rerun the same product command after a terminal failure has been diagnosed. The
worker checks a retained original's checksum before sending conditional requests.
An HTTP 304 reuses only that exact verified original and rechecks its immutable
artifacts/accounting. A changed body or resource descriptor produces another
immutable batch. Successful earlier resources remain checkpointed if a later
resource fails; no whole-product success inventory is written for a partial run.

For offline recovery, `--metadata-capture /absolute/private/package.json` uses a
retained discovery body while still checking each selected public resource. This
does not substitute for scheduled acquisition evidence. Source files, receipts,
native IDs and private output roots stay outside Git. Services Australia data
retains CC BY 3.0 Australia and its attribution; the repository code's Apache-2.0
licence does not replace the publisher's terms.

## Independent native delivery

Each product has a dedicated control List and document library: `Bronze MBS Item
Batches`/`Bronze MBS Item Files` and `Bronze PBS Item Batches`/`Bronze PBS Item Files`.
These are static source files; the Lists hold intake controls, while the complete
source records remain in Parquet. No metadata-only row set is substituted for a
required API observation mirror.

Each literal cloud flow uses only the standard SharePoint connector. Its hourly,
serial queue admits that product's `Acquired` controls after checking the exact
original's file ID/path/size and unchanged control preimage. The independent CLI
worker then validates the full bytes and source fields, writes and reads back
Parquet/context/manifest files, and uses an ETag-protected update to mark that
resource `Complete`. Flow definitions, connector bindings and failure-alerts-Off
state are pinned and checked before delivery. No notifications are introduced.

The native original is `original-<batch_id>.csv.source`; the manifest retains its
publisher filename. Rename a downloaded copy to that original filename to use it
as CSV. Exact CKAN bodies also remain in the library under neutral `.json.source`
names. No original, completed manifest or prior revision is overwritten.

For normal polling/resume, use only the corresponding owned private binding:

```sh
node scripts/ppg_bronze_mbs_item_monthly_worker.mjs --binding /absolute/private/mbs/binding.json --acquire
node scripts/ppg_bronze_pbs_item_monthly_worker.mjs --binding /absolute/private/pbs/binding.json --acquire
```

Separate 300-second LaunchAgents run these commands. Acquisition checks occur once
per Brisbane day after 07:00; an unchanged public resource can return HTTP 304.
The hourly cloud admission can add up to an hour of queue latency. The Mac must
be awake and logged in, and the retained external data volume must be mounted.
This route does not claim a continuously available cloud conversion service.

The worker stages only new/unconfirmed batches during ordinary polling. It checks
the existing control identity before any uncertain create is resumed. An immutable
staging receipt avoids re-downloading every historical original on each five-minute
poll. Known pending source refreshes keep whole-product completion false, even
when a prior good revision remains visible. Native throttling holds are retained;
no mutation is blindly retried. Keep private bindings, locks, journals and native
recovery with this lane's owner.

For a diagnosed source refresh, `--acquire-now` requests a fresh full selection.
For explicit acceptance, `--verify-all` reads back every completed resource and
requires zero creates, stable source fields and unchanged Complete checkpoints.
It refuses to repair a missing completed artifact during replay. Initial
`--stage-originals` is for new owned destinations before a flow exists; it does
not bypass the flow definition guard once that binding has a flow ID.

The default List view, `Complete resource revisions`, exposes only completed
resources and their original/Parquet/manifest paths. `All intake states` includes
pending controls with their state visible. Both views are paged at 100; neither
combines the files into an analytical time series. Directory registration and
daily-after-07:00 acceptance remain explicit track tasks until witnessed.
