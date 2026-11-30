> Scope update, 31 October 2026: cross-tenant recovery is removed from commissioned scope. Clean same-tenant recovery remains supported; Power BI stays on the roadmap. Historical statements below retain their original dates. See [commissioning](product-commissioning.md).

# Source-update channel catalogue

Reference date: 30 October 2026. PPG is the overarching product. Separate
staging lists are acceptable until a unified PPG system is defined. This catalogue
is not evidence that a channel is subscribed, deployed or running. Public availability, saved definitions,
successful collection and scheduled operation are separate evidence levels.
Unresolved values below are deliberately unknown, not guessed defaults.
“Commission” means ACSQHC, the Australian Commission on Safety and Quality in
Health Care; it does not mean the Aged Care Quality and Safety Commission.

No native flows, subscriptions, mailbox routing or tenant settings were changed
to prepare or save this catalogue. Private connections, mailbox identifiers,
tenant bindings and operational receipts are excluded. Existing delivery evidence
is described in [the delivery record](source-update-flows-delivery-20261030.md).

## Current delivery status — 30 October 2026

Fourteen qualified collectors cover sixteen source channels: Commission RSS, eight
TGA feeds, three newsletters, one internal structured register and one hospital
collector serving three APIs. All fourteen are solution-managed; Commission now
uses the existing environment variables and connection references, and its
post-conversion triggered run succeeded with unchanged observations skipped.
The five destination lists are versioned and verified against reusable schemas.
SharePoint lists remain external solution dependencies, with schema/provisioning
source packaged alongside the flows. The source-module installer is delivered;
a fresh destination install and cross-tenant restore are not claimed.
Blocked newsletter/METEOR preparations remain stopped. Missing senders/samples,
API access/signing/licensing and publisher download/interface limitations below
remain genuine blockers. Cross-tenant recovery stays deferred; VUW is not selected.

## Commission channels

| Catalogue key | Channel and official location | Cadence / purpose | Unresolved before future integration |
|---|---|---|---|
| `acsqhc-rss` | [Commission RSS](https://www.safetyandquality.gov.au/rss.xml) | Existing daily review-lead collection | Delivered and solution-managed; successful triggered run and enabled daily schedule verified. Retain official-index reconciliation outside the feed window |
| `acsqhc-nsqhs-news` | [NSQHS Standards News index](https://www.safetyandquality.gov.au/news-and-media/latest-news?keywords=%22NSQHS+Standards+News%22) | Standards, resources, advisories and consultations; frequency unspecified | Subscription selection/status, exact sender, genuine sample, issue identity |
| `acsqhc-radar` | [On the Radar archive](https://www.safetyandquality.gov.au/news-and-media/newsletters/on-the-radar) | Weekly evidence/publication leads | Sender/sample, issue/date extraction and individual publication links |
| `acsqhc-enews` | [Commission eNews index](https://www.safetyandquality.gov.au/news-and-media/latest-news?keywords=eNews) | Quarterly resources and activity | Subscription status, sender/sample and issue identity |
| `acsqhc-person-centred` | [Person-centred care insights directory](https://www.safetyandquality.gov.au/news-and-media/newsletters) | Person-centred care resources; frequency unspecified | Subscription selection/status, sender/sample and issue identity |
| `acsqhc-governance` | [Clinical Governance in Practice](https://www.safetyandquality.gov.au/clinical-topics/clinical-governance/news-and-views) | Clinical governance; publisher says bi-monthly | Confirm interval, subscription selection/status, sender/sample |

The [official newsletter directory](https://www.safetyandquality.gov.au/news-and-media/newsletters)
documents these newsletters and links to subscription options. A subscription form
does not establish delivery to the work mailbox. The latest bounded native checks
did not identify a suitable original Commission newsletter message;
newsletter arrival remains unproved. Public policy-update API: not verified.

## Queensland Health channels

| Catalogue key | Channel and official location | Cadence / purpose | Unresolved before future integration |
|---|---|---|---|
| `qh-qcg` | [Queensland Clinical Guidelines mailing list](https://www.health.qld.gov.au/qcg/contact) | Guideline news and consultations; event-driven | Subscription status, sender/sample, selected guideline families, issue/resource identity |
| `qh-chq-developments` | [CHQ Developments](https://www.childrens.health.qld.gov.au/for-health-professionals/gp-support/sign-up-for-our-gp-newsletter) | Every few months; clinical/referral resources and service updates | Sender/sample, subscription status, separate resource changes from service announcements |
| `qh-cq-pulse` | [CQ Pulse / health-professional page](https://www.cq.health.qld.gov.au/for-health-professionals) | Clinical news, education and services | Reconfirm subscription option and cadence, sender/sample, geographical relevance |
| `qh-hospital-facilities` | [Hospital Performance dataset: Facilities API](https://www.data.qld.gov.au/dataset/hospital-performance) | Public operational/facility context | Exact resource endpoint, schema, facility keys, authentication requirements and rate limits |
| `qh-hospital-metrics` | [Hospital Performance dataset: Current Metrics API](https://www.data.qld.gov.au/dataset/hospital-performance) | Near-real-time operational metrics | Exact endpoint, filters, pagination, facility binding, source timestamps, denominator and missing-data semantics |
| `qh-hospital-busyness` | [Hospital Performance dataset: Busyness Trends API](https://www.data.qld.gov.au/dataset/hospital-performance) | Operational trends | Exact endpoint, period/timezone, facility keys, schema and revision semantics |


Additional Queensland Health channels identified during the bounded source review:

| Catalogue key | Channel / source | Automatable route and unresolved detail |
|---|---|---|
| `qh-safety-spotlight` | Safety Spotlight | Genuine original collected and unchanged replay verified. Publisher links and receipt time retained. Narrow sender-and-subject folder routing verified; arrival trigger enabled. Natural arrival remains unproven. |
| `qh-cio` | CIO newsletter | Genuine original collected and unchanged replay verified; replies excluded. Private sender/subject/link bindings qualified. Dedicated-folder routing verified and arrival trigger enabled; natural arrival remains pending. |
| `qh-health-up-north` | [Health Up North](https://www.cairns-hinterland.health.qld.gov.au/) | Newsletter subscription available; retained invitation is not an issue or proof of subscription. Exact sender/sample and routing unknown. |
| `qh-cairns-public-health` | [Cairns Public Health Unit](https://www.cairns-hinterland.health.qld.gov.au/for-health-professionals/cairns-public-health-unit) | Newsletter subscription route; sender, sample, cadence and existing subscription unknown. |
| `qh-immunisation` | [Queensland Immunisation Program updates](https://www.health.qld.gov.au/asides/clinical-practice-asides-navigation/asides/immunisation-program-updates) | Subscription and issue links; sender, sample, existing delivery and link hosts unknown. |
| `qh-qscript` | [QScript Connect](https://www.health.qld.gov.au/clinical-practice/guidelines-procedures/medicines/qscript/resources-for-health-practitioners) | Newsletter archive identified; current email delivery or simple structured internal source must be verified. No archive scraping. |
| `qh-community-pharmacy` | [Community Pharmacy Pilot newsletters](https://www.health.qld.gov.au/clinical-practice/guidelines-procedures/community-pharmacy-pilots/resources/clinical/newsletters) | Archive identified; delivery method, eligibility and current cadence unknown. Reference-only until a simple automated route is found. |
| `qh-trauma-network` | [Trauma network newsletter, July 2024](https://clinicalexcellence.qld.gov.au/sites/default/files/docs/priority-area/clinical-engagement/networks/Trauma/QTCN%20Newsletter%20July%202024.pdf) | Historical issue only; current subscription/activity unverified. Do not chase static PDFs. |
| `qh-excellence-matters` | [Excellence Matters historical first issue](https://www.health.qld.gov.au/__data/assets/pdf_file/0038/657974/excellence-matters-e01.pdf) | Historical publication, not a verified current channel. Reference-only. |
| `hwq-professional-news` | [Health and Wellbeing Queensland newsletters](https://hw.qld.gov.au/about-us/newsletters/) | Adjacent Queensland statutory agency, not assumed to be Queensland Health. Professional newsletter candidate; sender/sample/subscription unknown. |

Patient-safety notices and medication-safety resources are internal search terms,
not established RSS/API channels. Promote an internal list/library only after an
exact accessible structured source and supported connector operation are verified.
Keep internal and public versions distinct, including source/version provenance.
Do not replace public source authority with an unverified internal copy.

The dataset lists JSON resources and a CC BY 4.0 licence. Exact resource endpoints
and responses have not been qualified here; the dataset landing page presented a
browser verification challenge during the public-source check. These operational
APIs are not policy-update feeds. No Queensland Health policy-update RSS/API was
verified. Do not assume intranet alerts or QHEPS content have a public interface.

## Ahpra and National Board channels

| Catalogue key | Channel and official location | Purpose | Unresolved before future integration |
|---|---|---|---|
| `ahpra-employer-connect` | [Employer connect / employer services](https://www.ahpra.gov.au/Registration/Employer-Services) | Employer regulatory updates and resources | Subscription status, sender/sample, cadence, issue identity |
| `ahpra-report` | [Ahpra Report / news](https://www.ahpra.gov.au/News) | Cross-profession regulatory developments | Current subscription route, sender/sample, cadence |
| `mba-update` | [Medical Board Update](https://www.medicalboard.gov.au/News/Newsletters) | Practitioner obligations and practice guidance | Sender/sample, subscription status, issue identity and linked guidance |
| `national-board-news` | Relevant individual National Board sites | Profession-specific standards, codes and guidance | Select Boards; verify each newsletter/archive separately and assign its own catalogue key; no shared subscription or uniform interface assumed |
| `ahpra-data-exchange` | [External data-exchange services](https://www.ahpra.gov.au/Registration/Employer-Services) | Registration information and related datasets | Eligibility/agreement, exact interface/schema, authentication, cost, permitted uses and refresh limits |

Selected Ahpra pages returned HTTP 403 through the public research tool; indexed
official descriptions support availability, not an authenticated integration.
External data exchange is not a verified public policy-update API. Public RSS and
policy API endpoints remain unverified. Contact addresses are not sender evidence.

## TGA channels

| Catalogue key | Published channel / endpoint | Purpose / remaining detail |
|---|---|---|
| `tga-safety-alerts` | [RSS](https://tga.gov.au/feeds/alert/safety-alerts.xml) | Safety signals |
| `tga-market-actions` | [RSS](https://tga.gov.au/feeds/alert/market-actions.xml) | Recalls and other market actions |
| `tga-shortages` | [RSS](https://tga.gov.au/feeds/alert/medicine-shortage-alerts.xml) | Supply-related leads |
| `tga-guidance` | [RSS](https://tga.gov.au/feeds/guidance.xml) | Guidance changes |
| `tga-safety-updates` | [RSS](https://tga.gov.au/feeds/article/safety-updates.xml) | Safety publications |
| `tga-scheduling-final` | [RSS](https://tga.gov.au/feeds/publication/scheduling-decisions-final.xml) | Final scheduling decisions |
| `tga-scheduling-interim` | [RSS](https://tga.gov.au/feeds/publication/scheduling-decisions-interim.xml) | Interim decisions / consultation leads |
| `tga-consultations` | [RSS](https://tga.gov.au/feeds/consultation.xml) | Proposed changes |
| `tga-all-alerts` | [Aggregate RSS](https://tga.gov.au/feeds/alert.xml) | Alternative to separate alert feeds; overlapping membership requires deduplication |
| `tga-health-professional-email` | [Health Professional Update](https://www.tga.gov.au/news/email-subscriptions) | Clinician news; sender/sample and cadence unresolved |
| `tga-safety-email` | [Safety Information](https://www.tga.gov.au/news/email-subscriptions) | Publisher describes same-day alerts; sender/sample and subscription status unresolved |
| `tga-scheduling-email` | [Scheduling Update](https://www.tga.gov.au/news/email-subscriptions) | Scheduling decisions/consultations; sender/sample unresolved |
| `tga-ausudid` | [Structured download guidance](https://www.tga.gov.au/resources/resources/user-guide/searching-viewing-and-downloading-udi-records-ausudid) | Device identity/history; full and daily/weekly/monthly updates |

The [official RSS directory](https://www.tga.gov.au/news/email-subscriptions/rss-feeds)
publishes these endpoints and additional optional feeds. Each listed RSS feed still
needs an exact native sample, identifier/date mapping and history-window check.
Email subscriptions use Swift Digital; do not infer sender addresses from that
vendor or from TGA contact addresses.

AusUDID still requires exact download URLs/formats, release/version identity,
incremental semantics, record keys and checksum/recovery mapping. Its
[published conceptual model](https://www.tga.gov.au/sites/default/files/2026-08/ausudid-conceptual-model-for-healthcare.pdf)
describes read APIs as possible future development; downloads are not proof of a
current public read API. Access and licensing of any future HTTP runtime remain
unqualified. No premium integration is commissioned by this catalogue.

## Parameter record required for each entry

These are information requirements, not a proposal to add all of them as columns.

| Group | Required values |
|---|---|
| Source | Catalogue key; publisher; channel; title; official landing URL; exact endpoint; jurisdiction; topics/professions; final/consultation/research/operational classification |
| Qualification | Last verification date and source URL; published versus native-tested status; unresolved fields; intended enablement state; last successful collection |
| Access | Public/authenticated status; supported connector/operation; exact connection reference; account/tenant/resource binding; permissions; licensing and terms; secret-store reference only, never credentials in catalogue |
| Selection | Included/excluded topics, professions, products, facilities and indicator IDs; selected subscription lists; backfill boundary |
| Timing | Publisher cadence; collection interval; timezone; source timestamp semantics; acceptable delay; maximum source window and outage tolerance |
| Identity | Native item ID; namespaced source key; GUID/link precedence; missing/oversized-ID handling; issue identity; mapping to existing catalogue identity when established |
| Change/replay | Fingerprint fields and normalization; update/correction/deletion semantics; unchanged replay; cross-feed/email overlap; preservation of earlier observations and human edits |
| Provenance | Original and canonical URLs; publisher link allowlist; issue/publication/version; published/updated/observed times; capture/hash reference if separately collected; feed observation versus publisher edition distinction |
| Completeness/recovery | Pagination/cursor; page bounds; incomplete-response detection; checkpoint ordering; history/backfill source; restart/replay; schema drift and missing-data behavior |
| Destination | Private site/list ID; field mapping; Proposed/Failed state; retention; no automatic applicability/publication/clinical decision |
| Operations | Serial trigger/loop settings; timeout; rate limit; bounded retrieval policy; mutation reconciliation; visible failures; owner alerts off; no outgoing notification actions |
| Rights/privacy | Publisher licence/attribution; redistribution/download restrictions; permitted mailbox metadata; attachment/body retention; private evidence location |

### Channel-specific inputs

| Type | Inputs and exact behavior to qualify |
|---|---|
| RSS | `feedUrl`; RSS connection; `ListFeedItems` schema; item ID/title/link/publication-date mappings; observed change fields; feed history and malformed-item behavior; overlapping feed membership |
| Email | Subscription URL/list and confirmation status; intended mailbox; Outlook connection; actual folder ID; exact sender list; optional List-ID/subject discriminators; genuine sample; message/issue identity; received time; publisher-link extraction including tracking redirects; attachment policy; initial backfill; delivery/routing into the selected folder |
| API | Base URL/version; GET operations and parameter names; schema; scopes/authentication; filters/IDs; pagination/page size; timestamps/timezone; rate limits/Retry-After; errors; null/correction/deletion semantics; conditional retrieval if supported |
| Download | Index and exact URL pattern; format/compression; full versus incremental release; period/version; checksum/ETag if supplied; record/relationship keys; corrections/deletions; complete transfer and reconstruction; retention |

### Existing system binding

Reuse [the current lead schema](../config/source-update-leads.json): `Title`,
`ChannelKey`, `SourceKey`, `Fingerprint`, `ObservedAt`, `SourceLink`,
`ProcessingState`, `ObservationJSON`. Additional provenance can initially be
stored in `ObservationJSON`; introduce columns only for demonstrated query needs.
The current SourceKey limit is 255 characters. A future publisher namespace must
fit it or use a deterministic bounded key retaining the original ID in provenance.

Proposed polling default: daily 07:00 Australia/Brisbane, represented in Power
Automate as `E. Australia Standard Time`. Email uses arrival triggering. These
are future configuration defaults, not activation. Daily review-lead collection
is not an urgent safety-alert delivery service. Cross-tenant recovery stays deferred.

## Reuse and duplication assessment

The source-only [generator](../scripts/ppg_source_update_flows.py) is the preferred
bootstrap template; duplicate its structure rather than copying a live binding.
Its RSS feed, newsletter publisher-link filter, fallback links and failure links
are currently Commission-specific. They are not already general configuration.

| Candidate | Reusable existing structure | Changes needed before an isolated stopped copy could be qualified |
|---|---|---|
| TGA RSS feeds | Commission RSS trigger, serial loop, append-only leads, replay and failure handling | Feed URL, publisher/source namespace, display name, fallback/error links and exact field mapping; qualify each feed's IDs/dates |
| Commission newsletters | Existing normal newsletter collector in generator | Verified sender/folder/subscription and issue/link mapping; the saved stopped live flow currently contains a sender guard and is not a working collector to clone unchanged |
| QCG, CHQ, CQ Pulse, Ahpra/Board and TGA newsletters | Same Outlook arrival and lead-persistence structure | Exact sender/folder and delivery; publisher-specific link allowlist/parser and fallback links; namespaced identities and overlap rules |
| Queensland JSON APIs | Serial schedule, lead schema and failure handling only | New qualified retrieval action/runtime, API schema, parameters/pagination and observation semantics; not a URL-only duplicate |
| Ahpra data exchange | Some downstream persistence concepts | Interface/access agreement unresolved; no qualified API template established |
| AusUDID downloads | Some persistence/recovery concepts | Download discovery, full/incremental parsing, keys and relationships; separate bounded adapter required |

METEOR's stopped preparation shell is not an authenticated collector and should
not be used as evidence that the API/download candidates already work.

For future bootstrapping, preserve the original flow and human-edited records;
create a distinct stopped copy through the existing qualified CLI route, explicitly
bind destination/connections, inspect actual owner-alert subscriptions and verify a
representative collection plus unchanged replay before any authorised activation.
For email, an existing message can establish collection behavior without sending a
test email; it does not by itself prove the future arrival trigger or delivery route.
No duplication or native action is authorised or performed by saving this reference.


## Implementation qualification — 30 October 2026

Reusable generator/profile version 1.1.0 supports the Commission feed, eight TGA
feeds and private bindings for the two already-observed QH newsletter families.
See [collector CLI and delivery state](source-collection-expansion.md). Public
HTTP/XML reads succeeded for all nine RSS endpoints: Commission 10 items; TGA
Safety alerts 50, Market actions 50, Shortages 11, Guidance 50, Safety updates 50,
Final scheduling 50, Interim scheduling 41 and Consultations 50. Every returned
item had a GUID or link. These are availability observations, not native run proof.

Internal SharePoint discovery completed through the renewed same-client Toolkit
session. One structured patient-safety register was qualified: 62 selected notices
collected with stable GUID, Modified and version metadata, unchanged replay proven,
and daily 07:00 Brisbane collection enabled. Site/list bindings remain private.
Internal and public observations remain distinct; no equivalence or authority is
inferred. Exact newsletter searches did not verify an internal equivalent; an exact
committee-library read returned HTTP 500. Unindexed/inaccessible sources remain
unresolved. Eight TGA collectors produced 352 leads and passed unchanged replay;
they are enabled daily. See the delivery report for native and ALM evidence.

All qualified policy/guidance/newsletter observations use **PPG Source Update
Leads**. Hospital metrics and device data require separate PPG staging datasets;
none is created solely to reserve a name. METEOR, QH operational APIs, AusUDID and
Ahpra exchange remain blocked by their specific access/interface/licensing gaps
listed above. No premium workaround, new subscription or outgoing notification.


## Actionable candidate closeout — 30 October 2026

Acceptance now follows the user's explicit direction: one successful triggered
manual run plus exact destination readback and enabled scheduling/arrival.
Natural execution is no longer a completion prerequisite. No test email or
subscription enrolment was performed. Existing channel history above is retained.

| Candidate | Current result | Exact remaining dependency |
|---|---|---|
| Cairns Public Health surveillance updates | Delivered: two original issues identified; one manually collected into PPG Source Update Leads; exact sender/subject routing and arrival trigger enabled | None for bounded collection; attachment extraction and clinical interpretation are not claimed |
| Hospital facilities | Delivered: 40 records captured through standard OneDrive URL download and indexed in PPG Hospital Dataset Captures | Normalised analysis/UI is future work, not collection scope |
| Current hospital metrics | Delivered: 40 records captured, preserving source timestamps, DataStatus and nulls | No interpretation of wait-time denominators or clinical decisions |
| Busyness trends | Delivered: 6,720 records captured with original day/time-band/facility fields | Same bounded capture scope; no inferred timezone or missing-value substitution |
| QCG, CHQ Developments, CQ Pulse, Immunisation Program | Blocked | Bounded exact-subject mailbox reads did not identify a genuine original issue and verified sender; subscription status remains unknown |
| Health Up North | Blocked | Only a subscription invitation was found; it is not an issue or proof of enrolment |
| Commission newsletters, Ahpra Report/Employer Connect, Medical Board Update, listed TGA newsletters | Blocked | No qualifying original publisher newsletter identified in the bounded searches; internal Ahpra correspondence and administrative notifications are excluded |
| Other National Board newsletters | Blocked | Relevant Boards and genuine received issues/senders are not selected/verified |
| QScript, Community Pharmacy Pilot, Trauma, Excellence Matters, Health and Wellbeing Queensland | Reference/candidate only | No verified current simple delivery route plus original newsletter sample; static/historical archives are not scraped |
| METEOR | Blocked; existing preparation stays stopped | Approved API access/credentials, secure HMAC operation and allowed connector route are not established |
| AusUDID | Blocked for automated ingestion | Official full/delta downloads exist; exact stable release/file manifest, incremental contract and simple supported unattended download route remain unqualified. Publisher describes read APIs as possible future development |
| Ahpra data exchange | Blocked | Eligibility/agreement, credentials, documented interface and allowed connector route remain unverified; internal mentions of an API are not access proof |

The Queensland CKAN API works despite resource-page browser challenges. Verified
resource IDs: facilities `ee37a52f-0874-4023-91f5-6a640f4f3712`; metrics
`a5c8bddb-3ff5-442e-8cab-21729ab0390e`; trends
`1cc1494d-1df3-4428-a6b7-16853a347e51`. Requests use
`https://www.data.qld.gov.au/api/3/action/datastore_search?resource_id=RESOURCE_ID&limit=10000`.
The native collector validates success and records.length == total; a larger or
partial result fails visibly rather than silently truncating. The dataset is
published by Queensland Health under CC BY 4.0; retain attribution when reusing it.

These are immutable dataset snapshots, not individual analytical staging rows.
Each run retains a new capture even if source data is unchanged; it does not claim
source revision detection. Files remain in the bound owner's OneDrive and the
separate SharePoint list indexes source URL, observed time, capture path and count.
No operational data is mixed into policy review leads. All JSON fields/nulls are
preserved. Daily collection is 07:00 Brisbane, not a real-time monitoring service.

Five grouped subject searches used the existing Outlook connector. One group hit
mailbox concurrency throttling; a single serial read succeeded. A broader initial
search was inconclusive and is not treated as absence evidence. Private samples,
proofs and mutation receipts remain in `.local/source-candidates-20261030/`.
Both new collectors are now adopted into the existing PPG solution with connection
references and environment-variable bindings. Their flow identities and the existing
eleven solution-aware collectors are preserved. Newsletter manual proof passed;
full hospital retained-snapshot recovery and row readback now pass after the earlier throttled run.
Cross-tenant recovery stays deferred.


Systematic-source boundary: a specific feed, documented API, delivered newsletter,
or supported structured download service is required externally. Internally, use
an exact SharePoint list or controlled library with stable item/file identity,
modified/version fields and standard connector access. Loose file collections,
static pages and unverified copies remain reference-only. The three new hospital
inputs are CKAN API resources; retained JSON files are their captures. The existing
internal patient-safety register remains the qualified SharePoint source; no new
internal equivalent has been asserted from search hits alone.

The URL collector now polls metadata at bounded five-second intervals (maximum
12 attempts/two minutes) before reading; it never retries the upload. Explicit
failure-alert suppression is included in generated definitions and verified natively.

## Hospital row datasets — native refresh and recovery

PPG Hospital Facilities (40), PPG Hospital Current Metrics (40), and PPG Hospital Busyness Trends (6,720) are now populated from the retained successful API capture. All source fields, logical identities and capture links were read back. Lists have versioning, unique SourceKey indexes and facility/day filter indexes; default current/day views are verified. The original 6 capture-index records are preserved. Daily row refresh is implemented and enabled at 07:00 Brisbane. Both new collectors are adopted into the existing solution with environment variables and connection references. The retained-snapshot recovery run succeeded, updating only 860 remaining trend rows. Exact readback verified all 6,800 rows, 54,960 source-field values, stable IDs, annotations and three Synchronised checkpoints. Earlier failures remain preserved. Serial batches, ten-second pacing, stop-on-failure and outer/child Retry-After cooldown handling are deployed; current enabled definitions and final solution export are verified. Source PR82 is merged. No natural-run monitoring or extra newsletter message was required. Publisher/access blockers above remain unchanged, and cross-tenant recovery remains deferred. Reusable source merged in careops-ppg PR79; native receipts stay private.
