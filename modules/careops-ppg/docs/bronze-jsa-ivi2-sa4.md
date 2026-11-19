# JSA IVI2 SA4/GCCSA bronze intake

`jsa_ivi_anzsco2_sa4` preserves the complete published regional workbook as an
independent product. September 2026 has 2,850 publisher rows across 93 months,
producing 265,050 source observations and 22,514 context cells. All seven source
dimensions remain: publisher Level, State, region name/code/level and occupation
code/title. Region totals and one-digit occupation groups are included. GCCSA and
SA4 values remain publisher classifications; no geographic conversion is applied.

The Notes and Averaged sheets, row/cell attributes, missing cells, original numeric
lexemes and formula text/cache survive mechanical Parquet conversion. Formulae
never execute. No regional sum, moving average or index is recomputed. The source
warns regional totals do not sum to the broader IVI series; retain that caveat.
Source keys are revision-scoped content fingerprints plus identical duplicate
occurrence. No persistent cross-release row identity is inferred.

Native scope is `Bronze JSA IVI2 SA4 Batches` (control List), `Bronze JSA IVI2 SA4
Files` (original/Parquet/context/manifest library), flow
`bronze_jsa_ivi_anzsco2_sa4_intake` and LaunchAgent
`au.gov.health.ppg.bronze.jsa-ivi2-sa4`. No observation List is required for this
static product. The API products retain their full source-grain List requirement.

Originals use `original-<sha256>.xlsx.source` to preserve exact workbook bytes under
SharePoint Office property promotion; publisher filename remains in the manifest.
Download and restore that filename to open the unchanged original. Each artifact
is immutable and byte-verified natively before Complete. An Acquired control row
is admitted by the product's own serial five-minute standard SharePoint queue
flow using source/file guards and an ETag-protected control transition.

```sh
node scripts/ppg_bronze_jsa_ivi2_sa4_worker.mjs --binding .local/bronze-jsa-ivi2-sa4-20261107/binding.json
node scripts/ppg_bronze_jsa_ivi2_sa4_worker.mjs --binding .local/bronze-jsa-ivi2-sa4-20261107/binding.json --verify-current
```

Use only after the existing worker is terminal and its lock is absent. Preserve
private journals, original bytes and unknown/stale locks for owner reconciliation.
The independent worker checks for source revisions daily after 07:00 Brisbane
and polls its admitted queue every 300 seconds. `--acquire-now` commissions an
intentional source check without bypassing uniqueness or file guards. Missing or
ambiguous releases, unexpected schema and checksum drift hold completion.

Mac awake/login, the existing qualified workload and Python 3.15.1 are required.
Human alerts remain Off. General JSA CC BY 4.0 terms, exclusions and attribution
are retained in each manifest; excluded third-party content is not relabelled.
Credentials, native IDs, source data and receipts stay outside Git. Next daily
acquisition, directory registration, other IVI/JSA products and track closeout
remain separate acceptance work.


The actual automatic worker delivered all 265,050 source observations and context,
byte-verified all artifacts and original, and read back control Complete. A fresh
publisher download reused that original/control; full native replay created zero
artifacts and preserved the checkpoint. The actual cloud queue admission Succeeded,
and the worker's native definition/notification guards passed. These receipts
qualify this product's ongoing runtime; the wider track remains incomplete.
