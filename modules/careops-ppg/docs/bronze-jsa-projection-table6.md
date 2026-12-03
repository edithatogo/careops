# Published employment projections — Table 6

`jsa_employment_projections_table_6_occupation_unit_group` retains every published row in `Table_6 Occupation Unit Group`:
667 rows in the May 2025–May 2035 workbook. Totals, hierarchical/NFD
records, source codes and null distinctions remain intact. Baselines, projected
levels, changes and shares are copied as exact original numeric text, including
scientific notation. No forecast, change, share, index or HHS application is
recomputed. No table is unioned with another grain.

The exact eight-sheet original and 18,776 context cells are retained
in this child's own library. Two-row and merged headers, units, dictionary,
footnotes, styles (including bold skill-level meaning), raw values/types and
formula/cache metadata remain available. Formulae never execute. Records use
`ColumnNText` fields in source column order plus complete cell payloads and source
row metadata; the preserved headers define their meaning. Source totals retain
missing codes rather than receiving invented identifiers.

The source window is verified from the filename and actual header cells. It is
reference/projection metadata, not an asserted publication month. The manifest
records the window and null release month. Cached window relabelling is refused.
Recognized source footnotes remain context, not observation records; missing data
labels or changed titles/headers hold completion. Compatible later ten-year
windows follow the same separate intake after exact source checks.

Native scope: `Bronze JSA Projections Table6 Batches` (control), `... Files`
(original/records/context/manifest library), flow `bronze_jsa_employment_projections_table_6_occupation_unit_group_intake` and
LaunchAgent `au.gov.health.ppg.bronze.jsa-projection-table6`. Each child owns its
own trigger, queue, lock, journal, history and daily state. Parent publication
has no importer. These static source tables require no observation List.

```sh
node scripts/ppg_bronze_jsa_projection_table6_worker.mjs --binding .local/bronze-jsa-projection-table6-20261107/binding.json
node scripts/ppg_bronze_jsa_projection_table6_worker.mjs --binding .local/bronze-jsa-projection-table6-20261107/binding.json --verify-current
```

Run only after the existing worker is terminal and its lock is absent. Preserve
private journals/unexpected locks and native throttle holds. Original/artifact
checksum or schema drift holds Complete. Immutable `.xlsx.source` originals avoid
SharePoint Office property promotion; restore the manifest's publisher filename
after download to open unchanged bytes. `--acquire-now` commissions a source check
without bypassing uniqueness or native preimage guards.

Source checks run daily after 07:00 Brisbane; independent admission/worker queues
check every five minutes. Mac awake/login, Python 3.15.1 and the existing qualified
workload are required. Human failure alerts are Off. Victoria University for Jobs
and Skills Australia attribution, general JSA CC BY 4.0 terms and exclusions remain
in each manifest and full original. Credentials, IDs, source bytes and receipts
stay outside Git. Next daily acquisition, directory, other datasets and integration
remain open.


Actual automatic delivery completed original/records/context/manifest and checkpoint
readback with exit zero. Fresh publisher acquisition and full native replay reused
the original/control, created zero artifacts and preserved Complete. Each source
admission Succeeded. Thirty parser checks passed, including source-window integrity,
footer holds and exact numeric retention; existing TNV/OSL artifact bytes remained
identical. These proofs qualify this table's runtime, not the wider track.
