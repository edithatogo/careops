# IHACPA published price-weight bronze intake

The selected publication is the complete National Efficient Price Determination
2026–27 price-weight workbook. Nine tables have literal dataset contracts and
entry points, separate originals/batches and independent acquisition state.
There is no parent importer or shared mutable watermark.

| Dataset suffix | Source worksheet | Published rows |
| --- | --- | --- |
| admitted_acute | Admitted Acute | 808 |
| admitted_subacute | Admitted Subacute | 89 |
| admitted_mental_health | Admitted Mental Health | 43 |
| community_mental_health | Community Mental Health | 46 |
| non_admitted | Non-Admitted | 154 |
| emergency_aecc | Emergency - AECC | 177 |
| emergency_udg | Emergency - UDG | 17 |
| hospital_acquired_complications | Hospital Acquired Complications | 17 |
| avoidable_hospital_readmissions | Avoidable Hospital Readmissions | 12 |

Each dataset ID is `ihacpa_nwau_weights_<suffix>`. From the bronze worktree root:

```sh
.venv/bin/python scripts/ppg_bronze_ihacpa_nwau_weights_emergency_udg.py --output /absolute/private/emergency_udg
```

Use the corresponding literal entry point and a distinct private output root for
each child. The repo-local interpreter is Python 3.15.1. Add `--capture` with an
absolute retained-original path for offline recovery; it does not advance online
source state. Ordinary online intake retains HTTP metadata, uses the source ETag
or Last-Modified and verifies the full retained original before conditional reuse.

## Source preservation

Each immutable batch retains `records.parquet`, `context.parquet`,
`workbook-context.json`, `pending-list.json` and `manifest.json`. The entire
unchanged workbook is retained under `originals/<sha>/<publisher_filename>`.
Context contains all 14,122 explicit cells across the nine worksheets; package
XML, styles, merged headers, shared strings, row attributes, formula/cache XML
and member checksums remain available. Binary members remain in the original.
No formulas, macros or external links are executed.

Source columns have explicit names ending in `Text`; these preserve raw source
lexemes rather than floating-point conversions. A numeric classification cell
can contain an Excel decimal lexeme; this is not silently rounded into a claimed
classification key. Footnote markers, spaces, empty strings, missing cells, `Nil`
and `N/A` remain distinct in `SourceRecordJson` and source context. Raw number
formats and rich-text runs remain available there and in the workbook. The source
note referring to 2025–26 within the 2026–27 workbook is retained verbatim.

Keys use dataset, complete source checksum, worksheet and canonical field-payload
fingerprint with duplicate occurrence. Row coordinates are provenance, not a
persistent business identity. Schema/header/footer changes hold the new capture
while retaining its original and previous good batches. All required outputs
are compared against the full source on cached replay, not only file existence.

Each child has a reserved dedicated List for every source row and column, plus
its original/Parquet stores and literal flow name. Local payload preparation
does not establish native delivery or recurring operation. Those remain pending.
The pinned annual publication supports revision checks; later annual editions/
classification changes require explicit source-contract qualification.

IHACPA source content retains the publication's CC BY 4.0 terms, attribution and
third-party exclusions, separately from Apache-2.0 code. These are published
price weights/adjustments, without funding/FTE calculations, clinical joins,
reclassification or analytical output.


## Separate native route

Each literal dataset now has `_provision.mjs`, `_flow.py` and `_worker.mjs`
entry points. They use only the existing qualified workload and standard
SharePoint connection. The worker's private binding pins exact contract,
row/control/library IDs and paths, flow definition/connections and external
data root. No parent importer or shared scheduled job is created.

```sh
node scripts/ppg_bronze_ihacpa_nwau_weights_emergency_udg_provision.mjs /absolute/private/binding.json
node scripts/ppg_bronze_ihacpa_nwau_weights_emergency_udg_worker.mjs --binding /absolute/private/binding.json --stage-originals
.venv/bin/python scripts/ppg_bronze_ihacpa_nwau_weights_emergency_udg_flow.py --binding /absolute/private/flow-binding.json --output /absolute/private/stopped-flow.json
node scripts/ppg_bronze_ihacpa_nwau_weights_emergency_udg_worker.mjs --binding /absolute/private/binding.json --acquire
node scripts/ppg_bronze_ihacpa_nwau_weights_emergency_udg_worker.mjs --binding /absolute/private/binding.json --acquire-now --verify-all
```

Provisioning requires exact-title absence/ownership readback, source-contract
pins and notification-effects checks. A saved stopped definition is separately
read back and inspected before authorized standard-only activation. The serial
hourly cloud queue admits only the exact source metadata/control preimage. The
CLI then verifies the whole original, every artifact and every full List row
before an ETag-protected Complete checkpoint. A dedicated 300-second owner-local
job is planned per child; source checks run after 07:00 Brisbane. Awake/login
and mounted-volume requirements remain explicit. Native delivery and actual
scheduled-run acceptance are still pending.

List source columns retain readable text. Empty/space-only display columns are
represented as null because SharePoint collapses those values; the mandatory
full `SourceRecordJson` preserves exact blank, explicit-empty, missing, raw type,
lexeme and formula-cache distinctions. Parquet retains both exact text and this
payload. No blank is converted to zero or suppression marker. `Notes` is local
and importer replay preserves it and the native row identity.

The provisional default row view is labelled `Raw source rows (includes pending
batches)`. `Current complete batch` becomes the default only after the manifest,
full source count and List reconcile. Control views separately show Complete
captures and all intake states. Completed replay refuses missing files/rows
rather than silently repairing a supposedly completed batch. Native Retry-After
is retained; uncertain writes require actual readback before another send.

The first native preflight is currently held by an abandoned SDK coordination
lock. Its user-authorized release is pending; no IHACPA native objects, flows or
jobs have been created. This is a local coordination hold, not a tenant denial.
The SDK helper's normal termination cleanup now releases only its own PID/token
lock; it does not remove another owner's lock or touch Microsoft cache locks.
