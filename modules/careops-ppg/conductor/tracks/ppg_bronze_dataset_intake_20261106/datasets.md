# Initial dataset and flow register

This is the original planning register. The current concrete selections, reserved
flow/storage identities, evidence and explicit source dependencies are in the
[contract catalogue](../../../config/bronze/dataset-contracts.json) and
[Phase 1 audit](contracts-and-runtime.md). MYH0010 is natively qualified; the
planning placeholders below are retained as scope history.

Each ID below is a separate intake unit, not a shared provider flow. Braced
suffixes mean independently released child datasets must be enumerated before
implementation; they do not identify a deployable wildcard flow. Every row is
planned/unqualified. Exact endpoints and private destinations are not yet bound.

Storage: R = unchanged originals; P = Parquet; G = GeoParquet when applicable;
L = dedicated source-record List. API-delivered records always require L in
addition to R/P, including when an API is discovered for a provisional static row.
For CKAN, separate package metadata from the actual resource dataset; metadata
API access does not make a downloaded binary file a row-level API.

| Dataset ID | Separate product / proposed intake | Target | Cadence input to verify |
|---|---|---|---|
| abs_erp | ERP, split incompatible dataflows if needed | R/P/L | Annual/subannual by product |
| abs_lfs | Labour Force, split independently released tables | R/P/L | Monthly; other products separately |
| abs_census_{product} | Selected open Census aggregate products | R/P/L for API; R/P for files | Census release schedule |
| aihw_myhospitals_{product} | Separately released API measures / bulk products | R/P/L for API; R/P for bulk | Product-specific quarterly/annual |
| geography_mmm | Modified Monash classification resources | R/P/G; L if record API | Publisher updates |
| geography_dpa | Distribution Priority Area resources | R/P/G; L if record API | Annual / revisions |
| geography_dws | District of Workforce Shortage resources | R/P/G; L if record API | Annual / revisions |
| geography_asgs_{edition_product} | ASGS boundaries/codes by product and vintage | R/P/G; L if record API | Edition/product releases |
| nhwds_{profession_product} | Open workforce supply cubes by profession/product | R/P; L if record API | Annual by profession |
| met_{product} | Open medical training tables/cubes | R/P; L only for source-published summary | Annual, verify month |
| jsa_ivi | Internet Vacancy Index | R/P | Monthly |
| jsa_tnv | Total New Vacancies | R/P | Quarterly |
| jsa_osl | Occupation Shortage List ratings | R/P/L | Annual |
| jsa_employment_projections | Published employment projections, separate from OSL | R/P | Publisher release schedule |
| mbs_utilisation_{product} | Open MBS utilisation tables | R/P; L if record API | Monthly/annual by product |
| pbs_utilisation_{product} | Open PBS utilisation tables | R/P; L if record API | Monthly/annual by product |
| ihacpa_nhcdc_{product} | Published cost tables | R/P | Annual |
| ihacpa_nwau_weights_{edition} | Published price/adjustment weights | R/P/L for published rows | Annual |
| ihacpa_nep_{edition} | National Efficient Price publication/tables | R/P for tables; retain originals | Annual |
| phidu_{atlas_module} | Social Health Atlas separately released modules | R/P | Module-specific/ad hoc |
| qld_health_{resource} | Selected open hospital performance resources | R/P/L for API; R/P for files | Quarterly/annual by resource |
| hwq_{product} | Health Workforce Queensland open summary products | R/P; L for published summaries only | Annual, verify availability |

Flow naming: `bronze_<concrete_dataset_id>_intake`. Editions are separate stored
revisions unless a new schema/product requires a distinct contract; avoid creating
a new schedule for every ordinary revision. Resolve edition placeholders to a
stable product identity during onboarding while preserving vintage in each batch.

G-NAF is mentioned as spatial context in the user's second table but not explicitly
selected as a delivery product. Record it as a candidate requiring scope selection;
do not silently add its address-scale intake. Internal HHS facility lists and
computed HHS/college benchmarks are outside this bronze register.

For each concrete entry record: publisher and product ID, open licence, exact
resources/query, source grain and keys, classification/geography vintage, schema,
release/change behavior, polling cadence/timezone, flow identity, runtime route,
raw/Parquet paths, List binding where required, size/row estimates, indexes,
checkpoint/recovery location, native owner and evidence status. Keep sensitive
bindings in the existing private source of truth, not this register.


## Regional IVI split — 7 November

The concrete `jsa_ivi_anzsco2_regions` contract selects the publisher Averaged
series. `jsa_ivi_anzsco2_regions_indexed` separately selects Indexed. Each has a
separate flow, control List/library, immutable full original, Parquet/context,
manifest, schedule and recovery state. Neither recomputes or unions the series.
The complete Notes/Averaged/Indexed workbook remains retained in both histories.
Current native status lives in the contract catalogue, not the planning rows above.
