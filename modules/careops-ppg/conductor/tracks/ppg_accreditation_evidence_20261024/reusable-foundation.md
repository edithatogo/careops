# Standards and evidence foundation — delivery contract v3

## Module boundary

The reusable core owns versioned standards collections, framework editions,
requirement/statement hierarchies, indicator definitions, evidence identities and
versions, scoped mappings, expectations, review history and source provenance.
Accreditation is an optional consumer module owning cycles, external decisions,
conditions and submissions. Quality improvement can use the core without inventing
an accreditation scheme, cycle, assessor or award. Clinical Hub owns meeting/action
records and RIMS owns research records; use typed versioned references to those
sources rather than importing their business rules or creating duplicate actions.
Cross-module native integration remains future scoped work, not a completion claim.

Maintain existing IDs and list bindings. Introduce a stable CollectionKey and
versioned collection kind (standards framework, clinical care standard, supplementary
module) only where the existing framework identity cannot express it. SchemeKey is
an optional accreditation relationship, not a mandatory parent for all standards.
Existing FrameworkKey remains the edition identity; existing RequirementKey remains
the granular node identity. Preserve publisher terminology in configurable node
kinds, including quality statements. Indicators have separate stable definitions,
versions and source references; they are not silently converted to obligations.

Use a core ReviewContextKey for scope, purpose, period and selected framework
editions. Accreditation CycleKey links to a review context; quality-improvement
contexts have no cycle. Existing cycle-bound assessments retain their identity with
an explicit compatibility binding. Core evidence mappings do not require a cycle.
A versioned scoped judgement can address relevance/sufficiency for a review context;
accreditation ratings and external decisions are additional records, never defaults.
No mandatory fake accreditation record to pass validation.

Indicator definitions may record numerator, denominator, exclusions, units and
measurement period when published. Measurements cite definition version, data source,
coverage and sample limitations. Missing/zero denominators remain explicit; no
universal targets, automatic compliance scores or unsourced clinical interpretations.

## Evidence-led implementation sequence

1. **NSQHS reference implementation:** minimal contracts AC-01/02/10 with EC-02 and
   FS-02; FS-04 acquisition proof; EC required corpus; AC-03–07/11–13 complete
   requirement source accounting and one useful scoped evidence/assessment workflow.
   Before the next example, AC-16 verifies source completeness, native readback,
   unchanged replay, access and bounded recovery. Deferred dashboards, broad policy
   review and operational accreditation acceptance are not prerequisites.
2. **One Clinical Care Standard:** AC-17 selects one official published standard
   using source accessibility, manageable scope and a useful structural difference.
   Do not assume alphabetical first or create a special-case engine. AC-18/19 acquire
   its full selected source set, model quality statements/indicators and demonstrate
   a real bounded quality-improvement evidence workflow without an accreditation cycle.
3. **PMAQ PGY1:** AC-08 follows AC-19; use sourced non-personal program/term examples
   to test the accreditation extension against AMC/PMAQ structures, decisions and
   conditions. Full live PMAQ rollout remains a subsequent increment. AC-20 records
   reusable configuration, proven limits and onboarding steps for further systems.
4. **Later usability/closeout:** AC-14/15 readiness/workspace after reliable records;
   AC-09 consolidated recovery and handoff. Each example has its own milestone and
   known gaps; no whole-track circular dependency or arbitrary universal-framework gate.

Scheme-specific differences belong in versioned configuration or bounded adapters.
Change shared core only for a demonstrated need, with existing NSQHS regression
fixtures/readback checks preserved. Do not copy workflows per standard, committee
or scheme; do not introduce a generic plugin engine before proving actual reuse.

## Source and capability rules

Discover collection membership from official sources; counts are observations tied
to source edition/date, not structural constants. The eight NSQHS standards are an
edition-specific inventory check, not a limit on the number of frameworks or nodes.
Keep national standards, supplementary frameworks/modules and Clinical Care
Standards distinguishable. Source role, status, authority and applicability must
be verified for each example; being listed on a website does not establish an
accreditation obligation.

Authoritative discovery: [national standards](https://www.safetyandquality.gov.au/national-standards),
[NSQHS](https://www.safetyandquality.gov.au/national-standards/nsqhs-standards),
[Clinical Care Standards](https://www.safetyandquality.gov.au/clinical-care-standards).
Refresh selected sources at implementation. Reuse the existing CLI bootstrap,
browser-authenticated M365 route, standard-only flow gates and native readback.
No premium connectors, Copilot, new consent, email or automatic clinical acceptance.

## Semantic refinement — no additional implementation scope

Keep these concepts distinct in the existing AC-01/02 compatibility work; reuse
existing records/fields and typed references. A conceptual distinction does not
require a new list, service or mandatory workflow.

| Concept | Meaning and relationship |
|---|---|
| Requirement | A sourced expectation with issuer, edition and applicability; retains RequirementKey |
| Control or practice | What the organisation actually does to address one or more requirements; reference an existing process/practice record and version where available, with scope and owner |
| Evidence | An observed or recorded fact/item, with source, version, period and limitations; may describe the design, operation or result of a practice |
| Judgement | A dated, attributable conclusion for a review context, citing the evaluated requirement/practice/evidence versions and rationale; may remain unknown or disputed |
| Indicator | A versioned definition of what and how to measure, including source-defined units and calculation rules |
| Measurement | A time/scope-bound observation against an indicator version, retaining data provenance, denominator and limitations |
| Decision | An authorised determination with actor/authority, scope, date and exact supporting record |
| Action | Assigned work with owner, due date, state and completion evidence; may follow a decision without being the decision itself |

A requirement can be addressed by several practices; a practice can address several
requirements through explicit, scoped relationships. Evidence can support several
practices or requirements with distinct rationales. Direct requirement-to-evidence
links remain valid: a practice layer is optional when it adds meaning, not a new
mandatory record for every mapping. A policy document can describe a practice but
is not proof that the practice operates. Evidence relevance is not sufficiency;
a completed action is not an effectiveness judgement or an external decision.

Keep meeting decisions/actions in Clinical Hub and research source records in their
existing owner module. References carry source system/type/key/version and access
context; avoid assuming that all decisions originate in meetings. Future domain
adapters preserve their own vocabulary and authority. No universal risk/control
engine, practice catalogue population, incident intake, personnel record or clinical
interpretation workflow is commissioned by this clarification.

## Focus and scope control

The [future capability map](future-capability-map.md) is deferred architectural
context only. It creates no implementation task, dependency, acceptance gate or new
track. Current order remains NSQHS, one Clinical Care Standard, then PMAQ PGY1 proof.
Implement only the minimum compatible core needed by the current example; defer
unused schema and adapters. Record a demonstrated gap before expanding a contract.

Existing track boundaries remain: FS owns acquisition mechanisms; EC owns selected
source metadata/captures; AC owns granular standards/evidence and the commissioned
bounded workflows; CR owns PPG relationships. Clinical Hub/RIMS integration remains
future scoped work. Existing AC-14/15 later usability work must not block example
milestones. AC-20 records reusable contracts and limits, not delivery of the future
capability map. No new tasks or additional proof cohorts are added by this refinement.
