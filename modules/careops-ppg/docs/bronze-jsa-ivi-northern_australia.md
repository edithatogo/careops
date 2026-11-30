# JSA IVI — JSA Northern Australia

`jsa_ivi_anzsco4_remoteness_northern_australia` is an independent child of the remoteness/Northern Australia
publication bundle. It preserves every published row of `JSA Northern Australia`: 37,944 source
records in September 2026. The two time series retain 93 monthly source columns;
the concordance retains its four published classification columns without an
inferred effective month. Totals and all occupation levels remain included.
No index, average or classification is computed, and no concordance is applied.

The complete Notes/JSA Remoteness/JSA Northern Australia/Concordance original is
retained in this child's own library. Its records Parquet is separate from sibling
grains; 83,798 context cells preserve every other worksheet, headers, notes,
original numeric lexemes and formula/cache distinctions. Formulae never execute.
Keys are publication-revision content fingerprints plus identical duplicate
occurrence; row order does not establish persistent identity across releases.

Native scope is `Bronze JSA IVI Northern Australia Batches` (control List), `Bronze JSA IVI Northern Australia Files` (library),
`bronze_jsa_ivi_anzsco4_remoteness_northern_australia_intake` (serial standard SharePoint admission flow) and
`au.gov.health.ppg.bronze.jsa-ivi-northern_australia` (LaunchAgent). Every child has separate
bindings, locks, history, checkpoints and daily acquisition state. The publication
parent dispatches no importer. These static source tables have no observation
List requirement; the independently deployed API datasets retain their full List
mirrors.

```sh
node scripts/ppg_bronze_jsa_ivi_northern_australia_worker.mjs --binding .local/bronze-jsa-ivi-northern_australia-20261107/binding.json
node scripts/ppg_bronze_jsa_ivi_northern_australia_worker.mjs --binding .local/bronze-jsa-ivi-northern_australia-20261107/binding.json --verify-current
```

Run only after the existing worker is terminal and its lock is absent. Preserve
private journals and unexpected/stale locks; retain native throttle holds.
Each original is byte-exact under `.xlsx.source`, avoiding SharePoint Office
property promotion. The publisher filename remains in the manifest; restore it
after download to open the unchanged file. Source/metadata/checksum drift holds
Complete; artifacts and checkpoint advance only after full native readback.
`--acquire-now` commissions an intentional source check without bypassing guards.

Independent admission and worker queues run every 300 seconds. Source release/
revision checks occur daily after 07:00 Brisbane. Mac awake/login, Python 3.15.1
and the existing qualified workload are required. Human failure alerts are Off.
JSA's general CC BY 4.0 terms, exclusions and attribution remain in each manifest;
third-party material is not relabelled. Source data, IDs, credentials and receipts
stay outside Git. Next daily acquisition, directory registration and other source
families remain open work.


The actual automatic worker completed full native original/records/context delivery
and checkpoint readback, then exited zero. A fresh publisher download reused the
original/control; full native replay created zero artifacts and preserved Complete.
Two native cloud queue runs Succeeded, including admission. These observations
qualify this child's ongoing runtime; no sibling or parent checkpoint was reused.
Seventeen focused source/flow/status checks passed. Daily acquisition and the
wider track remain incomplete.
