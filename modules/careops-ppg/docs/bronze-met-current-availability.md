# Current MET export availability

On 7 November 2026, the official HWD MET dashboard page returned HTTP 200 and
contained 21 active production Tableau view links. Commented TEST links were
excluded. The page bytes were unchanged from the earlier retained capture
(SHA256 `a5b8fa68511a472249684250810b4316910d7b1bb8e60db0acd9e72f38597daa`).
Publisher: https://hwd.health.gov.au/met-primary/index.html

The supported Tableau CSV link form was checked once for each exact production
view with `?:showVizHome=no`. All 21 returned HTTP 404 with the JSON error type
`missing-view`. The initial fellows URL without that option redirected to the
public profile frontend and also returned 404. These are observed public-route
failures, not evidence that a login, another client or a different account would
resolve them. No authentication, consent or account changes were attempted.

The unaltered publisher page, extracted production links, every original response
and actual HTTP URL/status/length/SHA256/time proof are retained privately in
`.local/bronze-met-current-route-20261107`; `qualification.json` records each
view separately. The fellows result is explicitly reused rather than requested
again in the 21-view check. HTML/JSON errors are never admitted as CSV data.

The 100 historical MET 2019 workbooks remain separate qualified source products.
They do not stand in for current training cohorts. Current MET remains an
explicit source dependency until a publisher-supported available export or a
permitted manual source is supplied. Even a successful default-view CSV would
need its own exact grain/filter/period contract; it would not prove full cube
coverage. No guessed workbook name, reconstructed values or historical-current
substitution is used.

Tableau documents the CSV URL extension at
https://help.tableau.com/current/pro/desktop/en-gb/link_view.htm .
The result above is limited to the publisher's 21 listed view paths on the
recorded date; it does not assert every possible MET export is unavailable.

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
