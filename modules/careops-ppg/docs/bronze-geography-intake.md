# Independent geography bronze intakes

These six source CLIs retain the full publisher ZIP and produce source-feature
GeoParquet 1.1.0. All six have native stores, Started admission flows,
verified native delivery and replay, and independent worker schedules.
All six have successful natural timer receipts with HTTP 304. Next-day
operation and directory registration remain open.

| Dataset / literal CLI suffix | Source features | Null geometries | GeoParquet parts |
|---|---:|---:|---:|
| `geography_mmm2023` | 7 | 0 | 4 |
| `geography_dpa_gp` | 1,328 | 0 | 9 |
| `geography_dws_specialist` | 373 | 0 | 7 |
| `geography_asgs_sa2_2021` | 2,473 | 19 | 9 |
| `geography_asgs_sa4_2021` | 108 | 19 | 5 |
| `geography_lga_2025` | 567 | 19 | 7 |

Each dataset has a separate literal contract in `config/bronze`, CLI entry point,
originals, immutable batches, HTTP/discovery receipts, exclusive acquisition lock
and source state. The matching `bronze_<dataset_id>_intake` flow name is reserved;
source CLI completion does not mean that a native flow exists.

## Qualified isolated runtime

Use Python 3.15.1 and the optional hash-locked geography requirements in a new
repo-local environment. Do not install over a live environment or redirect
another worker. The retained qualification environment is
`.local/bronze-geography-qualification-20261107/venv`; its actual runtime is
Python 3.15.1, PyArrow 26.0.1, PyProj 3.8.0, PyShp 3.1.6, Shapely 2.2.0 and
Polars 2.0.0. The original `.venv` was left unchanged.

```sh
uv venv --python 3.15.1 .local/bronze-geography-qualification-20261107/venv
uv pip install --python .local/bronze-geography-qualification-20261107/venv/bin/python --require-hashes --only-binary :all: -r requirements-bronze-geography.lock
.local/bronze-geography-qualification-20261107/venv/bin/python --version
```

Run the environment-creation command only when that path is new. Keep the
virtual-environment executable path intact; resolving its symlink to the base
Python executable bypasses the environment's installed packages.

## Acquisition and repeat intake

Each of the following commands is independent, using its own source URL and root:

```sh
.local/bronze-geography-qualification-20261107/venv/bin/python scripts/ppg_bronze_geography_mmm2023.py --output .local/bronze-geography-data-20261107/geography_mmm2023
.local/bronze-geography-qualification-20261107/venv/bin/python scripts/ppg_bronze_geography_dpa_gp.py --output .local/bronze-geography-data-20261107/geography_dpa_gp
.local/bronze-geography-qualification-20261107/venv/bin/python scripts/ppg_bronze_geography_dws_specialist.py --output .local/bronze-geography-data-20261107/geography_dws_specialist
.local/bronze-geography-qualification-20261107/venv/bin/python scripts/ppg_bronze_geography_asgs_sa2_2021.py --output .local/bronze-geography-data-20261107/geography_asgs_sa2_2021
.local/bronze-geography-qualification-20261107/venv/bin/python scripts/ppg_bronze_geography_asgs_sa4_2021.py --output .local/bronze-geography-data-20261107/geography_asgs_sa4_2021
.local/bronze-geography-qualification-20261107/venv/bin/python scripts/ppg_bronze_geography_lga_2025.py --output .local/bronze-geography-data-20261107/geography_lga_2025
```

`--capture <existing-zip>` prepares a retained original offline; it does not
create an HTTP acquisition checkpoint. Online intake verifies the source's exact
response, length, hash and original, and uses retained ETag/Last-Modified values
for conditional rechecks. All six actual online rechecks returned 304 and reused
the unchanged batches after complete artifact/schema/content accounting.

CKAN metadata is retained and must still identify the selected archive, licence
and exact reviewed descriptor. DWS labels its ZIP download `SHP`; that publisher
label is preserved. A missing/replaced resource or changed terms holds intake.
The selected vintage is explicit. A new annual geography or classification
edition requires a separately reviewed contract, not automatic substitution.

## Fidelity and recovery

Every fixed-width DBF field remains an exact string, including padding, leading
zeros and numeric lexemes. Full DBF record bytes, deletion flag, source record
index and raw SHP record bytes are also retained. Counts and SHX offsets must
align; deleted records and non-spatial/null features are preserved.

Source CRS WKT and its losslessly parsed PROJJSON are recorded. GeoParquet WKB
uses original x,y ordering, as required by the specification. The converter
compares every coordinate in every ring before and after WKB conversion, retaining
ring winding and start points. It does not repair, simplify, reproject or close
unclosed rings. Ambiguous hole grouping, unknown schemas and Z/M dimensions hold
with the original retained. No CCW orientation is asserted. Geometry types are
left unspecified in the file metadata; supported source shapes are Polygon and
null. Multipart polygons use standard MultiPolygon WKB.

Publisher feature codes identify the five keyed products. DWS source SA3 codes
repeat: all 373 features are retained using complete source attributes plus raw
geometry content identity. No SA3 deduplication or row-number key is applied.

Batch identity binds the complete source SHA and contract SHA. Changed bodies or
contracts create a new immutable batch; previous completed local revisions stay.
Failed refreshes retain their pending state and cannot advance the previous
successful source checkpoint. Replay rechecks originals and every artifact,
metadata, row count, identity and full content hash. A damaged completed artifact
holds rather than silently rebuilding it. Only the current invocation's exact
lock token is cleaned up on normal exit/SIGTERM; other locks remain held.

All ZIP/nested members are checksum-inventoried. Original archives retain every
SHP/DBF/SHX/PRJ/CPG/index/XML sidecar without extraction or external links. MMM's
outer and nested ZIPs both remain. Geography outputs are on internal storage
because the existing external data volume lacked room; no existing data was moved.

Seven focused checks qualify source fidelity, changed revision/history, duplicate
and Z/M holds, lock/failure/conditional recovery, licence/resource drift, ambiguous
rings and repeated DWS SA3 handling. PyArrow full-frame readback and independent
Polars metadata/binary readback passed for all 41 real output parts.

Licences remain CC BY 2.5 Australia for MMM/DPA/DWS and ABS CC BY 4.0 with its
stated exceptions for the three ABS products. Project code is Apache-2.0; source
datasets are not relicensed. No facility eligibility, crosswalk, HHS join, area
calculation, summary, forecast or notification is introduced.

Format basis: [GeoParquet 1.1.0 specification](https://github.com/opengeospatial/geoparquet/blob/v1.1.0/format-specs/geoparquet.md),
[PyShp](https://github.com/GeospatialPython/pyshp),
[PyProj CRS](https://pyproj4.github.io/pyproj/stable/api/crs/crs.html),
[PyArrow Parquet](https://arrow.apache.org/docs/python/parquet.html).

## Prepared native delivery route

Each dataset has its own literal `_provision.mjs`, `_flow.py` and `_worker.mjs`
entry points under `scripts/ppg_bronze_<dataset_id>`. The provisioner reserves a
dedicated batch-control List and document library with versioning. Geography is
a static archive source; a batch-control List does not purport to mirror an API
observation table. The full source features remain in the GeoParquet outputs.

The six private bindings under `.local/bronze-geography-native-20261107/<dataset_id>`
reference the existing qualified workload's source configuration. No tokens,
caches or identities are copied. They pin separate source roots, contract file
hashes, twelve distinct store titles, complete seed revisions and journals.
Provisioned bindings retain native object IDs and exact flow pins. The twelve-title preflight applies to the initial unallocated set. The literal provisioners check each exact title before creation
and hold on unowned matches. Inspect current owned bindings before continuing.

Provision one dataset at a time. A typical invocation for MMM is:

```sh
node scripts/ppg_bronze_geography_mmm2023_provision.mjs .local/bronze-geography-native-20261107/geography_mmm2023/binding.json
node scripts/ppg_bronze_geography_mmm2023_worker.mjs --binding .local/bronze-geography-native-20261107/geography_mmm2023/binding.json --stage-originals
```

The worker verifies the actual isolated Python runtime and full local batches,
then stages byte-verified `.zip.source` originals and actual source HTTP proofs.
Each control pins source URL, contract SHA, layer, CRS SHA and GeoParquet version.
The flow generator creates a **Stopped** hourly serial SharePoint metadata
admission with human failure alerts Off. Generate it only with actual owned batch
List/library IDs and the existing qualified SharePoint connection reference.
Read back the definition, source guards, indirect effects and connection pins
before authorised activation. Save both definition and connection-reference
hashes in the dataset binding; the worker's flow preflight checks both.

Delivery runs after admission, through that dataset's worker with `--binding`.
`--verify-all` reads every completed original, HTTP proof, Parquet/context part
and immutable manifest; missing completed files hold rather than recreate.
`--acquire` performs that product's daily-after-07:00 Brisbane source check;
`--acquire-now` is an explicit immediate check. A separately qualified 300-second
job is still required per dataset; natural daily operation is not yet witnessed.

Creates are preceded by native reads and sent once. An uncertain upload can be
reconciled on the next invocation using stable file ID/ETag and exact bytes.
Complete control state advances only after all originals, artifacts, HTTP proof
and native manifest match, using a guarded ETag update. Lists expose separate
complete-capture and all-intake-state views. Previous source revisions remain;
an unknown local contract holds for explicit qualification rather than being
silently skipped. Throttling and worker/source locks stay independent per product.

Eight focused Python checks and four Node checks pass for this increment,
including uncertain upload recovery with zero repeated creates and unstable
ETag holds. Full real local manifests passed the new worker-facing read-only CLI
verification. Native completion and timer status are recorded per dataset in the track ledger.
