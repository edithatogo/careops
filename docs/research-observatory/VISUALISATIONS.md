# Visualisation delivery register

Default delivery: annotated figures with cohort, source, snapshot, denominator, missingness, provisional periods, interpretation and limitations.

| View | State | Required evidence |
|---|---|---|
| annual_output | implemented | cohort + resolved dates |
| impact_distribution | implemented | provider/vintage metric observations |
| citation_network | implemented | work IDs + observed references |
| source_coverage | implemented | source membership + missingness |
| forecast_validation | implemented_data_only | complete annual cohorts + rolling origins |
| dynamic_science_map | planned | validated topics + time windows |
| theme_evolution | planned | matched community/topic taxonomy across windows |
| multilayer_graph | planned | typed people/work/organisation/grant/trial links |
| normalised_impact | planned | comparable provider eligibility + definitions |
| citation_diffusion | planned | external incoming citations + guidelines |
| geographic_collaboration | planned | institution geocodes + adjudicated authorships |
| topic_maturity | planned | validated topic assignments + years |
| translation_pathways | planned | provenanced grant-study-output-policy links |
| network_resilience | planned | author identity resolution + uncertainty |
| forecast_fans | planned | horizon-specific interval calibration |
| provider_concordance | planned | identity resolution + shared upstream provenance |
| needs_alignment | implemented_data_only | comparable burden/service denominators and topic crosswalk |
| open_science | planned | data/code/trial registrations + OA observation dates |
| novelty_disruption | research_only | complete focal references + citing neighbourhood + lag controls |


## Added source-qualified renderers — 19 November 2026

Four additional diagram/plot families are implemented: `theme_evolution` (explicit historical source-target transition counts, not inferred flows), `needs_alignment` (comparable compositional share dumbbells), `translation` (observed linked-evidence count bars, not causal pathway Sankey) and `forecast_fan` (nested 80%/95% model bands only; calibration still required). The renderer rejects malformed or incoherent counts, categories and interval order. Controlled-brand review and real dataset acceptance remain open.
