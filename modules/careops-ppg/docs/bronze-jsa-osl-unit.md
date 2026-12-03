# JSA OSL unit-group bronze intake

`jsa_osl_unit_group` retains all 311 published rows in the 2026 national unit-group
workbook. It mirrors every source column in Parquet and `Bronze JSA OSL Unit Group`:
unit-group code/title, national rating, shortage driver, skill level and major
occupation group. This source does not publish state ratings; none are inferred.
There is no row cap, QLD-only summary, classification crosswalk or derived score.

The entire Contents/data workbook and 2,079 context cells remain retained. Numeric
lexemes, leading zeros, null driver values, raw cell types/formula caches, headers
and notes survive mechanical conversion; formulae never execute. The annual file
year must match its worksheet and title cells, with ANZSCO 2022 explicitly verified.
Later years use the same dataset/flow when schema/edition remains compatible.
Changed editions or ambiguous same-year files hold completion. No January or other
release month is invented: the manifest records a year and a null release month.

`Bronze JSA OSL Unit Group Batches` controls acquisition/admission; `... Files`
holds byte-exact originals, records/context Parquet and immutable manifests. The
flow `bronze_jsa_osl_unit_group_intake` admits only this queue, serially, using
source/file metadata and ETag guards. LaunchAgent
`au.gov.health.ppg.bronze.jsa-osl-unit` owns separate binding, lock, journal and daily
state. Source checks run after 07:00 Brisbane; queue checks run every five minutes.
Human failure alerts are Off.

```sh
node scripts/ppg_bronze_jsa_osl_unit_worker.mjs --binding .local/bronze-jsa-osl-unit-20261107/binding.json
node scripts/ppg_bronze_jsa_osl_unit_worker.mjs --binding .local/bronze-jsa-osl-unit-20261107/binding.json --verify-current
```

Run only after the existing worker is terminal and its lock is absent. List writes
use one 100-row batch at a time and 15-second pauses, with no in-call retry. An
uncertain/partial outcome holds the manifest and checkpoint. Resume reads actual
rows, rejects duplicate identities/source-field drift and creates only missing
records. Existing row IDs and operator Notes must survive full readback. Complete
replay refuses missing rows without attempting repairs. Observation keys include
batch and revision-scoped source identity; historical records are not deleted or
silently reassigned across releases.

The default paged view selects only an already reconciled Complete batch. Artifacts
and all List fields/keys/counts must pass native readback before manifest/control
completion. Originals use `.xlsx.source` to avoid Office property promotion;
restore the manifest's publisher filename after download to open unchanged bytes.

Mac awake/login, Python 3.15.1 and the existing qualified workload are required.
General JSA CC BY 4.0 terms, exclusions and attribution remain in manifests.
Credentials, source data, IDs and receipts stay outside Git. Next daily acquisition,
directory registration and the separate six-digit ANZSCO/OSCA products remain open.


The actual automatic worker completed all 311 List rows, original/Parquet/context
artifacts and Complete checkpoint with exit zero. Full native source fields, keys,
count, IDs and Notes passed readback. The default completed-batch view rendered
100 matching rows with a next-page link. Fresh publisher acquisition and full
native replay created zero controls, observations or files, preserved Complete
and performed zero view writes. Five OSL parser/flow, three List recovery and
eighteen retained IVI/TNV checks passed; existing TNV artifact bytes stayed identical.
