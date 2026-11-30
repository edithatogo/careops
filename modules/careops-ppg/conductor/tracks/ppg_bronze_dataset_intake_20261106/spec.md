# Separate open datasets and ongoing bronze intake

## Overview

Feature commissioned on 6 November 2026. Incorporate the user's open health,
population, workforce and spatial datasets as bronze only. Each independently
released dataset has its own identity, storage namespace and ongoing intake flow.
API observations are retained in both Parquet and a dedicated SharePoint List at
the same source grain. This track plans implementation; no flow is deployed or
activated by track creation.

## Dataset and flow boundaries

The [dataset register](datasets.md) covers every supplied family. A family is a
navigation grouping, not a combined dataset or shared scheduled flow. Split
independently released products, incompatible grains and profession-specific
releases into child datasets before implementing them. Each concrete dataset
gets `bronze_<dataset_id>_intake`, its own trigger, watermark, concurrency control,
run history, destination bindings and recovery state. Shared stateless parsing
helpers are allowed; a catch-all scheduled importer is not the target.

Do not union unrelated datasets into a generic observation List. Each API dataset
has a dedicated typed List. Each dataset has separate raw and Parquet paths in
an existing suitable document library; a separate library per dataset is not
required. Register all stores in the existing dataset directory without mixing
observation records into the PPG policy catalogue.

## Bronze storage contract

1. Preserve original response pages/files unchanged, including source metadata,
   query, pagination evidence and publisher release identity. Reject login pages,
   error payloads and incomplete downloads as successful data acquisition.
2. Produce Parquet using mechanical parsing only. Preserve source codes as text,
   leading zeroes, source units, geography/classification vintage, suppression
   markers and distinctions between missing, suppressed and zero. Keep the raw
   capture when a value cannot be represented losslessly in typed columns.
3. API datasets mirror the selected complete source contract at record level in
   their own SharePoint Lists. No substitution of summaries or metadata-only rows.
   Selection must be explicit (product, dimensions, geography, periods), versioned
   and identical in Parquet and the List; do not silently reduce coverage for scale.
4. Static products retain original files plus Parquet (GeoParquet where suitable).
   Source-published OSL ratings, IHACPA price weights and publisher-supplied summary
   tables may also have dedicated Lists. Newly computed HHS/college summaries are
   excluded. PDFs alone are retained as source files; do not invent reliable table
   extraction or call a file catalogue the dataset's Parquet representation.
5. Record dataset ID, batch ID, source record identity, source release/revision,
   retrieval time in UTC, schema version, source URL/query, licence/attribution,
   capture checksum, row counts and destination completion status. Keep operational
   IDs, credentials, detailed receipts and data outside Git.

## Dual-destination consistency and recovery

“Simultaneous” means one logical batch delivered to both stores, not a distributed
atomic transaction. Stage immutable Parquet and versioned List observations under
the same batch ID. Keep the prior completed batch discoverable until both outputs
are read back and reconciled. Consumers select completed batches; raw List views
must visibly distinguish pending batches rather than imply atomic visibility.

Use deterministic identities from dataset, publisher keys, dimensions, period and
revision, with batch membership/version identity explicit. For sources without
keys, qualify canonical row fingerprints and duplicate occurrence handling. Do
not use row order as persistent identity. Retry after uncertain writes starts
with exact-target readback, not blind resubmission. Resume only incomplete work;
unchanged replay produces no duplicate rows or files.

A manifest tracks acquisition, Parquet and List statuses independently, including
partial, failed and complete. Advance the successful batch checkpoint only after
counts, source keys and content reconcile across required destinations. Retain
revision history; absence in an incomplete/delta response is not deletion. Apply
publisher deletions only with verified source semantics. Preserve local annotations
separately from importer-owned source fields. Schema drift is versioned or held,
never silently coerced or allowed to erase existing records.

## Ongoing intake and platform constraints

Qualify the exact endpoint/resource, licence, release calendar, change mechanism,
pagination and revision/deletion behavior for each dataset. The user's dates,
sizes, spatial detail and API availability are planning inputs, not verified SLAs.
CKAN metadata changes identify candidate resources; they do not prove row deltas.
Use hashes/ETags/release IDs as supported, with full reconciliation appropriate to
the source. ABS updated-after behavior must be qualified per selected dataflow.

Use separate Power Automate intake flows where supported under the existing
standard-connector-only constraint. Direct API acquisition and Parquet conversion
may require an existing qualified CLI/worker route; qualify how it runs unattended
and hands off to each flow. Do not assume cloud flows can execute local Python or
that premium HTTP/custom connectors are permitted. No paid service, new client,
licence, authentication workaround or new generic orchestration framework is
introduced by this plan. A manual import fallback is useful but is not completion
of the requested ongoing automated intake.

Per dataset, qualify List columns, indexed filters, pagination, batch size,
throttling, retention growth and API request budget with representative volume.
The 5,000-item view/query threshold is not a total List capacity limit. If the full
selected mirror is infeasible, retain the exact blocker; do not silently aggregate
or drop records. Geometry/large nested payloads remain lossless in raw/GeoParquet;
qualify a reversible List representation before claiming a full API mirror.

Use existing qualified Microsoft clients and private bindings. Preserve native
object and shared authentication ownership. Use internal browser only where
needed. Python work uses a verified repo-local Python 3.15.1 (or newer qualified
3.15 patch), with dependencies qualified in isolation. Project-owned code is
Apache-2.0; source data retains its publisher's terms and attribution.

Recurrences are dataset-specific and aligned to verified release behavior, with
concurrency one per dataset and independent failure/recovery. Scheduled activation
remains an explicit implementation boundary after qualification and the applicable
user authorization. Keep unapproved email, alerts and indirect notifications off.
No existing flow, schedule or tenant object changes during this planning task.

## Acceptance criteria

- Every named family is accounted for by concrete dataset/flow entries, or an
  explicit unresolved source/access dependency; none is silently marked complete.
- Each concrete dataset has its own flow, storage paths and independent state.
- A real bounded source acquisition produces retrievable original bytes and
  lossless source-grain Parquet; every API dataset also has a reconciled List mirror.
- Native readback proves identities, values, provenance and counts; local fixtures
  alone do not establish hosted/native completion.
- Changed-source intake, unchanged replay, partial dual-write recovery, uncertain
  write reconciliation and preservation of previous completed batches are shown.
- All pages/resources are accounted for; suppression, schema drift and revisions
  preserve source meaning. A failure in one dataset does not advance another's state.
- Each ongoing flow has qualified runtime/bindings, configured cadence and a
  successful scheduled run after authorized activation; manual-only sources remain
  explicitly manual/blocked for unattended intake.
- The existing directory links each dataset's stores and latest completed batch;
  no analytical output or substantive clinical conclusion is produced.

## Out of scope

Silver/gold layers, joins to internal HHS records, crosswalk construction,
reclassification, calculated HHS/college summaries, synthetic microdata/IPF,
forecasting, retirement risk, causal interpretations, dashboards, FTE/funding
models and benchmarking. Candidate join keys are descriptive metadata only.
Restricted/registered microdata, gated episode-level records and reconstructing
suppressed data are excluded. No source writes, public repository publication,
permission changes, notifications or unrelated PPG track reactivation.

## Reference basis

User tables and clarifications on 6 November define requested scope. Initial
publisher/platform references checked during scoping (not endpoint qualification):

- [ABS Data API guide](https://www.abs.gov.au/statistics/application-programming-interfaces-apis/data-api-user-guide)
- [AIHW MyHospitals API](https://www.aihw.gov.au/hospitals/other-resources/myhospitals-api)
- [Microsoft large Lists guidance](https://learn.microsoft.com/en-us/microsoft-365/community/large-lists-large-libraries-in-sharepoint)

Do not treat the user's microdata availability, month-of-release or geographic
coverage claims as verified facts; check selected products during onboarding.
