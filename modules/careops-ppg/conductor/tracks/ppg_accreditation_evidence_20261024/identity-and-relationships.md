# Shared identity and relationship contract — proposed v1

Design contract, not deployed schema. The [v3 foundation contract](reusable-foundation.md) refines the cycle/edition relationships below: SchemeKey is optional for a standards collection; core reviews use ReviewContextKey and accreditation cycles are optional linked consumers. Reconcile every proposed field with fresh
native readback in AC-01. Extend existing registers without re-keying accepted or
historical records. Stable keys are portable text identifiers; native list/item IDs
are bindings, not business identity. Titles, URLs and row numbers are not keys.

| Entity | Identity and relationships | Existing home / planned extension |
|---|---|---|
| Scheme | SchemeKey; publisher and accrediting authority are separate roles | Add only if framework register cannot represent scheme identity |
| Framework edition | Existing FrameworkKey; belongs to scheme; published/draft/superseded status and effective interval | Existing framework editions; link external publication edition(s) |
| Requirement | Existing RequirementKey; one framework edition; optional parent in same edition; publisher code, kind and order | Existing requirements; extend beyond Standard/Criterion/Action to sourced subclauses and scheme-specific labels |
| Publication and edition | PublicationKey -> EditionKey; source assertions kept separate from capture | External catalogue EC-02 owns identity; never create a second document catalogue |
| Capture | CaptureKey -> publication/edition assertion, original bytes, URL, timestamp, hash and representation | Existing evidence library/capture ledger; native file version is separate |
| Accreditation scope | ScopeKey; typed organisation/site/service/program/term with bounded parent links | Reuse existing organisation/program IDs; add local scope only where missing |
| Accreditation cycle | CycleKey -> scheme, pinned framework edition(s), covered scopes, dates, accreditor and decision references | New cycle record; no assumption that every scheme has one fixed duration or one edition |
| Evidence and version | EvidenceKey -> authoritative record/document UID; EvidenceVersionKey -> exact record/file version or capture plus observation period | Reuse PPG identities; wrap non-PPG audits/minutes/training/project evidence without duplicating files |
| Evidence mapping | MappingKey -> RequirementKey + exact EvidenceVersionKey + scope/period, locator, rationale and review state | Extend/reuse existing PPG mapping route; bridge legacy DocumentUID/DocumentVersion explicitly |
| Requirement assessment | AssessmentKey -> cycle + scope + requirement; applicability, accountable role, assessment narrative and dated status | New assessment history; evidence mappings are inputs, not an automatic compliance decision |
| Finding/action | FindingKey -> assessment/cycle and source finding; actions have owner, due date, state and closure evidence | Reuse review/action records if compatible; external assessor outcome distinct from self-assessment |
| Submission snapshot | SnapshotKey -> cycle, frozen requirement/evidence/mapping/assessment versions and outputs | Existing manifest/package patterns; never live-only links for submitted baselines |

Cardinalities: scheme 1:N editions; edition 1:N requirements; requirement 0:1
parent with N children. Evidence versions and requirements are N:M through mappings.
Cycles and scopes are N:M through explicit membership; scope hierarchy is not proof
of applicability/inheritance. An assessment is specific to cycle/scope/requirement.
A snapshot references many exact versions; one version may appear in many snapshots.
Cycle-to-edition membership records effective context for transitions, not silent
replacement. Crosswalks connect requirement versions N:M within/between schemes.

## Invariants and update rules

- Preserve existing FrameworkKey/RequirementKey/DocumentUID values. Use explicit
  alias records for source codes or duplicate resolution, with evidence and history.
  Identical codes in different editions/schemes are different requirements.
- Publisher code and parent hierarchy are authoritative only when sourced. Unnumbered
  bullets receive stable local keys plus exact locator and sequence; never fabricate
  a publisher code. Structural headings are distinct from assessable obligations.
- Every requirement retains complete normative text where permitted, including all
  subclauses/qualifiers, exact edition/capture and page/section locator. Summaries are
  separately labelled and cannot count as complete normative content.
- Crosswalks retain equivalent/partial/related/uncertain, rationale and review state;
  even reviewed equivalence never auto-transfers compliance, applicability or evidence
  acceptance. New editions create new records; superseded versions remain navigable.
- Mapping review and assessment outcome are separate. Evidence can be proposed,
  reviewed, rejected, superseded or need re-review. No document-count pass score.
  Unknown applicability remains unknown; exclusions require rationale and actor/date.
- Changed evidence creates a new version and affected-mapping review leads; retain
  prior mappings/snapshots. A newly discovered version is not automatically selected
  for a cycle. Review leads deduplicate by changed version and affected mapping.
- One writer per entity/field set; unique keys, reference/cycle/edition validation,
  conditional updates and uncertain-write readback precede retry. Existing text
  references are not native foreign-key enforcement; qualify the save/promotion path.
- Export records and relationships independently of SharePoint bindings. Partition
  queries by indexed scheme/edition/cycle/scope; measure representative scale and
  reject partial pagination. Do not build a new generic graph database or framework.
- Evidence remains under source access controls. A link must not broaden access or
  leak restricted titles/snippets through shared views. Use non-sensitive examples;
  trainee-level personal records are outside the initial PMAQ design proof.

## Generalisation boundary

Common core: versioned requirements, scope, evidence, mappings, assessments,
findings and frozen snapshots. Scheme configuration supplies publisher terminology,
allowed hierarchy, assessable node types, official rating vocabulary, applicability
rules and source adapters. Preserve original ratings alongside any display category;
never manufacture a universal compliance score. Scheme rules are versioned data or
small tested adapters, not hard-coded NSQHS numbering or separate lists per standard.

After one Clinical Care Standard proves non-accreditation use, PMAQ PGY1 is the third-example contract test: program and term scope, AMC standards,
Queensland guidance, application/condition documents and accreditation outcomes.
Allow future PGY2 without importing it into the initial operational scope. A later
scheme onboarding checklist verifies source authority, edition, hierarchy, ratings,
scope, access, evidence types, counts, replay and recovery. Only extend the core for
a demonstrated difference; no speculative plugin engine or tenant migration.

## Operational refinements — proposed v2

Retain v1 stable keys; this adds fields/relationships, not replacement identities.

| Concept | Required relationship and decision boundary |
|---|---|
| Evidence expectation | ExpectationKey -> requirement edition; expected demonstration/evidence types, source locator and OfficialGuidance or LocalExpectation provenance; local expectations never become publisher obligations |
| Currency and sufficiency | Evidence observation period and review-by date are separate from publication/capture dates; sufficiency judgement -> assessment + mapping set + scope, actor/date, limitations; expiry creates review work, not automatic failure |
| Accountability | Requirement responsibility -> scope/cycle + existing role/person identity, accountable owner, evidence custodian, delegate and effective interval; unknown ownership remains visible |
| Shared applicability | Scope-specific applicability and rationale; organisation-wide evidence reuse requires an explicit scoped mapping and any local supplementary evidence; no implicit downward inheritance |
| Narrative | Versioned assessment explanation referencing exact evidence/mapping versions, known gaps and improvement actions; preserve human edits on regeneration |
| Evidence request | RequestKey -> assessment/expectation, owner/delegate, due date, state and response evidence/version; repeat requests reconcile by stable key; response received is not accepted evidence |
| Audit/observation | Existing source record or EvidenceKey for audit, observation or interview summary; capture method/date/sample/limitations and protected source; findings/actions/follow-up measurements link explicitly |
| Accreditation decision | DecisionKey -> issuer, cycle, covered scopes/programs/terms, effective dates, source document, conditions and superseded decision; external award state separate from readiness/self-assessment |
| Change in circumstance | ChangeKey -> affected scope/program/term and decision/requirements, proposed/effective dates, impact review, notification determination, submission and external response references; tracking never sends or approves a change |
| Assessment query | QueryKey -> cycle/requirement, requester role, owner/due date, response versions and closure record; restricted details remain in authorised storage |

Store auditable history of changes to responsibility, applicability, expectations,
judgements and decisions. Scheme configuration supplies permitted outcome vocabulary,
review rules and relevant scope types. Unknown, missing, stale, not applicable,
proposed and accepted must remain distinguishable in storage and presentation.
No universal expiry duration or universal compliance score. Do not ingest personal
interview/trainee content merely to test the schema; use non-personal fixtures.
