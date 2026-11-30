# RIMS publication technical implementation

The publication model, interactive report and paginated report use the
existing CHHHS Research Outcomes semantic model. The native Goals scorecard
reads the connected publication output and open-access measures from that
model. The interactive and paginated reports carry citation comparisons.

The model dictionary links K01, both K02 measures and the paired K03
calculations to their current sources. K01 uses Brisbane's reporting cutoff
for both default and selected months. Crossref coverage uses the same distinct
publication cohort as the other measures when date or facility filters apply.

## Implemented source use

| Source | Publication use | Evidence retained separately |
| --- | --- | --- |
| PubMed | Canonical PMID and DOI, publication dates/types, source coverage, and publication contributor, affiliation and reference assertions | Full XML, raw names and affiliations, and ambiguous identifiers |
| DoRA | Stable source record keys and publication metadata, merged with PubMed on exact eligible identifiers | Source rows and linkage exceptions |
| Europe PMC | Source-matched publication counts, retained field coverage and dated citation observations | Full provider records and field-level lineage |
| OpenAlex | Dated open-access data, eligible field-weighted citation impact, raw citation count comparisons and contributor assertions | Provider classification and affiliations with their original meaning |
| Semantic Scholar | Source-matched publication coverage and dated citation count comparisons | Complete retained enrichment fields, unresolved identifiers and per-work provenance |
| Crossref | Registered DOI citation counts and source update/version relationships | Deposit dates and relationship evidence in their source context |
| OpenCitations | Dated citation counts and incoming citation observations for unique DOI matches | OCI and citation endpoints, separately from author or outcome identity |
| DataCite | Exact dataset or software DOI and relation type/version, linked to the current canonical publication where unique | Entire provider response and unresolved or external publication targets |

Retained fields without a current reporting use remain available through
the source archives and existing field profiles. Raw provider text, source
documents, unresolved identities and private assurance records stay in those
stores. The [source utilisation track](../../../conductor/tracks/rims_full_data_utilisation_20261110/index.md)
maintains the field-level profiles and products. This technical release
covers the publication consumers in that programme.

## Native comparison and relationship results

The working model contains 1,355 canonical publications. PubMed contributes
1,288 and DoRA 709, with 642 overlaps. The original enrichment generation
contains 4,032 source/work pairs. The verified backfill adds 33 exact matches
for 11 works across the three indexes. The supplemental model archive page
keeps the original provider response bytes and observation timestamps.

| Provider pair | Same-day works | Coverage of current register | Median absolute count gap |
| --- | ---: | ---: | ---: |
| OpenAlex and Europe PMC | 1,239 | 91.4% | 2 |
| OpenAlex and Semantic Scholar | 1,264 | 93.3% | 1 |
| Europe PMC and Semantic Scholar | 1,223 | 90.3% | 2 |

All three use 2 November 2026 UTC. Each pair uses the shared UTC day with the
most matched works. Ties go to the latest day. A known zero count participates.
Missing or conflicting counts stay outside that pair's eligible population. Pairwise
medians describe differences between indexes. OpenAlex field-weighted impact
has its own completed-window denominator. Crossref and OpenCitations retain
their own count scope. See the [comparison implementation](../scripts/prepare_publication_comparison.py).

All 122 retained DataCite references reconciled with 21 archived response
files. Of these, 120 matched a unique current canonical publication and two
pointed to the same external DOI. All are dataset assertions at this edition.
The relationship [assurance adapter](../scripts/publication_relationship_assurance.py)
keeps original evidence identity, direction and revision. It counts an
upstream assertion once across redistributors and reopens only decisions
whose material evidence or verified authority changed.

## Publication enrichment and external observatory

P18–P21 were accepted against the frozen publication generation in the
[publication enrichment track](../conductor/tracks/publication_source_completion_20261103/plan.md).
The separate [source operations track](../conductor/tracks/source_operations_20261121/plan.md)
owns recurring acquisition, later generations and follow-up relationship cases.

The [external observatory](../../../docs/research-observatory/DESIGN.md)
uses its own retained public-source population. Its exact-PMID comparison
has 1,213 overlaps, 14 DOI disagreements and 187 year disagreements. Those
differences remain visible in the technical output. The observatory uses the
same-work, UTC-day comparison definition in its published-source analytics.

## Conductor contract closeout

The 12 publication tasks cover the selected eight-source technical baseline.
The earlier source archive, registry, model and reporting receipts cover the
accepted generation of 1,355 canonical works. Each later generation follows
the existing acquisition, promotion and recovery contracts.

| Task | Evidence for the selected scope |
| --- | --- |
| B01 · Source inventory and retention | The source table above and the [adoption register](../../../portfolio/rims/existing-source-adoption.json) identify the eight source scopes. The DoRA registry uses its existing authorised access and private retained copy. The [provider registry](../../../portfolio/research-observatory/config/source-registry.json) records access and redistribution review for the seven external sources. Reuse is limited to the accepted retained metadata and derived outputs. |
| B02 · Original payloads | The [enrichment closeout](../conductor/tracks/publication_source_completion_20261103/plan.md#implementation-closeout--21-november-2026) and bound provider archives preserve bytes, pagination and dispositions. The backfill adds 33 source/work pairs and keeps the original 4,032. |
| B03 · Fields and completeness | The existing field profiles and [T18 field readback](../conductor/tracks/T18_outcomes_powerbi_20261021/plan.md#publication-contract-reconciliation--21-november-2026) record populated paths and missingness. Non-consumed fields retain their archive disposition. |
| S01 · Identity and types | The canonical publication register uses explicit PMID, DOI and source keys. The [metric contract](../contracts/publication-outcome-metrics.json) defines date roles, precision and unknowns. |
| S02 · Transform and lineage | The [retained source programme](../../../conductor/tracks/rims_full_data_utilisation_20261110/plan.md#working-publication-slice--21-november-2026) links provider archives to typed observations and preserves source-only fields and candidate relationships. |
| S03 · Duplicate, conflict and revision handling | The [relationship assurance](../scripts/publication_relationship_assurance.py) keeps origins and versions and reopens affected decisions. The [correction and withdrawal replay](../tests/test_connect_research_portfolio.py) exercises the existing portfolio-to-report projection with retained history. |
| G01 · Population, access and denominators | The [metric contract](../contracts/publication-outcome-metrics.json) defines one canonical work per selected snapshot, complete Brisbane months and assessed cohorts. The selected reporting audience uses the existing private workspace access. A wider row-level audience policy belongs to viewer rollout. |
| G02 · Business outputs | The [monthly export track](../conductor/tracks/T14_complete_exports_monthly/plan.md) and one shared model provide the bibliography, counts, open access and citation evidence. The data remains available through the existing readers. |
| G03 · Reporting bindings | [T18](../conductor/tracks/T18_outcomes_powerbi_20261021/plan.md#outcome-contracts-and-three-reporting-outputs) records the accepted interactive, Goals and paginated bindings. The originally reported view displays its unavailable state until an issued edition is evidenced. |
| P01 · Decision and uncertainty | Use correction and withdrawal evidence to prioritise review. Use eligible paired cohorts for citation comparisons and assessment coverage for open access. Attribution and compliance decisions require applicable evidence and authority. |
| P02 · Snapshot-bound decision support | The correction replay preserves the relationship key and reports the newer evidence. Withdrawal stays visible as history, outside active connection counts. The [observatory charts](../../../docs/research-observatory/VISUALISATIONS.md) use the separate frozen public discovery cohort. |
| P03 · Sign-off, audit and recovery | The [guarded writer](../scripts/prepare_publication_guarded_writer.py) preserves edits and refuses a stale preimage. The [report snapshot preparer](../scripts/prepare_publication_reporting_snapshot.py) keeps technical baselines and issued editions distinct. Existing issue authority and recovery remain with [delivery and operations](../conductor/IMPLEMENTATION_AND_OPERATIONS.md). |

The controlled regression exercises an original assertion, a corrected
source revision and a withdrawal through the normal report payload builder.
The report definition keeps the state column and uses one candidate-filtered
count for outgoing and incoming connections. Native promotion of later
generations follows the existing rollout track. The 46-flow release remains
in draft.

## Whole-register publication analysis

The [publication analysis contract and replay](PUBLICATION_ANALYSIS.md) extend
the retained cohort with reference-list coverage, directed citation links,
source-specific co-citation and bibliographic coupling, and reviewed title
tags. One edition supplies the model table, dashboard page, scorecard bindings
and paginated appendix.
