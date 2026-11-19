# OpenAIRE connected-publication bronze — 7 November 2026

A bounded OpenAIRE V3 generation is now retained in the existing SharePoint raw
archive. All49 selected canonical publication DOIs match49 complete research-product
records. The selection uses existing award/trial/dataset assertion connections,
not author-name or institutional-name matching. Raw records retain assertions
involving38 distinct project IDs and412 organisation IDs; these are provider
assertions, not confirmed CHHHS project/award/employment or identity relationships.

The first successful five-DOI probe is reused byte-for-byte; nine additional
requests complete ten queries. Original raw pages, unknown fields and metadata
are preserved. Page sizes, totals and unique record IDs reconcile. There is no
subject filtering before retention. Query selection, source dates and exact
request URLs remain in the manifest.Other sources' links are not independent
corroboration merely because OpenAIRE aggregates them.

The existing guarded archive route created four files, with exact native byte
readback and isolated local restoration of all15 original files. The initial
archive journal01 is empty: expired authentication stopped before writes. Same-client
QH renewal completed through the internal browser with user sign-in; journal02
is terminal. No source list, model/report, credential scope or schedule changed.

Private resume: `private/ops/openaire-bronze-20261107/final-acceptance.json`.
The packet retains connected-ids.json, generation/manifest.json and all raw pages,
exact-match accounting, local-restore.json, archive binding/plan and
archive-native-02/acceptance.json. Reuse these committed DOI outcomes; do not recrawl
them merely to reconstruct typed records. The existing adapter is
[scripts/openaire_source.py](../scripts/openaire_source.py); it captures complete
bounded raw responses, stops on errors/throttling without retries, preserves
partial failure evidence, and refuses truncated/drifting/duplicate pages.

## Scope and remaining work

This closes only the selected connected-publication slice. The other1,235 valid
publication DOIs remain unqueried, and standalone project/person/organisation
entity acquisition is not claimed. Related entities embedded in research-product
records are retained; their full entity objects are not inferred. Silver parsing
and any live consumer adoption are separate work. Keep provider provenance and
candidate semantics when reusing these fields.

Official [V3 parameter documentation](https://graph.openaire.eu/docs/apis/graph-api/overview),
[filters](https://graph.openaire.eu/docs/apis/graph-api/research-products/filtering),
[paging](https://graph.openaire.eu/docs/apis/graph-api/paging) and
[terms](https://graph.openaire.eu/docs/apis/terms) were read through the internal
browser. Public access is free at60 requests/hour; records require OpenAIRE Graph
CC-BY attribution. Live400 responses established the four-operator/five-value
limit; those failed probes are not source data or successful captures. This run
used12 provider requests total, including those probes. No short-lived token was
exposed, refreshed or substituted; the documented public route suffices.

Next core bronze work is relevant NIH RePORTER exact award/PMID links and selected
Grants.gov opportunity expansion. Wider OpenAIRE coverage remains explicit roadmap
work; MRFF/GrantConnect unattended access stays conditional. Semantic Scholar is
unmonitored. All emails, notifications and scheduled verification stay in the final
track, last. Two focused adapter tests and446 project checks pass; Conductor has
zero structural errors. Existing unrelated full-suite Word dependency gap is not
retested or represented as fixed.
