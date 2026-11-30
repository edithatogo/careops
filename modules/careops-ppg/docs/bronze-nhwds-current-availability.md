# NHWDS current public export qualification

On 7 November 2026 the official HWD summary metrics dashboard returned HTTP
200. Its active embed names the public Tableau view
`SummaryStatisticsMetricsPROD/SummaryStatisticsMetrics`; commented embeds are
not treated as active sources. Publisher page:
https://hwd.health.gov.au/resources/dashboards/nhwds-summary-metrics.html

A single supported CSV URL read of that exact view with `:showVizHome=no`
returned HTTP 404 JSON `missing-view`. The response is not CSV and is not
admitted as workforce observations. This qualifies only the public summary
metrics view's current route. It does not establish the availability or absence
of profession-specific dashboard exports, full NHWDS cubes or a registered
SuperWEB account. No new account, authentication, session or consent was used.

The full original publisher HTML and error response, together with exact URL,
status, byte count, SHA256 and retrieval time, remain private in
`.local/bronze-nhwds-current-route-20261107`. The publisher page SHA256 is
`03be3b48783661e076f6d5adc9bdf53a9b738e8074e12b89a00b8b68ea930fae`.
The exact error type was decoded and checked before recording this result.

The three independently prepared HTML summary datasets remain usable local
source captures with their actual years, 594 cells and full page context. They
are not substitutes for current granular cubes. Private-use permission covers
the selected project use and does not repair an unavailable publisher route.
Retain manual/registration/source dependencies explicitly until an exact export
is qualified. The [summary intake runbook](bronze-nhwds-summary-intake.md)
retains the prepared code and pending native delivery gates.

CSV URL syntax reference:
https://help.tableau.com/current/pro/desktop/en-gb/link_view.htm

## Interactive download capability check

The Codex internal browser subsequently rendered both the NHWDS Summary
Statistics Metrics view and MET College Fellows view successfully. The latter
displays Medical Education and Training (2025). Each actual Download menu
exposed Image, Vector Image, PDF and PowerPoint only; no Data, CSV or Crosstab
option was visible. Thus the direct CSV 404 is not evidence that the interactive
dashboards are unavailable. The observed public interface offers presentation
exports, without establishing an unattended structured-data source. This result
is limited to these two selected views and their visible default state.

Private observation record:
`.local/bronze-nhwds-current-route-20261107/interactive-export-observation.json`.
No download, login, filter enumeration or full cube export was performed.
