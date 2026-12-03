# NSQHS source discovery for flow planning — 24 October 2026

Requested first step before the next flow-sourcing track: identify actual source
channels. NSQHS is first priority. This report records public source inspection,
not Power Automate execution, tenant entitlement, subscription or deployment.
The existing external catalogue track owns publication identity/tranche coverage;
the proposed next track should own acquisition adapters and flow qualification,
reusing existing contracts and assigned native writers rather than duplicating them.

## Verified and candidate sources

| ID | Source and format | Observation | Recommended flow role |
|---|---|---|---|
| S01 | [Commission RSS](https://www.safetyandquality.gov.au/rss.xml), RSS 2.0 XML | Direct unauthenticated GET returned 200, application/rss+xml, parseable channel and 10 items with title/link/pubDate/guid | Supplementary discovery/change signal; filter relevant publications and deduplicate persistent GUID plus content changes |
| S02 | [XML sitemap](https://www.safetyandquality.gov.au/sitemap.xml), sitemap index | Direct GET returned 200, application/xml, eight child-map entries | Enumerate discovered URLs and detect inventory differences; fetch child maps and select scoped publication/standards/advisory paths |
| S03 | [NSQHS landing page](https://www.safetyandquality.gov.au/national-standards/nsqhs-standards), HTML | Official standards and key-download links visible | Curated authoritative entry point and reconciliation baseline |
| S04 | [Second-edition resource page](https://www.safetyandquality.gov.au/resources/national-safety-and-quality-health-service-standards-second-edition), HTML plus linked PDFs | Page identifies May 2021 update and separately links November 2017 publication; year/type and download links available | Extract publication metadata and discover edition-specific download URLs; preserve both versions |
| S05 | [Resource hub](https://www.safetyandquality.gov.au/national-standards/nsqhs-standards/resource-hub), HTML | Direct GET returned 200 with links to identified advisories and supporting resources | Discover resources within the bounded NSQHS tranche and reconcile selected membership |
| S06 | [Advisories](https://www.safetyandquality.gov.au/accreditation/advisories), HTML | Official advisory collection accessible through web read | Reconcile relevant advisory identities and publication pages; do not assume every advisory applies to NSQHS/local PPGs |
| S07 | [Third-edition engagement hub](https://www.safetyandquality.gov.au/national-standards/third-edition-engagement-hub), HTML and linked resources | Official edition-development page accessible | Observe draft/development status separately from adopted requirements |
| S08 | [Commission newsletters](https://www.safetyandquality.gov.au/news-and-media/newsletters), HTML/public archive and incoming email candidate | Official page advertises NSQHS Standards News; direct HTML read confirms the label and subscription route exists | Read public news/archive material first; later selected incoming-mail route can supply leads, never authoritative automatic applicability |
| S09 | [Latest news](https://www.safetyandquality.gov.au/news-and-media/latest-news?pagenum=1), paginated HTML | Official search result exposes standards-news and consultation announcements | Backstop announcements missed by the short RSS window; qualify complete selected pagination |
| S10 | CSV/XLSX standards export | No official complete NSQHS catalogue/action export verified in this bounded search; the [accreditation workbook](https://www.safetyandquality.gov.au/resources/nsqhs-standards-accreditation-workbook) inspected is PDF, not XLSX | Conditional file-import route only if a genuine scoped export is found or supplied; generated local CSV is derived data, not a publisher feed |
| S11 | Public standards API / JSON feed | No documented, supported NSQHS publication/edition/action API verified | Conditional adapter only after endpoint, documentation, coverage and access are established; do not infer API support from the site's CMS |

## RSS finding and limitations

### FS-01 source refresh and reuse inspection — 24 October 2026

The bounded CLI refresh retrieved the RSS feed, sitemap index, all eight listed
child maps, the NSQHS landing page, the second-edition publication page and the
third-edition engagement page. Exact raw bytes, response metadata, capture time
and SHA-256 receipts remain private. Responses were size-bounded, unauthenticated
HTTPS GETs with redirects disabled, using actual repo-local Python 3.15.1.

The eight child maps contain **15,803 URL occurrences and 9,003 unique URLs**;
6,800 are repeated occurrences across maps. All listed children were retrieved,
but this does not prove an exhaustive publisher catalogue or a coordinated
point-in-time snapshot. Preserve occurrence provenance when deduplicating. A
declared URL-path filter for NSQHS, the expanded standards title and third-edition
paths produces **103 distinct discovery candidates**. These are not 103 verified
publications or accepted local dependencies. RSS still contains ten items with
non-monotonic dates and remains supplementary to authoritative-page verification.

Both second-edition PDF links were downloaded separately and passed PDF-header
and leading source-control text checks. The May 2021 original matches the existing
retained capture hash; the November 2017 original is a different byte stream and
remains separate. The publication page's May 2021 link includes a doubled path
slash and returns 200; the separately checked retained canonical URL returns the
same bytes. Preserve those observed locators rather than silently rewriting links.
The page's release/update assertions remain distinct from URL upload directories,
HTTP modification dates, capture time and clinical applicability.

Fresh native readback of the existing standards-check flow matches its retained
definition and shows Started state with owner failure alerts Off. The only
connection-reference changes against the dated receipt are added solution logical
reference names; existing API IDs and connection names match. The graph reads
stored records through SharePoint and calls the existing Excel validation script;
it contains no explicit external HTTP acquisition action. No flow was invoked or
changed. Indirect script acquisition, current remote connector/DLP eligibility,
the producer/consumer write contract and native acquisition remain unqualified.

The existing surveillance capture/compare functions consumed a new two-source
snapshot on Python 3.15.1. The May 2021 PDF is unchanged; third-edition page bytes
differ from the dated baseline. That is a byte-change signal, not a semantic or
edition decision. The accepted baseline, cases and native records were unchanged,
and no notifications were sent. FS-01 remains partial until the exact native
capability, destination and ownership requirements are resolved. This source
refresh does not close FS-02 or native end-to-end acquisition.

Private receipts and reproducible checks:
`.local/nsqhs-source-refresh-20261024/`. Earlier bounded observations below remain
dated evidence; their one-child-map coverage limitation is superseded only for
this new retrieval pass.

The direct GET/parse updates the earlier bounded-search finding that no exact RSS
endpoint had been verified. Availability is now verified; completeness, reliability
and Power Automate compatibility remain unqualified.

The observed channel is site-wide, not NSQHS-specific. Its 10 items include clinical
care, imaging, person-centred care and primary/community care publications. The
first item's pubDate is March 2022, followed by March/February 2026 entries.
Therefore item order and response freshness cannot establish a complete current
change stream. ETag and Last-Modified headers were present, but conditional-request
behaviour was not tested. A changed HTTP header is not a changed policy edition.

Microsoft's [RSS connector reference](https://learn.microsoft.com/en-us/connectors/rss/)
lists a standard Power Automate connector, a List all RSS feed items action and
When a feed item is published trigger. It warns that equal/non-increasing pubDate
values can cause the trigger to skip items. Prefer evaluating scheduled/manual
list-and-reconcile with persistent identity/content deduplication for this feed;
do not rely solely on the publish trigger. Test the actual feed in the intended
connection before choosing the final route. Connector classification is not proof
of this tenant's permitted access.

## XML versus standards data

S02 is a sitemap index, not standards content or a requirements database. Its
eight child-map URLs and lastmod values describe web discovery. Follow the child
maps and retain complete retrieval accounting before asserting inventory coverage.
The first child map was also fetched and parsed successfully: 2,000 URL entries,
including NSQHS newsletter and edition-development URLs. The other seven child
maps were not enumerated in this bounded discovery; no whole-site count is claimed.
Use URL/lastmod changes as candidates for authoritative page verification; do not
derive edition dates, withdrawals or local applicability from them. RSS is also
XML, but has different structure and purpose. No separate full-content XML
standards export was verified.

## Flow routes to qualify next

1. **Discovery/reconciliation:** scoped official HTML indexes plus XML sitemap;
   RSS/news can add signals. Retain snapshots and reconcile additions, changed
   links and missing entries without treating a failed read as withdrawal.
2. **Metadata/capture:** resolve official publication pages, extract evidenced
   metadata and exact download links, fetch selected original bytes, verify content
   identity/hash/type and save to the existing library with readback. Preserve
   existing edition histories and replay keys. HTML parsing needs a qualified
   supported method; arbitrary HTML is not guaranteed to be valid XML.
3. **Optional incoming email:** [Office 365 Outlook new-email triggers](https://learn.microsoft.com/en-us/power-automate/email-triggers)
   can filter by folder/sender/subject. An exact selected mailbox and permitted
   connection are prerequisites. No subscription, mailbox access, mail connection,
   outbound message or forwarding was performed for this discovery.
4. **Conditional structured import:** parse JSON/XML/CSV only after an actual
   publisher endpoint/export is verified. Validate pagination, encoding/schema,
   identifiers, editions and field provenance. Do not make absent API/export routes
   prerequisites for useful NSQHS acquisition.

Generic web/XML/PDF retrieval through a flow requires verification of the actual
standard OneDrive URL-upload candidate, licensing/DLP, publisher access and
content limits. Existing source-surveillance code and native flows must be inspected
for reuse before proposing a new flow. Public HTTP success here proves neither
native flow access nor automatic cloud parsing. Retain manual/on-demand fallback.

## Required evidence for the next track

- Exact selected endpoints and scoped inputs, plus representative retained samples.
- Connector/action and current tenant route qualification without changing access.
- One real native metadata/capture result with downloaded readback and byte parity.
- Unchanged replay; edited item with old pubDate; truncated/missed feed; duplicate
  signals; redirect; changed bytes at the same URL; failed/partial sitemap retrieval.
- Stable checkpoints only after verified persistence, human-edit preservation,
  isolated recovery and no automatic clinical acceptance.

Later QH/Ahpra source families can reuse these adapter contracts after their own
endpoint qualification. Their prior discovered policy indexes and newsletters
are not evidence that they expose the same RSS/XML/API routes as the Commission.

This report completes source identification only. No new flow or scheduled job
was created, and no source channel is claimed production-qualified.

The standard-only CLI/bootstrap decision and qualification gates are recorded in
[the sourcing runbook](../conductor/archive/ppg_standards_flow_sourcing_20261024/bootstrap-and-harness.md).
Generic HTTP flow actions, premium connectors and Copilot are excluded.
