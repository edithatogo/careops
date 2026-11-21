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
