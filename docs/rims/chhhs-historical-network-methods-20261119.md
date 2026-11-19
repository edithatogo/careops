# CHHHS historical scientific citation networks — source-qualified implementation, 19 November 2026

## Source and views

All numbers below derive from the already versioned public OpenAlex candidate works and directed reference edges in this branch, snapshots 12–13 November 2026. They are discovery results, **not an independently adjudicated CHHHS publication census**.

| View | Observed candidate works | Definition |
|---|---:|---|
| Full historic discovery | **2,280** | Every deduplicated candidate, including isolates, 1925/1926 nonlocal false positives and provisional 2026 |
| All connected publications | **1,012** | Every candidate incident to at least one of **2,196** observed within-candidate directed citation links |
| Last 10 complete years | **1,120** | Publication years 2016–2025, inclusive, induced internal citation edges only |
| Last 5 complete years | **691** | Publication years 2021–2025, inclusive, induced internal citation edges only |
| Evidence-excluded history | **2,278** | Raw discovery excluding precisely two source-documented Adelaide false positives |

**Do not add the counts.** Multiple views share works. Older cited references are tracked separately from recent-window within-period citation edges. **2026 is provisional and excluded from completed-year comparisons.**

The source records describe observed citing/cited works, not the authors' as-published affiliations. Therefore citation inspection alone cannot certify organisational eligibility. An affiliation reviewer must inspect publication-level as-published affiliations, institution identity and historical geography.

## Empirical identity exceptions

The source QC names **W2974936719** (1925) and **W2976887700** (1926) as affiliated with Mareeba Babies' Hospital, **Adelaide**, not Mareeba Hospital, Queensland. Their raw discovery records remain visible for traceability, but the evidence-filtered view removes them.

Earlier supplementary facility queries surfaced 22 reviewed source assertions: **10** as-published local historical hospital *candidates*, **7** assertions identifying distinct organisations (including Gurriny Yealamucka), and **5** unresolved search matches. None of the ten is independently verified as a present-day CHHHS work, and a wrong *facility assertion* does not automatically exclude a work that may have an independent valid authorship affiliation.

## Improved recall/precision search strategy

Run two separate PubMed affiliation hedges: a sensitive union of Cairns Hospital, Cairns Base Hospital, historic Cairns District Hospital, HHS aliases and rural facility variants; and a specific hospital/HHS alias query. Check indexing-era sensitivity rather than equating indexing gaps with missing publications. Cross-check OpenAlex institution **I2800926667** (not all of CHHHS) plus raw affiliations, exact DOI Crossref metadata, PubMed/Europe PMC records, ROR organisation IDs and ORCID researchers. Use the complete source affiliation evidence before eligibility decisions.

## Review workstream

Prepare **57 disjoint reviewer batches of up to 40 works** from the frozen 2,280-candidate CSV, with an exact OpenAlex ID, title, publication year, source route, as-published affiliation evidence, institution and geography, dated reviewer decision and abstention. Set uncertain records to `unresolved`. A cheaper qualified agent could draft evidence extracts per batch, but no agent delegation is claimed here. A human adjudicator and independent sample must accept conclusions before the `human_verified` cohort is defined.

## Known limitations and next gates

The integrated graph is deliberately citation-edge-sparse because only references within this candidate corpus are counted: the wider outside-world reference graph was not harvested here. Institutional historic-name coverage and publication type are heterogeneous. External sources have different historical availability and may add older/later works. This is not an employment, quality, economic-return or clinical-impact graph.

Before declaring accepted: qualified API retrieval and refresh, source-rights confirmation, full affiliation adjudication, false-negative review by era, duplicate cross-provider resolution, verified Python 3.15.1 parent runtime, hosted security/privacy/source CI and independent scientific review.

The HTML explorer embeds all data and scripts; it uses no CDN or telemetry. Source code for the reusable generator and reviewer batching is supplied separately in the v0.3 implementation package; the HTML is a source-qualified public snapshot, not a live connected application.
