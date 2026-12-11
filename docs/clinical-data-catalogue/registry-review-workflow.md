# Clinical registry review workflow

The clinical registry portfolio uses a minor review every year and a major review
every three years. A major review includes the minor questions, but a separate
minor completion is recorded only when explicitly completed. Required registry
reporting dates and urgent clinical escalation remain independent of this cycle.

## Records and dates

The existing participation register remains the authority for each registry-site
relationship. The proposed [typed SharePoint descriptor](../../portfolio/clinical-registry/review.sharepoint.v1.json)
adds two separate Lists: review requests and registry-site review history. A
request can cover several sites in one verified area and exact contact set. A
history event identifies its participation, request when applicable, minor or
major review, response state, actual response and completion dates, reviewer,
source, report status and link, and any nominated contacts. Records and links
belong in the authorised site, not in the source repository.

Dates use the organisation's Brisbane calendar. Missing dates stay blank. A
response, a planned date or a request does not by itself establish completion.
`no_response` is allowed only after an explicit response deadline; `unknown`
means unknown, not no report or no participation. Report status is `unknown`,
`available` with an explicit link, or `none_available` when explicitly stated.
Use links to reports under their existing permissions; do not copy patient data
or grant access through a nomination.

The request and event keys are separately unique. Local planning treats a
identical event replay as a no-op and a changed event or changed request
with the same key as a hold. SharePoint uniqueness prevents duplicate keys but
does not itself prove cross-list transactions, immutable history, authorised
access, a safe retry or a native flow outcome. The Lists do not themselves
enforce the local rules linking response, completion and report states. Keep
list versioning and qualify each behavior separately before operational use.

## Local preparation

`portfolio-scripts/registry_review_history.py` validates fictional events,
derives latest minor and major completion dates independently, and creates a
manual grouped-request plan. The existing preview keeps unresolved area,
contact and date exceptions explicit. The helper has no SharePoint, email or
network action; its output is not a native flow or a delivered request.

Generate the proposed Lists with the existing offline compiler using the
`careops-registry-review` adapter. Its typed manifest includes date-only fields,
choice constraints, replay keys and review views. Generated Site Scripts and
the field dictionary are source artifacts, not proof that SharePoint accepted
the schema. A separate private receipt records the selected pilot's native
List readback and fictional storage tests. Do not apply the older participation
manifest over the live pilot.

Before native use, verify actual List and field identities, indexes, choices,
date/time conversion, versioning, permissions, form access, repeat submission,
partial failure and restore using fictional records. The standard-connector
flow must be validated against the exact connection, saved and read back, and
run in an isolated scope. Keep email and recurrence disabled until separately
authorised; no review or notification is sent by this source contract.
