# Specification

## Scope and architecture

Standard DocuSign and Outlook connectors feed a common reconciliation pathway.
SharePoint Lists own canonical envelope records, append-only observations and
run/checkpoint manifests; use existing template/approval lists where equivalent.
The completed register is a view, not a second store. Email-only claims are
provisional. Separate envelope completion, individual signing, delegated approval
and records filing. Use versioned document libraries with signed bytes and
certificates unchanged and links to approved records systems. Retain JSON/CSV
recovery exports, optional XLSX, and independent backup where approved; optional
Dataverse replica is read-only to consumers and separately qualified. Preserve
existing manual, native and standard routes with premium absent.

Account/envelope identity must refer to the actual originating account; keep
recipient-account observations distinct. Deduplicate provider events, source
messages and document bytes separately. Conflicting or ambiguous matches require
review; no automatic merge of distinct envelope IDs, inferred governance approval,
followed email links, or regression to stale lifecycle status. Record event and
observation time, evidence provenance, source scope, status, coverage and errors.
Incomplete, inaccessible or purged source coverage is unknown, not zero.

## Existing code and ownership

Reuse Outlook backfill, imported-source review, idempotency/correction queue,
template catalogue, Planner, Process OCEL and SharePoint bootstrap where verified.
Existing #171/#172/#250 own generic mailbox acquisition and coverage; #173/#174
own process discovery/operational validation. The frontier source and solution
quality gate received through integration waves #381/#383; the existing
frontier/PAC owners retain shared harness/ALM authority. Source receipt is not
native or operational acceptance. Do not change current flows or records owners.
Historic backfill is a Dataverse-dependent blueprint, not proven native pagination;
its undocumented continuation/select inputs, folder-scoped duplicate identity,
placeholder-only evidence checks and API/HTML-only source schema need qualification
or versioned remediation. Retain older full-mailbox scope and contracts until
compatible replacement; no duplicated crawler or parallel generic harness.

## Assurance

Use existing qualified schema validators, Hypothesis and targeted tests. Compare
maintained dependencies/native features with custom code before implementation.
Evaluate PnP PowerShell or CLI M365 for administration (one qualified client per
job), official DocuSign/Graph SDKs for optional APIs, pyHanko for PDF signatures,
PM4Py for OCEL subject to AGPL/rights review, and offline Docling/record linkage
only if a measured need exists. Keep exact locks and isolated canaries.

Use certified Microsoft connector Swagger/properties/transformation sources and
DocuSign REST/JSON SIM schemas as distinct pinned references; check used operations
and drift. Compare native demo outcomes to an independent reducer on the same
synthetic corpus; prove replay, order, concurrency, partial failure, quota,
permissions, restoration and premium absence. Never infer installed behavior from
upstream source or static WDL checks. Source, test execution, native qualification
and operational acceptance are distinct. No raw content or private bindings in Git.
No outbound email, signing request, void, template mutation, production deployment
or live source access without applicable explicit scope and approval.

## Upstream references

- [Certified connector source](https://github.com/microsoft/PowerPlatformConnectors/tree/dev/certified-connectors/DocuSign)
- [DocuSign standard connector](https://learn.microsoft.com/en-us/connectors/docusign/)
- [Demo connector](https://learn.microsoft.com/en-us/connectors/docusigndemo/)
- [OpenAPI specifications](https://github.com/docusign/OpenAPI-Specifications)
- [JSON SIM](https://developers.docusign.com/platform/webhooks/connect/json-sim-event-model/)
- [Recipient Connect](https://developers.docusign.com/platform/webhooks/connect/recipient-connect)
- [Resource limits](https://developers.docusign.com/platform/resource-limits)
- [Connect dashboard](https://developers.docusign.com/platform/webhooks/connect/connect-dashboard)
- [Outlook connector](https://learn.microsoft.com/en-us/connectors/office365/)
- [SharePoint connector](https://learn.microsoft.com/en-us/connectors/sharepointonline/)

These are reference locations, not immutable qualified pins. Acquire and verify
exact revisions and licence terms in DS-H01 before using them as test inputs.
