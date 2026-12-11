# local health service clinical registries register

Specification v0.1 — 6 November 2026, Brisbane. Type: feature. Status: approved by the user on 6 November 2026 ("Approve"); implementation and native registration are not complete.

## Outcome and scope

Provide one service-wide register through which a user can discover a clinical registry, understand the local service's involvement, identify accountable roles, and follow its applicable requirements to versioned evidence, findings and improvement actions. Include locally operated registries and local health service participation in external registries, with multiple services/sites and participation periods represented separately.

This is a register of registries and their assurance evidence. Patient-level registry databases remain in their authorised systems. A clinical registry is not automatically a clinical quality registry (CQR), research study, trial registration or publication. Record classification and its evidence, including Unknown, rather than excluding uncertain candidates or assigning CQR status from a name.

## Confirmed direction

The user selected service-wide coverage on 6 November, requested examination of local and GitHub CareOps, PPG, research and Clinical Hub repositories and implemented Microsoft surfaces, and directed preparation of this specification. The Commission source belongs in the existing external standards/publication register. Its requirements and evidence must map to this register initiative. This instruction does not approve a clinical registry's operation, data sharing, evidence sufficiency or compliance.

## Canonical integration design

Reuse the existing PPG external-publication and accreditation contracts. Do not introduce a competing standards catalogue, evidence graph, meeting register or research bibliography.

| Concern | Authoritative producer and integration |
| --- | --- |
| Portfolio architecture | CareOps: independently owned capabilities, versioned contracts and organisation-specific deployment profiles; the parent repository is a source control plane, not an operational database. |
| External standard | Existing PPG External Publications catalogue owns PublicationKey, EditionKey and CaptureKey; original bytes and acquisition receipts stay in the established evidence library/private archive. |
| Requirements and assessments | Existing framework/requirement and accreditation capability owns FrameworkKey, RequirementKey, ReviewContextKey, ScopeKey, EvidenceVersionKey, MappingKey and AssessmentKey. Reuse its guidance, responsibility, request, narrative, improvement and decision records as needed. |
| Registry identity and participation | This feature owns RegistryKey and ParticipationKey, with explicit stable links into existing standards/evidence contexts. These entities are new domain records, not PPG documents. |
| Research | RIMS retains publication, research-activity, grant and researcher identities. Explicit reviewed relationships may link a registry to these records; trial IDs and publication mentions are discovery leads, not registry identity or permission. |
| Meetings and decisions | Clinical Hub retains forum/occurrence, paper, minute and action identities. Link to its actual reviewed records; do not reproduce minutes or treat an agenda entry as a decision. Preserve any separate formal decision authority. |
| Presentation | Existing SharePoint Lists/library and workspace navigation, surfaced through Teams where useful. Teams is an access surface, not another data store or an automatic access grant. |
| Automation | Reuse the qualified Power Platform environment, solution and connection pattern only for selected operations. A SharePoint artefact is not automatically a solution component. No new Dataverse, custom app or recurring schedule is required for the first result. |

Current GitHub inspection found maintained reusable PPG and Clinical Hub source under `edithatogo/careops`, at `modules/careops-ppg` and `modules/clinical-hub-core`. The older PPG repository is archived; its private operational checkout still retains deployment evidence and bindings. RIMS reusable source is available at `edithatogo/careops-rims`; the private research-publications workspace retains operational continuity. Resolve exact current commits and module ownership at implementation, without moving private state or editing archived repositories as a new source-development lane.

This planning worktree is an isolated draft packet based on the existing private PPG context. It is not the new canonical implementation repository or a publication destination. Shared checkout and native owners retain their existing scopes.

## Source and external standards onboarding

The primary source is the ACSQHC *Australian Framework for National Clinical Quality Registries 2024*, August 2024, ISBN 978-1-922880-87-1. The downloaded original contains the Quality Standard for CQRs on printed page 19, substantive guidance on pages 20–40, and consolidated self-assessment checklists on pages 57–60. Retain both PDF and printed-page locators, verified against the original; extraction alone is not visual verification of every table or diagram.

1. Inspect existing catalogue records by publisher, title, edition, URL and byte hash before proposing any new identity. Reuse exact matches; retain conflicting or unresolved candidates.
2. Catalogue the publication, August 2024 edition and retained original capture using the existing EC schema and framework join. Publication date, observation time, publisher edition and native file version remain distinct.
3. Retain the original file create-only, its SHA-256, provenance, MIME type, file size, source/resource URLs, acquisition date, rights and native file/version reference. Download and hash-check the stored object before declaring native capture complete.
4. Catalogue Attachment 1, Logical Design and Infrastructure, and Attachment 2, Security Compliance, as separately versioned supporting sources linked to the framework. Their acquisition, edition and relevant technical coverage must be verified; do not infer their contents from the framework's summary. Fact sheets are supporting guidance, not substitute requirements.
5. Create or reuse the framework edition and its source-bound requirement hierarchy. Preserve publisher codes where present; give unnumbered nodes stable local keys without inventing official clause numbers. Record principle, standard component, checklist item, qualifier and supporting guidance as distinct node kinds.
6. Reconcile all in-scope substantive sections and Appendix C, including unnumbered qualifiers and references to the two attachments. A checklist inventory alone is not full requirement coverage. Keep an explicit denominator and unresolved coverage ledger.
7. Associate the requirements with this initiative's review context and subsequently each registry/participation scope. Record proposed mappings with rationale, exact locators and evidence versions; do not auto-accept them.

The source states that the Quality Standard is voluntary. Record this separately from mandatory legislation, policy, contract or participation conditions. Store obligation basis, actor, applicability, rationale and decision evidence. Do not apply an NSQHS accreditation rating vocabulary, compulsory cycle or award to CQRs by default. Applicable legal and local-policy sources require their own source-qualified records; no legal conclusion is supplied by this specification.

Keep the Commission's copyright and CC BY-NC-ND 4.0 notice with its unchanged original. Project code licensing does not relicense external standards. Store detailed source material and operational evidence outside Git.

## Registry and participation records

Registry records must support:

- Persistent RegistryKey; name and former names; classification with evidence; purpose, clinical domain, intended outcomes and population/cohort definition; local/external operator; official external identifier/URL and national-register link if evidenced.
- Operator and governing body; responsible local health service service and accountable role; data owner/custodian and operational contact references; appointment/acceptance evidence and effective dates. Proposed and accepted responsibility remain distinct; no person is assigned by generation.
- Operating status, start/end dates, source and verification date; funding/resource arrangement and known sustainability risk; source and human correction provenance. Unknown dates/status stay unknown, and source absence never retires a registry.
- Platform/system reference, data dictionary/version, measure definitions and reporting purpose; links to privacy/security, ethics/governance and participant-information/consent evidence, including reasoned not-applicable findings.

Participation records have their own ParticipationKey and link RegistryKey to a local health service site/service, participation role, cohort, period, local lead/custodian, agreement/version, submitted data scope and reporting arrangements. One registry may have many participations. A local participation approval does not approve the external operator, and an external operator's assurance does not establish local health service local compliance.

Names, row positions, URLs and platform item IDs are not permanent business identity. Maintain source-qualified aliases and reviewed merge/split history. Retain closed/inactive records and prior participation periods without deletion.

## Requirements, evidence and findings

Each assessment joins an exact requirement version to an explicit registry or participation scope, review context and observation period. It records applicability, accountable actor, finding, rationale, assessor/date, evidence references, unresolved limitations, next action and review trigger/date. Unknown/Not assessed, partially supported and reasoned not-applicable states remain available. Evidence sufficiency is an explicit human finding, not a count of attachments.

| Framework area | Initial evidence expectations to configure and source-check |
| --- | --- |
| Governance | Purpose, governing arrangements, delegated roles, stakeholder/consumer participation, complaints and accountability records. |
| Data and quality systems | Owner/custodian roles, data dictionary, cohort/case ascertainment, completeness/accuracy validation, participant information, consent or other approved basis, minimisation and retention evidence. |
| Feedback and reporting | Exact report/period, denominator, clinical interpretation, authorised recipients, local review and resulting action records. |
| Outlier management | Approved policy version, measure/target definitions, risk and reliability adjustment, detection/escalation process and documented response. |
| Infrastructure and security | Attachment-specific architecture, access, hosting, transfer, logging and recovery evidence, limited to demonstrated applicability and actual approved systems. |

These are proposed evidence categories, not a completed checklist or a finding about any real registry. The implementation must bind them to the exact source passages and distinguish operator evidence from local participation evidence.

Evidence catalogue entries reuse EvidenceKey/EvidenceVersionKey and record source system/key, exact version/hash or stable protected reference, document kind, provenance, observation/reporting period, custodian, capture method/time, access classification, current/superseded state and relevant retention basis. One evidence version may support several requirements through separate mappings and rationales. Evidence held in an authoritative restricted system may be referenced without copying its contents or exposing a sensitive title.

Keep project delivery evidence separate from registry operational evidence. This initiative's source capture, design decisions, schema/readback, representative tests, recovery and user review must be catalogued against its own context; they cannot establish that an operational registry meets the Quality Standard.

Evidence changes create review leads for affected assessments. They never overwrite prior findings, narratives or decisions. Frozen review snapshots retain their exact source/evidence versions. Missing, inaccessible, expired and not-requested evidence remain distinguishable. Link follow-up to the existing request/improvement/action capability only when needed; retain the original owner and decision record.

## Microsoft implementation and user experience

Start with native Lists/forms/views and the existing evidence library. The logical model contains Registry and Participation entities; inspect the actual site and existing registers before deciding whether each requires a new list. Reuse the existing requirement/evidence/assessment lists and inspect their current native fields before proposing any additive adapter or schema change. Do not overload DocumentUID to represent a registry.

Users must be able to browse all registries, locally operated registries, external participations, records needing ownership/evidence, and due reviews. A record must provide direct navigation to participations, the exact standard/requirements, evidence, recorded findings and linked actions/decisions. Counts distinguish registry, participation, applicable requirement, assessed requirement and open evidence request denominators.

Add a navigation link within the existing Clinical Leadership/PPG workspace rather than creating another portal or Team. Verify the selected owner's actual access; wider-audience testing remains optional roadmap work. private-channel membership does not establish access to parent-site content. No tab, sharing or permission change is implied by the specification.

Evaluate maintained SharePoint structured document generation first if an editable assessment pack/report is selected. Keep selection and decisions in authoritative records, preserve human edits/source/template versions, and verify actual generated content. If the selected route lacks a required capability, retain the simplest supported fallback and record the exact limitation. A report generator is not a prerequisite to the usable register.

Power Automate additions are manual/on-demand first and only where they remove a demonstrated step. Preserve existing schedules, disabled states, connection references and trigger identities. No automatic emails, external submissions or clinical decisions. Use configured uniqueness and conditional writes, explicit idempotency keys, no mutation retry, exact readback and reconciliation of uncertain outcomes. Do not bypass the current external-catalogue mutation hold through a different client.

## Observed implementation baseline and limits

The companion discovery record separates repository design, dated native receipts and fresh UI observations. Fresh 6 November internal-browser reads rendered the PPG Start Here/Guides pages and Framework Editions list with NSQHS, Stroke and AMC records. The workspace's rendered status information is stale, so it cannot establish current automation health. A live external-catalogue inspection is recorded separately and does not yet establish CQR registration or absence.

The retained 30 October PPG terminal receipt records solution PPGProductInstall20261030 v1.0.0.0, 32 workflows stopped after isolated qualification and an exported package. Existing same-site standards/evidence and selected recovery were qualified at their dated scopes. Neither proves a new registry feature or production activation. Clinical Hub's retained meeting solution export contains eight meeting workflows; separate correspondence/Planner admission was blocked for its exact environment/operation. RIMS has existing publication/activity schemas and native evidence, not a clinical registries register. Do not duplicate or re-run their owners' operations to reconcile this feature.

## Acceptance criteria

- AC1: Demonstrate one locally operated fictional registry and one fictional external registry with two local health service participations; distinct stable keys, no duplicate registry from multiple sites, and separate operator/local responsibilities.
- AC2: Original framework and selected supporting sources resolve through existing publication/edition/capture records and verified retained bytes. No duplicate standard identity; source rights and exact page/version provenance are preserved.
- AC3: Every selected in-scope requirement has a source locator and coverage disposition; requirements, local interpretations and proposed evidence expectations remain distinct. A published voluntary standard is not labelled mandatory solely because it is published.
- AC4: From a registry/participation record, follow an exact requirement to a versioned evidence item, scoped human finding and next action; reverse navigation returns to the correct context. Unknown, restricted, missing and not-applicable cases display accurately.
- AC5: Demonstrate shared evidence with two distinct rationales, a later evidence version requiring review, and an earlier frozen assessment that remains unchanged. External operator evidence cannot silently satisfy a local participation requirement.
- AC6: Verify actual saved records, keys, references and the selected owner's access in the selected Microsoft workspace. Preserve pre-existing rows, edits, histories, permissions, schedules and native owners. Source checks alone do not pass this criterion.
- AC7: Repeating unchanged import/setup produces no duplicate records or files. A conflicting edit stops the affected write. A bounded export/restore into an isolated namespace reproduces the selected records, links and evidence hashes without overwriting originals.
- AC8: Catalogue this initiative's own delivery evidence and link the source standard to its review context. Technical completion, user usability review, source applicability and operational assurance have separate statuses.

On 15 November the user accepted N07 closure for owner-only technical use and deferred restricted-user testing. The subsequent CQR-specific fictional AC5 example verified two scope-specific proposed mappings, a later capture and two on-demand review leads while preserving the earlier assessments. This technical example does not establish wider access, automatic monitoring or a clinical decision.

## Out of scope and remaining decisions

No patient-level data ingestion, new clinical registry database, research participant recruitment, ethics decision, legal determination, sharing change, consent/licence purchase, new tenant/site/Team, external submission, notification schedule or automatic compliance scoring. No mandatory CareOps-wide runtime or new generic graph service.

Implementation must resolve the exact existing native binding, compatible registry/participation fields, inherited access fit and source capture/onboarding route. Actual named owners, inventories of real registries, legal/ethics applicability, evidence sufficiency and clinical acceptance remain operational work. No additional planning interview or blanket approval stage is required to discover those technical bindings.
