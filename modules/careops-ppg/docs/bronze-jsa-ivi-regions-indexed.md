# JSA IVI regions — indexed

`jsa_ivi_anzsco2_regions_indexed` preserves the publisher's Indexed series independently. September
2026 has 2,109 published rows across 197 months: 415,473 source observations.
Publisher Level, State, IVI region and occupation code/title remain unchanged,
including totals and one-digit occupation groups. This series is never unioned
with, or calculated from, the other regional series.

Each batch retains the complete Notes/Averaged/Indexed workbook and 439,431 context
cells. The selected sheet has its own records Parquet; every other sheet's cells,
notes, header/row attributes and workbook metadata remain in context artifacts.
Original numeric lexemes, missing cells and formula text/cache are preserved;
formulae never execute. The publisher's caveat that regional totals cannot be
summed to the broader occupation series is retained. No regional sum, moving
average, index or HHS join is computed.

The dedicated stores are `Bronze JSA IVI2 Regions Indexed Batches` (control List)
and `Bronze JSA IVI2 Regions Indexed Files` (library). Flow
`bronze_jsa_ivi_anzsco2_regions_indexed_intake` serially checks only its Acquired queue every five
minutes. It retains URL/file/metadata and ETag admission guards. LaunchAgent
`au.gov.health.ppg.bronze.jsa-ivi2-regions-indexed` has its own binding, lock, receipt history and acquisition state.
Daily source checks begin after 07:00 Brisbane; admitted work is polled every
300 seconds. It does not dispatch the other regional series.

```sh
node scripts/ppg_bronze_jsa_ivi_regions_indexed_worker.mjs --binding .local/bronze-jsa-ivi2-regions-indexed-20261107/binding.json
node scripts/ppg_bronze_jsa_ivi_regions_indexed_worker.mjs --binding .local/bronze-jsa-ivi2-regions-indexed-20261107/binding.json --verify-current
```

Run only when the existing worker is terminal and its lock is absent. Preserve
private journals and unexpected locks; retain native throttling holds. The static
product has no observation List requirement. Each original is byte-exact under an
opaque `.xlsx.source` suffix, avoiding SharePoint Office property promotion.
The publisher filename is in the manifest; restore it after download to open the
unchanged workbook. Original/artifact checksum or schema failure holds Complete.
`--acquire-now` commissions a source check while retaining every native guard.

Mac awake/login, Python 3.15.1 and the existing qualified workload are required.
General JSA CC BY 4.0 terms, exclusions and attribution remain in each manifest;
third-party exclusions are not relabelled. Human failure alerts are Off. Credentials,
source data, IDs and receipts stay outside Git. Next daily acquisition, directory
registration, other JSA datasets and wider track closeout remain separate work.


The actual automatic worker delivered all 415,473 observations and 439,431 context
cells, byte-verified original/artifacts and read back control Complete. Its job
exited zero. A fresh publisher download reused the existing original and control;
full native replay created zero artifacts and preserved the completed batch. Two
actual cloud queue runs Succeeded, including admission. Eleven focused checks
passed. These receipts qualify this series' ongoing intake; the wider track and
next daily acquisition remain incomplete.
