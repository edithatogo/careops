# Fresh acquisition and sitemap children — CLI implementation/review, 28 October 2026

## Additional Standard-route investigation — 29 October 2026

The installed M365 CLI help confirms `pa connector list` lists custom connectors;
the existing FlowAgent metadata route was therefore used for four bounded Default
environment operation searches (`download`, `fetch`, `web page`, `url`). Each
returned 100 results at the requested limit, not an exhaustive connector census.
The newly surfaced MiniSoup `FetchHTML`, Docparser `FetchDocument`, and QPP
NextGen `DownloadBlob` connector entries are Premium. Plumsail Forms
`DownloadAttachment(fileUrl)` is Standard, but its exact environment connection
list is empty, and its attachment-oriented metadata does not establish arbitrary
public-source support. No alternative connected Standard acquisition route was
qualified; no connection was created and no operation or flow was run. The exact
source-flow M365 CLI read reports Stopped and alerts Off. The prior specific
OneDrive failures and consumed leases still govern; no unchanged retry was made.

The next useful qualification requires a newly identified connected Standard
operation whose documented scope covers these publisher URLs, followed by an
operation-specific SharePoint destination/effects preflight and a bounded native
run with content, URL and byte/hash readback. Search absence is not proof that
no other connector exists. Fresh page/PDF and sitemap child acquisition remain
partial, as do the dependent integrated acceptance tasks.

## Current decision and outcome

The user explicitly retained **native Power Automate downloading as a completion
requirement** after considering a CLI-to-SharePoint operational fallback. CLI reads
below are diagnostic evidence only. SharePoint remains the selected staging provider;
no OneDrive staging write or fallback substitution is authorised by this decision.

## Exact bounded source evidence

The repo-local Python 3.15.1 runner made one unauthenticated, bounded HTTPS GET per
source, with redirects disabled and no retries. The current sitemap index declared
eight children; all eight were fetched and parsed. The fresh reconciliation retains
15,831 URL occurrences, 9,016 unique URLs and 6,815 repeated occurrences. The selected
103-URL NSQHS scope is unchanged against the retained comparison snapshot. Global
counts differ from the older 15,803/9,003 snapshot; do not describe the whole sitemap
as unchanged or infer a simultaneous publisher snapshot, complete catalogue or removals.

The selected publication landing URL returned HTTP 200 with a 2,468-byte anti-bot
interstitial, not the expected publication page. The existing representation validator
and publication parser both reject it. No challenge, refresh URL or script was followed.
No new publication-page capture or fresh page-to-PDF linkage is qualified.

A separate GET of the exact already-selected doubled-slash PDF URL returned 2,794,382
bytes, passes the PDF representation check and matches the retained selected SHA-256.
This proves bounded CLI retrieval of that exact PDF only, not fresh page linkage,
native flow retrieval, edition currency or new catalogue identity.

Private source receipts, raw bytes and comparison outputs are retained in
`.local/fresh-acquisition-sitemaps-20261028-v1/`, including
`qualification.json`, `fresh-acquisition-proof.json` and `review-proof.json`.

## Native route and task disposition

- FS-01.4: preserve the specific Standard-download hold. Current exact Default
  connector metadata describes OneDrive CopyFile as URL-to-destination-path; the
  SharePoint CopyFileAsync operation has site/body parameters and supplies no
  qualified general external-public-URL download route. Earlier OneDrive native
  transfer failures remain evidence; no unchanged retry or connection creation.
- FS-03.3 / FS-04.3: partial. Retained SharePoint staging and a fresh CLI PDF do not
  prove fresh native page/document acquisition. The new page challenge is an
  additional CLI-source observation, not an explanation proven for earlier flow errors.
- FS-06.2 / FS-06.4: refresh diagnostic child-map evidence and scoped reconciliation.
- FS-06.3: partial, held on FS-01.4. Eight CLI children do not close native acquisition.
- FS-06.5: keep existing failure/backstop fixture qualification separate from native
  child failure/runtime proof.

Next eligible native acquisition action requires a materially changed, supported
Standard download route that works for these exact public sources, plus approved
exact destination effects and bounded runtime/readback. No currently qualified
replacement was established. SharePoint-reading graph integration remains separate
work; changing storage alone does not resolve the public-download hold.

## Conductor review and fixes

Seven offline evidence checks confirm exact child index membership, receipt/raw hash
parity, complete child parsing with preserved occurrences, rejection of the real
interstitial by both HTML checks, exact fresh PDF parity and no false native/mutation
completion claims. Review found a dormant private-runner call missing the required
expected-title argument; fixed and syntax-checked without replaying source requests.
Seven targeted existing unittest cases pass on Python 3.15.1, covering original
representations, failed-child incompleteness, duplicate occurrences, HTML errors and
doubled-slash publication links. No production parser changes were needed.

Zero native writes, flow saves, runs, activations, notifications, auth changes or
checkpoint advances occurred. The goal and sourcing track remain incomplete.

## Final supported-route review

A further exact Default-environment metadata read confirms Plumsail Forms
DownloadAttachment accepts fileUrl. This alone proves neither arbitrary publisher
URL support nor an available connection. Microsoft's [connector documentation](https://learn.microsoft.com/en-us/connectors/plumsailforms/)
requires a Plumsail account and describes processing form submissions/attachments;
there is no existing qualified connection. No new service/account was introduced.

Microsoft's [Graph file-content upload](https://learn.microsoft.com/en-us/graph/api/driveitem-put-content?view=graph-rest-1.0)
requires the caller to supply a binary stream. It is not a replacement native
public-source fetch. The [retired URL-upload preview](https://devblogs.microsoft.com/microsoft365dev/important-update-on-onedrive-url-upload-feature/)
was consumer-OneDrive-only and retired in 2024. That retirement does **not** prove
the distinct OneDrive for Business connector action is retired; its exact native
failures remain the applicable evidence here. Its [documented 20-second success caveat](https://learn.microsoft.com/en-us/connectors/onedriveforbusinessconnector/)
also means action success alone cannot establish verified download completion.

The same native-source download blocker remains after the retained route discovery,
fresh-source/child evidence and this supported-route review. No live process or
external job is pending. Further progress requires a materially changed, supported
Standard source-download route for the exact publisher URLs with qualified existing
connection/destination effects and bounded native run/readback, or a later explicit
change to the user's constraints. No such change is inferred. The user declined the
CLI operational fallback, so it is not a next implementation task. Preserve all
partial statuses and the SharePoint destination.
