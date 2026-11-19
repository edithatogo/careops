# AC-17 METEOR API lineage route — 28 October 2026

> **Scope correction, 29 October:** API-based item lineage is optional follow-on research, not a prerequisite for AC-17. The bounded task compares version-pinned retained current/prior sources and records supported differences and unresolved lineage; no registration, additional signatory or authoritative disposition is required. Its completion does not establish full-source lineage or change the false source-completeness claim. The route and prerequisites below describe the historical API investigation only. See the [current plan](../conductor/tracks/ppg_accreditation_evidence_20261024/plan.md).

This is a dated evidence review; observations describe the recorded checkpoint and do not establish current native state or full-track acceptance.

## Finding

The public page, print, and export audit still establishes no item-level link
between the selected current and historical Stroke indicator identities. The
absence of those links in rendered HTML is not a source-completeness result.

AIHW's METEOR API documentation describes relationship links in API responses,
including `supersedes [metadata type]` and `superseded by [metadata type]`.
Those relations are the relevant next source for resolving item lineage. The
API is read-only and supports following related-item links through HATEOAS.
See the [METEOR API User Guide](https://meteor.aihw.gov.au/content/811642),
especially its HATEOAS relationship examples and relation descriptions.

## Qualification boundary

AIHW states that API use requires a METEOR account, API registration, and a
subscription. The API terms specify that registration must be completed by a
natural person and AIHW may grant or refuse access at its discretion. Requests
also require API credentials and an authenticated request signature. Public
documentation can be read without registration; item data retrieved by the API
is subject to the account's access permissions. See the [METEOR API
Getting Started guide](https://meteor.aihw.gov.au/content/811643), [API
subscription page](https://meteor.aihw.gov.au/MyApiSubscriptions), and [API
terms](https://meteor.aihw.gov.au/content/811652).

No account was created, no registration was submitted, no credentials were
requested or stored, and no API request was made. The user's existing internal
browser session for Microsoft 365 does not establish a METEOR API identity or
subscription.

## Next evidence required

Once an authorized human provides access through an approved METEOR API account,
read the exact current and historical indicator IDs and follow their returned
relationship links. Preserve each response's identity, retrieval time, status,
and relevant relationship fields; independently reconcile against the captured
public pages and retained source bytes. Do not infer item succession from shared
codes or set-level relations. Until those API reads are available, item-level
history and source completeness remain unresolved.

## Outcome

This is a source-route qualification only. It changes no native catalogue rows,
captures, schema, permissions, or indicator bindings. `sourceCompletenessClaim`
remains false and native population remains ineligible.

## Public advanced-export check — 28 October 2026

To test the no-account alternative, the public item pages for current indicator
817898 and historical indicator 719046 were each exported from METEOR's
Advanced options with “Show more” and “Include timestamps” selected. The
hash-preserved Word exports contain the identifying, collection, representation,
accountability and source-reference fields, plus each item's Indicator Set
relationship. Neither export exposes an item-level predecessor/successor,
revision-history or timestamp field. This confirms that the public export does
not resolve the item-history question for this representative current/historical
pair; it does not establish what an approved API account may return. The API
route still requires account registration, approval and subscription per the
[official METEOR API guide](https://meteor.aihw.gov.au/content/811642). No
account or API request was created. Private mode-0600 audit receipt:
`.local/accreditation-stroke-acquisition-20261026/public-meteor-advanced-exports/advanced-export-lineage-audit-20261028.json`
(SHA-256 `8b09bbc150c8351d8b15fe30aebc211bdbb3d3077437d674fb95963e68b6e213`).
