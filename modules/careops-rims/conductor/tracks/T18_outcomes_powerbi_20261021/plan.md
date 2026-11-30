# CHHHS Research Outcomes delivery

This record restores the delivery plan referenced by the CareOps Conductor
register. It preserves the predecessor track identity and approved scope.

## Outcome contracts and three reporting outputs

| Predecessor tasks | Accepted delivery |
| --- | --- |
| 01–05 | Scoped target and recovery, monthly cohort parity, clinical wording, open-access coverage, and the report and model save/readback. |
| 06–13 | Knowledge, capacity, funding, partnerships, translation, health benefit, economics, participation, equity and reliability contracts. Measures without required inputs retain their unavailable status. |
| 14 | Qualified formulas in the working semantic model. Kept separate grains, eligible denominators and source dates. |
| 15 | Interactive report with source quality, complete months, facility drillthrough and keyboard reader evidence. |
| 16 | Native Goals scorecard with four domains, 23 indicators and four connected values after the later study-register addition. [Exact connection contract](../../../contracts/t18-scorecard-connections.json). |
| 17 | Native paginated A4 report uses the same model. Tested default, override, empty and invalid periods, with printable output. |
| 18 | Checked the selected surface bindings and cohort/measure agreement. The later publication source update adds retained OpenAlex assessment, three-provider coverage and separate citation observations. [CareOps reporting update](https://github.com/edithatogo/careops/pull/356). |

The dashboard contract records the current working publication report beside
the older portable fixture. Wider provider fields, relationship review and
comparable citation reach have their own scoped dispositions.

[Dashboard contract](../../../contracts/dashboard.contract.json) ·
[Publication technical baseline](../../PUBLICATION_STABILISATION.md)

## Publication contract reconciliation — 21 November 2026

- The current/restated publication view reports `T18-publications-2`. The
  immutable technical baseline keeps version 1. The originally reported view
  stays unavailable.
- Citation source observations uses exact, dated OpenAlex matches for the
  field-weighted citation indicator. It requires provider type and subfield,
  agreement on publication year, and a completed four-year citation window.
  The live retained generation qualified 665 of 1,355 canonical works and
  returned median FWCI 1.0134. The 2026 cohort has no eligible median.
  Use the dated benchmark within its own source generation. Keep Crossref and
  OpenCitations counts on their existing source-specific panels.
  [OpenAlex citation definitions](https://help.openalex.org/data/works/citations/)
- Publication Sources & Quality reports the retained field paths separately
  from match and missing counts. The working model returned 140 Europe PMC,
  232 OpenAlex and 45 Semantic Scholar paths.
- The interactive report compares OpenAlex, Europe PMC and Semantic Scholar
  on the shared UTC day with the most matched works for each pair. Ties go
  to the latest day.
  Coverage uses the selected canonical works. The three pairs contain 1,239,
  1,264 and 1,223 works on 2 November 2026. The paginated report includes the
  paired counts, dates and median absolute gaps. K03 is a report comparison
  with a separate field-weighted OpenAlex benchmark.
- A bounded backfill adds 11 works to each provider's retained evidence. The
  coverage measure counts real canonical keys and the scorecard K03 entry
  directs readers to Citation source observations.
- Publication Sources & Quality shows 120 DataCite candidate references to
  current register publications. Two more references share one external DOI.
  The paginated summary reports the linked and external scopes. The source
  records preserve original relation type, direction and evidence lineage.

[Publication technical implementation and source coverage](../../../docs/PUBLICATION_WIDER_TECHNICAL.md)

## Publication networks and themes

[Analysis contract](../../../contracts/publication-analysis.json) ·
[Replay and consumer verification](../../../docs/PUBLICATION_ANALYSIS.md)

| Work | Verification | Status |
| --- | --- | --- |
| Reference coverage | Reconcile linked, usable, empty, unresolved, unavailable and unlinked work counts per source against all 1,355 canonical keys. | Verified across the retained source inputs. |
| Citation network and co-citation | Audit exact directed edges, external references, components and isolates. Reproduce co-citation and coupling by source and retain pair-level evidence privately. | Verified across the whole selected register. |
| Theme assignments | Reapply the versioned title rules to the entire cohort. Review a stratified title sample and retain exact changes, overlaps, unclassified works and annual denominators. | Verified rule replay and stratified review. |
| Model and dashboard | Generate one table plus a report page using the same edition. Check model columns, measures, visual bindings and exact definition deltas. | Verified candidate definitions and bindings. |
| Scorecard and paginated report | Resolve four supporting values to the dashboard measures and append the model-bound A4 section. Check values, binding and report schema. | Verified candidate definitions and bindings. |
| Native adoption | Verify the model import, native DAX counts, dashboard and paginated rendering, and scorecard readback for the promoted edition. | Verified live on 23 November 2026. The four connected values agree across the model, dashboard and paginated summary. |
