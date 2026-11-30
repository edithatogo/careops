# External standards and policy catalogue

## Outcome and architecture

Extend the workbench with a separate, linked external publication catalogue,
using existing SharePoint Lists, library, standards registers and relationship
routes. Keep external publications distinct from the locally owned PPG catalogue
while exposing both through existing web navigation. This is a dataset extension,
not a new application, site, generic framework or replacement standards model.

Deliver prioritised tranches under [tranche and maintenance design](tranches-and-maintenance.md). Each tranche delivers two independently evidenced milestones:

1. **Metadata and reference resolution:** a useful searchable catalogue, native
   links from local PPGs, explicit unresolved references and measurable coverage.
2. **Selected document acquisition:** preserved, verified source captures for a
   bounded priority cohort, linked to their editions and usable as evidence.

Reuse framework editions, requirement/action records, mappings, crosswalks,
document relationships and source-surveillance identities where they already
represent the same entity. Inspect current native state before choosing exact
schema additions. The recorded NSQHS pilot is starting evidence, not a fresh
inventory or authority for relabelling draft editions as effective requirements.

## Scope and priority

NSQHS is the first priority by explicit user direction on 24 October 2026.
Deliver T1 metadata, required captures and maintenance qualification before
routine expansion to Queensland Health and Ahpra/National Board tranches.

Start with external publications actually referenced in local PPGs, supplemented
by bounded official collections from the Australian Commission on Safety and
Quality in Health Care, Queensland Health, and Ahpra/relevant National Boards.
Record the exact selected collections, dates, inclusion rules and excluded scope
before collection. Follow references to other issuers as visible leads; do not
silently expand this into a comprehensive legislation or literature database.

Prioritise unresolved existing references, governing/dependency candidates,
frequently referenced publications and sources with suspected edition changes.
Record priority reasons; frequency alone must not exclude a rare but important
dependency. Do not infer a clinical risk classification without supporting input.

Treat NSQHS editions, requirements and implementation resources separately.
For Queensland Health, preserve document family, official identifier and stated
applicability; departmental documents and HHS directives are not interchangeable.
For Ahpra material, record the actual National Board/issuer, profession and
shared/adopted scope; the hosting website need not be the issuing authority.

## Required identity and evidence model

Use existing structures where equivalent, with these logical distinctions:

| Entity | Required distinction |
|---|---|
| Issuer/source collection | Issuing body versus hosting body; official index, scope and retrieval method |
| Publication | Stable identity independent of title changes, URL, edition and downloaded filename |
| Edition | Issuer identifier/version and publication/effective/withdrawal dates; replacement lineage |
| Representation/capture | PDF, HTML or other manifestation; acquisition time, source and integrity evidence |
| Reference occurrence | Exact original citation, referring local PPG identity/edition and passage location |
| Resolution/relationship | Match to publication or exact edition, evidence, uncertainty, review state and history |

A reference that identifies a publication but not an edition remains resolved
only at publication level. Do not attach it to the latest edition by default.
One reference can have several ambiguous candidates; multiple occurrences can
resolve to one publication. A shared document adopted by several Boards should
retain shared identity and adoption assertions where evidenced, rather than
being duplicated solely because it appears on several websites.

## Milestone A — metadata catalogue

### Metadata contract and provenance

Capture title, aliases, official identifiers, issuer, hosting body, document type,
jurisdiction, profession/service/population scope, publisher-stated applicability,
edition/version, publication/effective/review/withdrawal dates, source-stated
status, official landing page, document links, language/format where available,
last successful verification and acquisition/access state. Unknown values remain
unknown; distinguish not stated, not yet checked and conflicting assertions.

Retain field-level provenance at least for identifiers, edition, status, dates
and applicability: observed value, official source URL/locator, observation time
and any human correction. Retain conflicting assertions instead of choosing the
most convenient value. Keep publisher claims separate from locally assessed
applicability, obligation strength and acceptance. Review due dates, HTTP headers
and web-page modification times do not prove an edition or policy expiry.

Represent published, draft/consultation, future-effective, superseded and
withdrawn states without collapsing them into one active flag. Preserve source
wording and dates; infer a time-based display only where dates support it and
label the derivation. An HTTP failure, missing index entry or redirect does not
establish withdrawal, replacement or a change in authority.

### Collection, matching and coverage

Prefer official indexes and existing supported acquisition routes. Record each
collection's inclusion rules, pagination/completeness, access restrictions,
retrieval outcome and refresh method. Use respectful bounded batches and cached
unchanged evidence; investigate APIs only when actually available. No new consent,
credential transfer, paid access or anti-access-control workaround is implied.

Metadata-first collection uses landing/index pages and existing retained evidence;
do not make bulk full-document downloads a hidden dependency. When a field is only
inside an uncaptured document, record it as awaiting document inspection.

Match official identifiers and verified aliases first, then examine candidate
titles/publishers. URL similarity and title similarity are retrieval aids, not
identity proof. Preserve the original citation and all match decisions. Validate
redirects against publisher and identity evidence before changing canonical links.
Deduplication must be reversible and retain aliases, citations and prior keys.

Maintain two separate denominators:

- **Collection coverage:** all entries in each dated selected official collection,
  with included, excluded-with-reason, duplicate and inaccessible dispositions.
- **Reference coverage:** all extracted external reference occurrences in the
  recorded local PPG/edition scope, including unresolved and ambiguous references.

Report the upstream local-text extraction gaps separately. A resolved-reference
percentage must not imply that unreadable or unavailable local PPGs were searched.
Freeze dated denominators and account for later additions/removals explicitly.

### Native usability and refresh

Provide web search/filtering by issuer, type, topic, jurisdiction/profession,
edition status and acquisition state. Show links back to referring local PPGs,
original citations, evidence, unknown fields and unresolved matches. Use one
relationship fact for both forward and reverse views. Existing exact-edition
requirements mappings must continue to resolve without remapping or duplication.

Qualify an on-demand refresh that distinguishes metadata corrections, URL moves,
new editions, apparent removals and failed retrieval. Present affected local PPGs
as review leads only; do not automatically change applicability or acceptance.
Retain snapshots and human edits with conditional writes, readback and resumable
checkpoints. Channel evaluation and on-demand ingestion are in scope. Scheduled activation and
notifications remain unstarted and require their own qualified, selected operation;
see the tranche and maintenance design.

## Milestone B — selected document acquisition

After that tranche's metadata delivery, execute its explicitly bounded acquisition
cohort and recorded selection rationale. Do not wait for other tranches' metadata. Prioritise unresolved editions, dependency/governance candidates and
frequent references. Record document availability, access route and any published
reuse/licensing restrictions; preserve restricted metadata when capture is not
permitted. Do not expose restricted captures through broader catalogue access.

Acquire original documents or dated official HTML captures through authorised
routes. Verify final URL, representation, expected title/identifier, content type,
size, timestamp and cryptographic hash; reject login/challenge/error pages posing
as documents. Keep edition identity separate from changed file bytes and file
revision. A silent replacement under the same URL becomes a new observation,
not an overwrite or automatic new substantive edition.

Retain older and newer originals and all capture provenance. Derived text/OCR is
separate, traceable to original bytes and inspected for usability; failed extraction
does not become a successfully reviewed document. Link captures to the existing
evidence library and the qualified publication. Associate an exact edition only
where supported; otherwise retain a null edition and explicit uncertainty with
checked-source provenance. Never create an invented unknown Edition entity.
Use content evidence to resolve
previously missing metadata, retaining earlier assertions and resolution history.

This milestone supplies source evidence to the relationship track. Substantive
interdependency assessment remains there; this track does not duplicate appraisal
or infer clinical applicability from successful acquisition.

### Explicit edition uncertainty — authorised 28 October 2026

N11 may fix and accept a representation cohort with explicitly unknown editions.
For each such target record `EditionKey=null`, `editionResolution=unverified`,
and a specific reason such as no own edition identified in the inspected evidence
or a landing page containing multiple editions. Retain the evidence URLs,
locators, retrieval times and hashes; distinguish an inspected-evidence gap from
an assertion that the publisher never versions its documents. Do not create an
"unknown" Edition record or use a date, URL, ISBN, hash or native file version as
an invented publisher edition. Known edition endpoints must belong to the exact
publication and remain supported by source evidence.

Publication identity and the publisher's relationship to the selected file/page,
representation requirements, rights, authorised route/storage and access
expectations remain mandatory N11 checks. N12 then proves actual bytes, native
readback, operator access and safe replay; N15 proves full eligible recovery,
including null edition associations. Acquisition success does not establish
currency, applicability, obligation or accreditation acceptance.

Later edition evidence must create a provenance-bearing association through the
existing qualified owner with applicable exact-ETag/readback/history protection;
preserve the original capture identity/bytes and earlier uncertainty. Never
silently relabel older captures or infer new editions from changed bytes.

All 81 no-retrieval decisions remain binding and separately accounted. This
amendment changes the acceptable edition-association state; it does not reduce
membership, waive required representations, resolve publication identities,
authorise retrieval of held originals or accept missing acquisition/recovery.

## Acceptance and recovery

### Metadata milestone complete only when

1. Selected source collections and local reference/extraction scope are dated,
   bounded and fully accounted; exclusions, unknowns and upstream gaps are visible.
2. Every in-scope collection entry and reference occurrence has a recorded
   disposition. Every identified publication has a native metadata record;
   unresolved matches remain searchable without invented identities or editions.
3. Records preserve provenance and distinct publication/edition/capture identity.
   Existing NSQHS records, mappings, local PPG identities and pilot links reconcile
   without duplicate entities, changed human decisions or broken references.
4. Full manifests reconcile to native records, counts and links. Representative
   web checks cover ambiguous matches, no edition, future-effective/draft status,
   shared Board documents, many referring PPGs and unavailable documents. State
   the exact operator access context tested.
5. Replay creates no duplicates; changed metadata, URL redirects, removal signals,
   human-edit conflicts and interrupted writes preserve evidence and resume safely.
   Downloaded exports reconstruct metadata, occurrences and relationships in an
   isolated qualified target with matching counts and working references.

Unresolved references are a supported catalogue result, not proof of complete
reference resolution. Report both delivery completeness and unresolved counts.

### Acquisition milestone and full track complete only when

1. The selected cohort and expected representations are fixed and every item is
   accounted. Each required capture is byte-verified, associated with its qualified
   publication, accessible through the qualified operator route and linked to
   retained provenance. An exact edition association is required only where
   supported by evidence; otherwise EditionKey remains null, editionResolution
   remains unverified, and a specific reason and checked-source provenance must
   be retained. Unknown edition does not excuse unresolved publication identity,
   missing rights/access, failed verification or incomplete recovery.
2. No required acquisition remains failed or unperformed. Restricted/unavailable
   items remain explicit gaps; reducing the cohort requires an explicit user scope
   decision and must be reported as reduced scope, not successful acquisition.
3. Repeated acquisition, silent replacement, old/new coexistence, HTML/error-page
   handling and derived-text failures are demonstrated with bounded fixtures plus
   representative real readbacks; restore a downloaded capture/export package into
   an isolated target and verify hashes and metadata associations.
4. Final handoff separately reports metadata coverage, resolution quality, acquired
   content, outstanding wider-corpus gaps, actual access tested and applicability
   decisions. Both milestones and maintenance qualification must be delivered for every
commissioned tranche before setting this track completed. Deferred discovery
backlog is explicitly excluded; no complete external-universe claim is made.

## Constraints and boundaries

Implementation is in progress; the initial native cohort is delivered, while full source, edition, reference and maintenance acceptance remains open. Existing integration,
source, lifecycle, template and native-object writers retain ownership. Full
completion of the companion relationship track is not a prerequisite; exchange
stable identities, reference occurrences, resolutions and evidence incrementally.
Do not create circular track dependencies or make a tranche's metadata delivery wait for its document
acquisition, accepted clinical mappings or an optional AI capability.

Keep real records, exact tenant bindings and detailed receipts in approved private
storage. Reuse the web-only operator workflow and qualified CLI for development.
For any Python work select and verify repo-local Python 3.15 at the newest qualified
patch (currently 3.15.1); apply targeted test/cache guidance. No new runtime or
external service is assumed. If structured reports/Word outputs are later needed,
evaluate the preferred SharePoint structured-document route and actual output
behaviour before a fallback; such outputs are not prerequisites for the catalogue.
No policy publication, email, notifications, permission/licence changes, automatic
clinical decisions or wholesale acquisition of every publisher's content.

## Planning references

Official discovery sources checked during this conversation; refresh them during
implementation rather than treating this plan as a current source snapshot:

- [Queensland Health policy families](https://www.health.qld.gov.au/system-governance/policies-standards)
- [Queensland Health HHS directive index](https://www.health.qld.gov.au/system-governance/policies-standards/health-service-directives)
- [Ahpra registration standards and National Board context](https://www.ahpra.gov.au/Registration/Registration-Standards)
- [NSQHS standards](https://www.safetyandquality.gov.au/national-standards/nsqhs-standards)
- [NSQHS edition development](https://www.safetyandquality.gov.au/national-standards/third-edition-engagement-hub)

## Accreditation consumer contract — 24 October 2026

EC-02 must reconcile the [shared identities and relationships](../ppg_accreditation_evidence_20261024/identity-and-relationships.md)
with existing framework/requirement/capture keys before population. The external
catalogue remains the publication/edition source of truth; accreditation schemes,
cycles and assessments reference it instead of copying documents into another register.

For NSQHS, EC-01/03/07/08/10 use the
[complete-scope source manifest and acceptance denominators](../ppg_accreditation_evidence_20261024/nsqhs-completeness.md).
Required normative publications and applicable advisories/assessment requirements
must all be captured and verified for the selected scope. Supporting resources,
historical editions and drafts are separately accounted for. A chosen pilot cohort
cannot satisfy complete NSQHS source acquisition. AC-04 owns full requirement text,
hierarchy and segment coverage; EC supplies every necessary exact capture/locator.


## Standards-foundation sequence

Use [foundation v3](../ppg_accreditation_evidence_20261024/reusable-foundation.md).
After NSQHS reference acceptance, supply one named Clinical Care Standard cohort to
AC-17–19; PMAQ follows as the third structural example. Reuse EC-01/02/03/07/08/09
per-cohort tasks for manifest, metadata, originals and recovery. Collection type,
source role, statements and indicator publications do not require accreditation
scheme/cycle records. This example-led validation order does not silently reorder
or claim completion of the wider QH/Ahpra external-document backlog.
