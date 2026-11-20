# Source capability register

Parser/collector availability does not mean credentials, rights, source coverage or deployed operation have been qualified. All live qualification remains pending in this release.

| Source | Tier | Access | Parser | Retrieval route |
|---|---:|---|---|---|
| openalex | 1 | free_key | implemented | implemented |
| pubmed | 1 | public | implemented_xml | exact_ids |
| crossref | 1 | public | implemented | exact_doi |
| europepmc | 1 | public | implemented_core | implemented |
| orcid | 1 | registered_public | public_record | exact_id |
| ror | 1 | public | implemented_v2 | exact_id |
| datacite | 1 | public | implemented | exact_doi |
| icite | 2 | public | implemented | pmid_batch |
| opencitations | 2 | registered_public | planned | gated |
| semanticscholar | 2 | free_key_optional | implemented | exact_doi |
| unpaywall | 2 | public_contact | implemented | exact_doi |
| dimensions_metrics | 2 | registered_terms | planned | gated |
| openaire | 4 | terms_dependent | planned | gated |
| clinicaltrials | 4 | public | implemented_v2_import | exact_nct |
| anzctr | 4 | approved_export | contract_only | gated |
| nhmrc | 4 | public_download | typed_file_import | file_import |
| mrff | 4 | public_download | typed_file_import | file_import |
| arc | 4 | public_download_api | typed_file_import | file_import |
| dimensions_analytics | 4 | licensed_or_approved_project | contract_only | gated |
| overton | 4 | licensed | contract_only | gated |
| altmetric | 4 | access_dependent | contract_only | gated |
| lens | 4 | registered_terms | contract_only | gated |
| epo_ops | 4 | registered_terms | contract_only | gated |
| patentsview | 4 | registered_terms | contract_only | gated |
| aihw | 5 | dataset_specific | typed_file_contract | file_import |
| abs | 5 | dataset_specific | typed_file_contract | file_import |
| qld_health | 5 | public_or_authorised | typed_file_contract | file_import |
| guidelines | 4 | document_specific | typed_link_contract | file_import |
| crossref_event_data | 0 | retired | not_supported | disabled |

Dimensions Metrics is separately gated from Dimensions Analytics. No deprecated Crossref Event Data collector is used. Source documentation URLs and credential-variable names are in the machine-readable register; no credential values are present.
