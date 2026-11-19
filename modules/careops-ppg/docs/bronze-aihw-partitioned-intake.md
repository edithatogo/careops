# Independent MyHospitals partitioned source intakes

Twenty-three measures have literal source contracts and CLIs using AIHW's published
reported-measure retrieval route. This allows complete source acquisition when
the whole-measure request exceeds the publisher gateway's response time.
MYH0007's whole-measure call returned actual HTTP 504 after about 60 seconds.

The intake reads the entire publisher dataset register, selects every dataset
belonging to its contracted measure, and requests every corresponding reported
measure with no date, geography, reporting-unit, row or observation limits.
Every original register and data-item response is retained unchanged.

## Complete local source checkpoint — 7 November

| Measure | Observations | Reported-measure responses | Publisher dataset IDs |
|---|---:|---:|---:|
| MYH0007 | 222,083 | 164 | 1,601 |
| MYH0009 | 234,560 | 167 | 1,643 |
| MYH0014 | 115,186 | 16 | 222 |
| MYH0015 | 113,863 | 16 | 222 |
| MYH0016 | 113,863 | 16 | 222 |
| MYH0017 | 113,863 | 16 | 222 |
| MYH0021 | 28,195 | 3 | 45 |
| MYH0022 | 27,925 | 3 | 43 |

All 4,220 selected dataset IDs have returned observations. Full cached-source/
Parquet/List payload replay passed for every measure. A fresh online MYH0021
reacquisition also returned the same logical batch. Source version is
2026110201 (API 1.6.4.0, uploaded 2 November); request clocks remain in originals.
These are local source results; all eight native deployments remain pending.

## Source scope and consistency

All selected publisher dataset IDs are accounted for under their reported
measure codes. A code shared across different measures holds rather than
silently filtering another measure's observations. Each response must contain
the expected measure, reported measure, dataset IDs and full data-item schema.
Source keys cover publisher dataset ID, reported measure, reporting unit, group,
proxy and peer identity; row numbers never identify observations.

The API/data version and upload date must agree across discovery and every
data-item response. The complete register is read again after acquisition; its
selected metadata and source version must be unchanged before preparation.
Requested timestamps are retained in original bytes and HTTP provenance but do
not change the logical observation batch. Dataset IDs with no returned items
remain explicitly accounted for; no zero or observation is manufactured.

This is transport partitioning within each existing independent measure. No new
cross-measure dataset, shared flow or watermark is created. The exact reference
scope is the publisher's complete dataset register and its documented
reported-measure data-item route. Whole-measure endpoint parity is not claimed
where that endpoint times out.

## Commands and storage

Use the existing verified repo-local `.venv/bin/python` (Python 3.15.1, Polars
2.0.0). Each literal CLI accepts its own `--output` root. For example:

```sh
.venv/bin/python scripts/ppg_bronze_aihw_myh0007.py --output .local/bronze-aihw-expansion-source-20261107/aihw_myh0007
.venv/bin/python scripts/ppg_bronze_aihw_myh0009.py --output .local/bronze-aihw-expansion-source-20261107/aihw_myh0009
.venv/bin/python scripts/ppg_bronze_aihw_myh0014.py --output .local/bronze-aihw-expansion-source-20261107/aihw_myh0014
.venv/bin/python scripts/ppg_bronze_aihw_myh0015.py --output .local/bronze-aihw-expansion-source-20261107/aihw_myh0015
.venv/bin/python scripts/ppg_bronze_aihw_myh0016.py --output .local/bronze-aihw-expansion-source-20261107/aihw_myh0016
.venv/bin/python scripts/ppg_bronze_aihw_myh0017.py --output .local/bronze-aihw-expansion-source-20261107/aihw_myh0017
.venv/bin/python scripts/ppg_bronze_aihw_myh0021.py --output .local/bronze-aihw-expansion-source-20261107/aihw_myh0021
.venv/bin/python scripts/ppg_bronze_aihw_myh0022.py --output .local/bronze-aihw-expansion-source-20261107/aihw_myh0022
```

Each root contains immutable `originals/<sha>/<request-name>.json`, HTTP receipts,
completed source capture receipts, independent acquisition state/lock and
`batches/<batch_id>`. Each batch includes source-grain `records.parquet`, complete
`sharepoint-rows.jsonl`, `source-context.json` and a local manifest. Full data-set
metadata, per-response URLs/hashes/counts, source periods, suppression and caveats
remain. Original register responses also retain metadata outside the selected
measure, as source context; those records are not unioned into its observations.

Every source observation has a complete canonical `SourceRecordJson`; scalar
values and suppression/caveat payloads also remain in separate JSON columns.
Numeric precision must roundtrip without loss. Original JSON bytes retain exact
lexemes, envelope and request metadata. Local Parquet and List payloads undergo
complete content readback before preparation succeeds.

## Replay and recovery

A completed intake starts a fresh source session on its next invocation and
fetches every partition again. Unchanged observations/metadata reuse the same
immutable logical batch; all newly observed original responses and proofs remain.
An interrupted incomplete session can reuse its verified completed partitions
only under the same source version and selected registry snapshot. Missing or
damaged originals/artifacts hold instead of being silently replaced.

Failed requests retain their failure receipts and pending source state. An
incomplete partition, changed final registry or mixed data version cannot advance
the previous source checkpoint. The exclusive lock is cleaned up only by its
own invocation on normal exit/SIGTERM; a different lock owner is preserved.
No native mutation or mutation retry is performed by these source CLIs.

Four focused checks cover fresh replay/original retention/nulls, incomplete-session
resume, source identity/version/scope failures, final registry drift, immutable
artifact drift and other-owner locks. Real source results are recorded in the
track checkpoint and private source receipts. Native deployment remains open:
each measure still needs all original pages and Parquet in its dedicated library,
full List reconciliation, separate admission flow/worker, recovery and actual
scheduled acceptance. Local preparation does not advance a native checkpoint.

This remains bronze-only. No internal HHS join, harmonisation, inferred missing
values, clinical summary, forecast or notification is produced. The existing
publisher API licence wording and attribution are retained; source data are
not relicensed as project-owned Apache-2.0 code.

Publisher route basis: [AIHW MyHospitals API](https://www.aihw.gov.au/hospitals/other-resources/myhospitals-api),
including its reported-measure and dataset retrieval examples. The standard
[Microsoft connector reference](https://learn.microsoft.com/en-us/connectors/myhospitalsbyaihwip/)
also describes full data-item retrieval for a reported measure; no connector is
installed or commissioned by this source implementation.


## Additional source checkpoint — 7 November

Fifteen further measures now have complete local originals, Parquet, full List
payloads and cached source/payload replay. They account for every selected
publisher dataset ID with no reporting-unit or period limits:

| Measure | Observations | Reported-measure responses | Publisher dataset IDs |
|---|---:|---:|---:|
| MYH0011 | 22,678 | 5 | 70 |
| MYH0012 | 36,289 | 8 | 112 |
| MYH0013 | 13,947 | 3 | 42 |
| MYH0018 | 113,863 | 16 | 222 |
| MYH0019 | 21,713 | 1 | 45 |
| MYH0020 | 21,623 | 1 | 45 |
| MYH0023 | 28,997 | 3 | 45 |
| MYH0024 | 121,553 | 12 | 168 |
| MYH0030 | 388 | 1 | 3 |
| MYH0032 | 403 | 1 | 3 |
| MYH0033 | 388 | 1 | 3 |
| MYH0034 | 388 | 1 | 3 |
| MYH0035 | 22,678 | 5 | 70 |
| MYH0036 | 13,611 | 3 | 42 |
| MYH0039 | 22,440 | 33 | 260 |

The additional total is 440,959 observations in 94 responses covering 1,133
registered dataset IDs. Together with the earlier eight sources, these 23
locally prepared intakes retain 1,410,497 observations. Their native delivery
remains pending; this count does not add qualified native runtimes.

The complete direct MYH0037 and MYH0038 responses each returned an empty array,
agreeing with no datasets for those measures in the full source register at
version 2026110201. Their 184-byte originals and HTTP/version proof remain
private; no populated dataset, fabricated zero-valued observation or Parquet/
List completion is inferred. Future published observations need qualification.

## Explicit local storage locations

The additional 15 source allocations are recorded privately under
`.local/bronze-aihw-remaining-source-20261107/allocations.json`. MYH0018 and
MYH0039 use separate internal source roots there; the other 13 use separate
roots under the new owned PortableSSD `aihw-remaining-source-20261107` namespace.
Existing source/runtime roots are unchanged.

MYH0024 retained all originals externally, but its output was held by the
256 MiB reserve. It resumed into the new dedicated internal
`.local/bronze-aihw-remaining-artifacts-20261107/aihw_myh0024` artifact root. No
originals were moved or removed; both locations are pinned in source state and
completed capture receipts. The source contract and logical batch identity
remain independent of this physical storage choice.

```sh
.venv/bin/python scripts/ppg_bronze_aihw_myh0024.py --output /absolute/retained/source/aihw_myh0024 --artifact-output /absolute/new/artifacts/aihw_myh0024
```

`--artifact-output` selects a new dataset-named location before an initial
preparation completes. Subsequent invocations inherit the recorded artifact
root and refuse changing it once a successful capture or completed artifact
exists. Capacity checks use the actual artifact volume and retain the same
minimum reserve. Full frame/payload/source/identity checks still apply. Six
focused checks pass, including literal CLI scope, split-volume output, original
retention and completed-root immobility. No runtime, old batch, profile or credential is moved.
