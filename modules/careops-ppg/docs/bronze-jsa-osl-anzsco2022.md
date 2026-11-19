# JSA OSL — ANZSCO 2022

`jsa_osl_6digit_anzsco2022` preserves all 915 published occupation rows and
six source columns from the 2026 ANZSCO 2022 worksheet. Occupation code/title,
national rating, confidence label, skill level and major occupation group remain
in both Parquet and its dedicated typed SharePoint List. There is no 800-row cap,
classification union, derived rating or crosswalk.

The complete three-sheet original and 11,987 context cells are retained in this
child's own storage. Numeric lexemes, leading zeros, nulls, cell types/formula
caches, headers and publisher terms survive mechanical parsing; formulae never
execute. Filename year, worksheet/title and classification must agree. Compatible
future years follow the same flow; changed editions or ambiguous revisions hold
completion. Rating year is explicit and release month remains null.

This workbook publishes national ratings only. It cannot establish Queensland or
other state ratings. That source requirement remains recorded as unqualified;
no state value is inferred and no older year substitutes for the current source.
The other classification's rows are retained as context, not merged observations.

Native scope: `Bronze JSA OSL ANZSCO2022` (observation List), its Batches and
Files resources, flow `bronze_jsa_osl_6digit_anzsco2022_intake`, and LaunchAgent
`au.gov.health.ppg.bronze.jsa-osl-anzsco2022`. Each child has separate bindings,
original history, control queue, lock, receipts and daily state. Parent publication
has no mixed-grain importer or observation List.

```sh
node scripts/ppg_bronze_jsa_osl_anzsco2022_worker.mjs --binding .local/bronze-jsa-osl-anzsco2022-20261107/binding.json
node scripts/ppg_bronze_jsa_osl_anzsco2022_worker.mjs --binding .local/bronze-jsa-osl-anzsco2022-20261107/binding.json --verify-current
```

Run only when the existing worker is terminal and its lock is absent. List writes
use one 100-row batch and 15-second pauses. Unknown/partial outcomes retain the
control state; resumed delivery reads actual rows and creates only missing keys.
Source-field drift/duplicates hold completion; existing IDs and operator Notes
must survive full readback. Complete replay refuses missing rows without writes.
The default paged view advances only to an already reconciled Complete manifest.

Opaque `.xlsx.source` originals avoid Office property promotion; restore the
manifest's publisher filename after download to open unchanged bytes. Independent
admission/worker queues check every five minutes; publisher checks run daily after
07:00 Brisbane. Mac awake/login, Python 3.15.1 and the existing qualified workload
are required. Human failure alerts are Off. JSA attribution, general CC BY 4.0
terms and exclusions remain in manifests; source data, credentials and operational
receipts stay outside Git. Next daily acquisition, directory, state-rating coverage
and wider track closeout remain open.


Actual automatic full List/Parquet/original/context delivery and checkpoint
readback passed with exit zero. The native completed-batch view returned 100
matching rows and a next-page link. Fresh publisher acquisition and full native
replay created zero controls, observations or files, preserved Complete and made
zero view writes. Seven OSL parser and four source-List checks passed, alongside
two catalogue status checks. The existing unit-group intake also passed native
zero-create regression. These proofs qualify this national table, not state
coverage or the entire OSL family.
