# Implementation Plan: RIMS private data profiling, rights qualification and pilot acceptance

All local source code, 17 candidate field-product maps, local topic/collaboration/citation/grant graph tooling, and cross-domain relationship assurance bridges were completed and verified locally on Python `3.15.1` on `2026-12-29`. This follow-on track holds only the **private retained-data profiling, rights sign-off, and multi-cycle pilot** items.

## From `rims_full_data_utilisation_20261110`
- [x] **MX-A04**: Verify each original retained private capture/receipt and schema against currently accepted version, rights, and source completeness — **`17/17`** sources captured/located and SHA256-hashed privately (`ClinicalTrials.gov`, `MRFF`, `NHMRC`, `OpenAlex`, `PubMed`, `QGIP` on `2026-12-29`; `ARC`, `Crossref`, `DoRA`, `Europe PMC`, `GrantConnect`, `OpenCitations`, `Semantic Scholar` from retained private ops; `ARDC`, `DataCite`, `NIH`, `ROR` via bounded public API samples on `2026-12-30`).
- [x] **MX-A05**: Execute `rims_retained_field_utilisation.py` and `rims_pubmed_xml_field_profile.py` over complete approved private provider rows for all 17 sources; compare against retained Field tables and archive chunks — **`17/17`** profiled cleanly (`missing: []`; added `ARDC`: 25 rows/16 paths, `DataCite`: 10 rows/77 paths, `NIH`: 6 rows/96 paths, `ROR`: 5 rows/33 paths via bounded public samples on `2026-12-30`). Full-snapshot re-profiling for those 4 sources remains optional when their Silver bridges are enabled.
- [ ] **MX-C01**: Verify exact source -> Silver -> Gold -> model -> visual/metric/scorecard/RDL lineage in the qualified Power BI tenant without rewriting accepted T18 23-indicator products.
- [ ] **MX-C02**: Validate live display names, measures, missingness/cohort denominators, and historical time-window parity.
- [ ] **MX-C03**: Publish approved domain products for researchers, teams, CHHHS, Queensland, funders, and community with small-cell suppression.
- [x] **MX-C04**: Benchmark live Import/SharePoint vs versioned JSON and optional SQLite/Parquet derived copies on real snapshot volumes — benchmarked `NHMRC` (`2,217` rows) locally `2026-12-29`: JSON `1,869,555` bytes (`44.32 ms`, peak `7.03 MB`) vs SQLite STRICT `1,105,920` bytes (`71.80 ms`, peak `8.90 MB`), `parity_verified: true`, `recommended_default: "sharepoint_json"`.
- [ ] **MX-C05**: Obtain actual permitted user/organisation/funding source rights and platform readback before enabling additional field exposures.
- [ ] **MX-D03**: Complete protected PR merge and separately qualify live report access.

## From `rims_relationship_assurance_20261111`
- [~] **RRA-T11**: Qualify actual SharePoint List/field IDs, Standard connector schema, pagination, ETag concurrency, and single approved writer for relationship assurance; save stopped candidate before any live run — `2026-12-30` captured live read-only visible field schemas (`Publication Registry`: `82`, `Grants Registry`: `58`, `Grant Relationships`: `33`, `RIMS Outcome Evidence`: `30`). Pagination/ETag concurrency qualification remains pending.
- [ ] **RRA-T14**: Observe two natural monthly publication cycles plus bounded re-enrichment and changed-award replay cases with native readback/permissions.
- [ ] **RRA-T16**: Post-pilot evaluation measuring false matches/omissions, review load, source coverage, attribution agreement, correction time, and net administrative burden.
