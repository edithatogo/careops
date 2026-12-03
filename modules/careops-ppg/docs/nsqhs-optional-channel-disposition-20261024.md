# NSQHS optional source channels — 24 October 2026

The FS-08 channel assessment is complete at the decision scope below. Public
newsletter pages are usable supplementary observations through the existing
on-demand capture/parser route. Keep core acquisition and catalogue integration
in their owning FS/EC tasks. This assessment does not qualify a native adapter,
recurring operation, catalogue update or clinical applicability.

| Channel | Observed evidence and decision |
|---|---|
| Public newsletter archive | Available for on-demand supplementary discovery. The official newsletter listing links a quoted-keyword NSQHS Standards News query. Its returned result set displays three results; all three issue pages were captured and parsed. Preserve issue and linked-resource observations alongside RSS, sitemap and resource-index evidence. |
| Native archive polling | Deferred until the core Standard acquisition route, supplied-data parsing, consumer contract and persistence/replay gates are qualified. Reuse that producer; no second acquisition pipeline or schedule is commissioned. |
| Incoming newsletter email | Deferred: this track has selected no mailbox/folder, subscription or mail connection. Earlier authority to search attachments does not select a routine incoming-newsletter adapter. Public access meets this bounded discovery need without subscription enrolment. |
| Publication/requirement API or JSON feed | Unverified in the inspected official source channels. A CMS or embedded JSON fragment does not establish a supported publication/edition/requirement API, schema or coverage. Select an adapter only after an actual documented endpoint and need are established. |
| CSV/XLSX or full-content XML export | Unverified for the selected normative corpus. The verified RSS and sitemap XML are discovery representations; they do not supply a complete sourced standards hierarchy. Retain the existing original-document and requirement-validation routes. |

## Observed public scope

The [official newsletter listing](https://www.safetyandquality.gov.au/news-and-media/newsletters)
links to the [NSQHS Standards News query](https://www.safetyandquality.gov.au/news-and-media/latest-news?keywords=%22NSQHS%20Standards%20News%22).
The publisher displays `1 - 3 of 3 results` for this query. All three returned
locators were accounted for, retrieved with redirects disabled and checked against
their archive-linked headings:

- [December 2025 issue](https://www.safetyandquality.gov.au/news-and-media/latest-news/nsqhs-standards-news-december-2025).
- [November 2024 issue](https://www.safetyandquality.gov.au/news-and-media/latest-news/nsqhs-standards-news-november-2024).
- [June 2024 issue](https://www.safetyandquality.gov.au/news-and-media/latest-news/nsqhs-standards-news-june-2024).

These are publisher issue labels. Capture times, raw SHA256 values and HTTP version
references remain separate. Three observed search results do not prove complete
newsletter history, the absence of later issues or complete publication coverage.
Linked resources remain discovery observations; these reads create no publication
identities or accepted applicability decisions.

The listing contains literal double quotes in the query href. The HTTP request
percent-encodes those quotes as `%22`; both the publisher-observed locator and the
requested/final URL are retained explicitly. This is recorded transport
serialization, not a silently inferred URL alias.

## Evidence and remaining work

Private evidence is under `.local/nsqhs-optional-channels-20261024/`: listing and
archive raw bytes/receipts, all three issue originals and observations, the scoped
result accounting, and the channel-disposition receipt. Every acquired original
is retained. All reads used the actual repo-local Python 3.15.1 and existing
`parse_resource_index` helper; its unchanged 43-test/source-CI evidence is reused.

The three issue shapes passed actual title/access/link parsing. External and
unsupported locators and interactive controls remain explicit observations; no
source-page subscription, share, email, feedback or modal control was executed.
Original-byte hashes were independently checked against the saved receipts.

FS-08's optional decisions do not close FS-04–07 native acquisition, replay,
source-channel reconciliation or catalogue-consumer acceptance. Routine operation
continues through existing qualified routes; optional native channels can be
reconsidered when their recorded need and prerequisites change. Existing object,
schema and file owners retain their assignments.
