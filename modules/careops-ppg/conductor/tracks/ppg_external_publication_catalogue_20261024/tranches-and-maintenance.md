# Prioritised tranches and update-channel maintenance

User direction, 24 October 2026: organise the substantial external corpus by
priority and tranche, completing metadata and document acquisition within a
tranche. Evaluate RSS, APIs and newsletters for ongoing maintenance. This
supersedes any interpretation of the original plan requiring all-source metadata
completion before the first documents can be saved. This is planning, not native
implementation, subscription enrolment or activation of a recurring job.

## Delivery and priorities

Maintain one external publication catalogue; tranche membership is a delivery
attribute, not a separate dataset or duplicate publication. A publication can be
discovered from several collections but has one canonical identity and an explicit
delivery owner. Track metadata, reference resolution, captures, verification and
maintenance separately. Priority can change without rewriting earlier history.

Use a small discovery pass to establish collections and rough volume, then finish
the first useful tranche end to end. Keep related policy, implementation standards
and essential supporting documents together where practical. Split large families
into bounded subtranches with exact membership; do not select an arbitrary first
page or silently omit hard-to-retrieve documents.

| Order | Initial recommended tranche family | Selection reason |
|---|---|---|
| T1 | NSQHS standards editions, advisories and essential supporting resources | User-selected highest priority; reuse the existing framework/action records and complete missing source associations/captures |
| T2 | Queensland Health HHS directives and linked implementation documents, starting with those referenced by local PPGs or supporting recorded governance/dependency candidates | Direct relevance to the local workbench and a structured official index |
| T3 | Other relevant Queensland Health collections: HHS-scoped policies, CSCF, Chief Psychiatrist material, clinical guidelines; ICT, HR and other families where supported by scope or references | Broaden by documented service/profession relevance rather than treating all departmental documents as local obligations |
| T4 | Relevant Ahpra/National Board standards, codes and guidelines | Resolve actual issuing Board, shared adoption, profession and local references |
| Backlog | Other issuers and peripheral resources discovered through references or governance hubs | Keep visible without unbounded collection or an implied comprehensive-universe commitment |

NSQHS is the explicit first priority by user direction on 24 October 2026.
Complete its first useful tranche before routine expansion to other issuers.
A genuine urgent exception may be recorded and handled without silently changing
the default priority. Promote an item from
any family for an evidenced imminent effective date, recorded critical dependency,
unresolved reference blocking current work, or an actual urgent source notice.
Retain the evidence and reason. Use relevance and dependency importance first,
then breadth of local use and uncertainty; use effort/accessibility to choose
among comparable items, not to exclude difficult high-priority material.

Before each tranche begins, record: stable tranche ID/revision, exact publication
or collection scope, local-reference denominator, priority/reasons, target editions
and representations, dependencies, owner, exclusions, access gaps, and acceptance
criteria. Freeze commissioned membership and account for later additions. Wider
discovery is backlog, not work completed by the first tranche. The inventory may
justify reordering or splitting tranches without another planning ceremony;
removing required captures to claim completion remains a user scope decision.

For every tranche execute: metadata -> resolve references -> capture required
originals -> verify native records/links/bytes -> qualify maintenance and recovery
-> report coverage and close. A blocked capture holds that tranche's completeness,
not safe work on independent eligible items. Preserve the repo's existing WIP limits.
Existing qualified NSQHS captures are reused after identity/hash checks, not
downloaded or recreated solely to fill a new tranche.

## Supplied Queensland Health sources and discovery boundaries

The supplied pages have different roles:

- [HHS directives](https://www.health.qld.gov.au/system-governance/policies-standards/health-service-directives): a concrete collection with document type, identifier, applicability and topic; suitable for the second tranche's baseline.
- [Policies and standards](https://www.health.qld.gov.au/system-governance/policies-standards): collection directory for policy families; classify and select its branches.
- [Health system and governance](https://www.health.qld.gov.au/system-governance): wider discovery hub. Its navigation is not a commission to ingest procurement, performance and every other linked resource.
- [Department of Health policy index](https://www.health.qld.gov.au/system-governance/policies-standards/doh-policy): shows 338 entries in the public page observed on 24 October 2026, with scope/type/identifier columns. This is a discovery observation, not a verified imported denominator; inspect all pages and current counts at execution.

## Channel findings as of 24 October 2026

| Source/channel | Evidence and current qualification | Recommended role |
|---|---|---|
| QH official collection/index pages | Supplied pages and departmental policy table inspected through public web reads; no policy-catalogue RSS endpoint or documented API verified in this bounded search | Baseline inventory and authoritative reconciliation fallback |
| QH newsroom newsletter | [Official newsletter page](https://www.health.qld.gov.au/newsroom/newsletter) exists; policy coverage and usable ingestion not verified | Optional discovery lead only; do not assume it reports every policy change |
| Commission newsletters | [Official newsletter page](https://www.safetyandquality.gov.au/news-and-media/newsletters) identifies NSQHS Standards News for standards/resources/advisories/consultations, plus broader eNews and On the Radar | Prefer targeted NSQHS news for leads; broad literature newsletters have a different scope |
| Ahpra Employer Connect | [Official archive](https://www.ahpra.gov.au/News/Employer-connect-newsletter) describes employer-relevant Ahpra/National Board news, practitioner standards and resources | Candidate targeted signal; inspect relevant Board archives separately |
| RSS/Atom or publication API | No exact policy-catalogue endpoint qualified for these selected source families | Discover and test when available; absence from this search does not prove none exists |

An API elsewhere on a publisher's site is not evidence of a policy API. For
example, the QH [API access page](https://www.health.qld.gov.au/system-governance/licences/request-access-to-api)
concerns smoking-product supplier licences, not the policy catalogue. Do not
create an application, seek access or infer policy coverage from that endpoint.

## Maintenance design

Use two complementary mechanisms:

1. **Signals:** supported API changes, RSS/Atom items, official news archives or
   authorised incoming newsletters identify candidates promptly.
2. **Reconciliation:** periodically compare the complete selected official indexes
   and relevant publication endpoints to detect silent changes and missed signals.

Prefer a documented structured API if it covers the needed publications, versions
and change semantics. Otherwise use a verified RSS/Atom feed where available.
Neither replaces full reconciliation unless completeness, deletion behaviour and
history are actually established. Official web indexes remain the supported
fallback; a site-internal search interface is not automatically a supported API.

For each channel record endpoint, owner, coverage/exclusions, access requirements,
format/schema, pagination/cursor, retention window, conditional-request support,
last attempted and successful checks, last item, proposed cadence, checkpoint,
failure/staleness state, fallback and tested evidence. A quiet feed is not proof
that monitoring works or that nothing changed. Preserve complete-page accounting;
do not advance checkpoints after partial or failed retrieval.

Proposed operational defaults, to qualify with actual source limits and needs:
check high-priority source indexes weekly and other selected collections monthly;
inspect available feeds/news signals more frequently where useful; perform a full
selected-collection reconciliation at least monthly. An explicit future-effective
date or urgent notice can trigger an earlier check. These are configuration
proposals, not active schedules or guaranteed detection times. Start on demand.

Normalise each event with original source, observed/published dates, event ID/hash,
publication candidates and retrieved evidence. Deduplicate across API/feed/email/
index signals while retaining all provenance. Distinguish new publication, changed
metadata, new edition, changed bytes, URL move, future-effective notice, withdrawal
claim and transient retrieval failure. Verify against the authoritative publication
page/content before updating facts; ambiguous identity or conflicting assertions
remain held. Never turn a newsletter into automatic clinical applicability.

For email, prefer public newsletter archives initially. A later incoming-mail
route must identify the user's selected mailbox/folder, exact read permission,
retention and sender/channel scope. Verify linked official evidence; sender text
alone is not authority. Retain minimal message provenance without copying unrelated
mail or personal data. Subscription enrolment/disclosure of an address is a
separate user-selected action. No outbound email, forwarding, auto-replies, mail
connection or new permission is authorised by considering newsletters here.

Reuse existing surveillance and review-lead mechanisms; do not add a second
notification system. Store affected PPG candidates for review. Test repeated and
out-of-order signals, truncated feeds, missed intervals, outages, parser changes,
same-URL replacements and unchanged replay. Only the verified record/capture
update advances its checkpoint. Recovery retains earlier baselines and human edits.

## Tranche and track acceptance

Each tranche reports its own denominators and completion for metadata, resolution,
required captures and maintenance. Discovery completeness, reference-resolution
quality, current-source verification and clinical applicability remain separate.
Maintenance qualification needs actual on-demand ingestion/reconciliation evidence
and failure/replay checks, not merely a subscription or working endpoint.

The whole track completes when every commissioned tranche passes both original
milestones plus maintenance qualification. Deferred source families remain named
backlog. Record the commissioned tranche manifest and any scope changes in the
existing track/private evidence, without creating a new programme or framework.
