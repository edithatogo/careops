# JSA TNV — Data 2

`jsa_tnv_data_2` preserves all 2,184 published long-format records from
`Data_2` in the May 2026 reference workbook. The regional and occupation tables
have independent records, originals, flow, timer and state. Source totals and all
geographic/occupation levels remain included; there is no QLD-only filtering.
No pivoted-table union, concordance join or vacancy recomputation is performed.

The source header is row 7. Earlier publication/navigation text and every other
worksheet remain in 26,474 context cells and the exact six-sheet workbook.
Source codes, numeric lexemes, zero/null distinctions, cell types/formula caches,
headers and notes are retained. `DateSerialText` is the original Excel serial,
with workbook date-system/style metadata in context; no calendar date is inferred
from the filename. The filename's month identifies the publisher's reference
workbook, not an asserted publication day. Formulae never execute.

`Bronze JSA TNV Data2 Batches` is the dedicated control List; `Bronze JSA TNV
Data2 Files` holds exact originals, records/context Parquet and complete manifests.
Flow `bronze_jsa_tnv_data_2_intake` serially polls only this child's Acquired
queue every five minutes with source/file and ETag guards. Independent LaunchAgent
`au.gov.health.ppg.bronze.jsa-tnv-data2` polls its admitted work every 300 seconds
and checks publisher releases daily after 07:00 Brisbane. Parent `jsa_tnv` deploys
no importer. These static tables have no observation List requirement.

```sh
node scripts/ppg_bronze_jsa_tnv_data2_worker.mjs --binding .local/bronze-jsa-tnv-data2-20261107/binding.json
node scripts/ppg_bronze_jsa_tnv_data2_worker.mjs --binding .local/bronze-jsa-tnv-data2-20261107/binding.json --verify-current
```

Run only after the existing worker is terminal and its lock is absent. Preserve
private journals/unexpected locks and native throttle holds. Originals use opaque
`.xlsx.source` names to prevent SharePoint Office property promotion; restore the
manifest's publisher filename after download to open unchanged bytes. Unknown
schema, shifted headers and checksum drift hold completion. `--acquire-now`
commissions a source check while retaining uniqueness and every native guard.

Mac awake/login, Python 3.15.1 and the existing qualified workload are required.
General JSA CC BY 4.0 terms, exclusions and attribution remain in manifests;
third-party material is not relabelled. Human failure alerts are Off. Private
source data, bindings and receipts stay outside Git. Next daily acquisition,
directory registration and remaining source families remain open work.


Actual automatic delivery and native checkpoint readback passed with exit zero.
A fresh publisher download reused the existing original/control; full native
replay created zero artifacts and preserved Complete. Both cloud queue runs
Succeeded, including admission. Three focused TNV and fifteen retained IVI checks
passed; a full 415,473-row regional IVI regeneration retained identical batch and
artifact bytes after the shared header-handling change. The wider track remains
open.
