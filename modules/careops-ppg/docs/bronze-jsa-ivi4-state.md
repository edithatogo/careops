# JSA IVI4 state/territory bronze intake

`jsa_ivi_anzsco4_state` retains the complete published IVI workbook separately
from every other IVI/JSA product. The September 2026 workbook contains 3,231
published rows across 247 months: 798,057 source month observations and 12,127
context cells. Publisher totals (`0`) and placeholders (`.`), titles, states,
missing cells, numeric text, formula text/cache and notes are preserved. Formulae
are never executed. No seasonal adjustment, imputation, HHS join or summary is
computed. Revision-scoped content keys retain identical duplicate occurrences;
row order does not establish identity across releases.

The dedicated `Bronze JSA IVI4 State Files` library holds the original workbook,
`records.parquet`, `context.parquet`, `workbook-context.json` and immutable complete
manifest. `Bronze JSA IVI4 State Batches` is its control List. This static product
has no additional observation List; full source-row List mirrors remain required
for the separately commissioned API products.

Originals use `original-<sha256>.xlsx.source` in SharePoint. A native `.xlsx`
upload changed Office package metadata during property promotion; its checksum
guard stopped delivery. The opaque suffix subsequently passed exact original-byte
readback. The publisher filename is retained in the manifest. Download the opaque
file and restore that filename to open the unchanged workbook. The rejected Office
copy remains as failure history and is not referenced by a completed manifest.
Do not disable library parsers or change site settings to work around this.

The separate standard SharePoint flow `bronze_jsa_ivi_anzsco4_state_intake` checks
its own indexed Acquired queue every five minutes, serially. It validates source
URL/file scope and native file ID/path/size/ETag, then admits using a fresh guarded
control preimage and ETag. This replaced a new-item trigger whose exact native
history returned a connector exception and admitted nothing. No duplicate control
row or weakened capture guard was used. Full source checksum/schema and every
Parquet artifact remain the CLI worker's responsibility before Complete.

```sh
node scripts/ppg_bronze_jsa_ivi4_worker.mjs --binding .local/bronze-jsa-ivi4-state-20261107/binding.json
node scripts/ppg_bronze_jsa_ivi4_worker.mjs --binding .local/bronze-jsa-ivi4-state-20261107/binding.json --verify-current
```

Use only when the existing worker is terminal and its own lock is absent. The
separate LaunchAgent `au.gov.health.ppg.bronze.jsa-ivi4-state` polls every 300
seconds and checks for a source release/revision daily after 07:00 Brisbane.
`--acquire-now` commissions an intentional source check; it does not bypass the
unique source checksum or native guards. Unknown release/schema, checksum drift
and native throttling hold completion. Preserve the original, journal and owner
lock; resume through the same worker after the cause is resolved.

Mac awake/login, the existing qualified workload and Python 3.15.1 are required.
Private bindings, credentials, source bytes and receipts stay outside Git. Human
failure alerts are Off. Next daily acquisition, directory registration and the
other JSA products remain separate acceptance work. General JSA CC BY 4.0 terms,
exclusions, source attribution and the publisher's copyright reference are retained
in each manifest; this does not grant rights over excluded third-party material.


Native delivery completed for all 798,057 observations. Full original/artifact
readback replay created zero files and preserved control Complete. A subsequent
automatic worker invocation passed the exact native flow guards and exited zero.
The flow's actual serial queue admission run also Succeeded. These receipts qualify
this product's ongoing runtime; they do not close the next daily acquisition or
the wider track. Private operational evidence remains under the owned binding root.
