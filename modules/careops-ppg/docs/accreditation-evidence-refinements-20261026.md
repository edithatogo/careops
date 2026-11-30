# AC-10 evidence refinement contract — 26 October 2026

> Historical technical evidence: observations, test results, permissions and task-state language below refer to their dated checkpoints. Later owner-only technical results supersede earlier partial-status statements; current delivery status is recorded in the [accreditation plan](../conductor/tracks/ppg_accreditation_evidence_20261024/plan.md). Other-person testing belongs to the roadmap. These records do not establish current clinical authority or production acceptance. Exact original text and operational bindings are preserved in owner-local evidence.

This increment defines a local, fictional contract for evidence expectations,
evidence currency, responsibility and explicit cross-scope reuse. It does not add
SharePoint columns or records, assign a real owner, or make a service sufficiency
judgement. The source/configuration contract is
[`accreditation-evidence-refinements-v1.json`](../config/accreditation-evidence-refinements-v1.json);
its validator and fictional fixture are covered by the focused test below.

Official guidance and local expectations remain different records. Official
guidance needs a publication, edition, capture hash, source URL and locator bound
to the requirement's edition; its examples cannot become publisher obligations.
A local expectation has its own rationale, author identity and effective interval,
with a stable `ExpectationKey` and a distinct `ExpectationVersionKey`. A revision
adds a non-overlapping version and points to the superseded version, preserving the
older wording and period.

Evidence reviews keep `ObservationStart`/`ObservationEnd`, `ReviewBy`, limitations
and sufficiency separate from source or capture dates. A due review is a work cue;
it does not alter sufficiency or assessment outcome. Human sufficiency decisions
require an actor, decision reference, date and rationale. Accountable owner,
custodian and delegate records reference an identity and effective interval; when
ownership is unknown, the record retains an explicit reason without inventing an
identity.

Reuse is an explicit, versioned decision between a source scope and target scope.
It names the target mapping, requirement and evidence version. Fictional cases
exercise `applicable`, `supplementary-evidence-needed` and `unknown` across two
service scopes; supplementary evidence must identify a known evidence-version
key distinct from the version already linked by the reuse mapping. No record can
claim automatic inheritance. The validator also refuses mismatched source scope,
evidence version or target mapping.

Provenance and record nature are separate: `Provenance=local-expectation`
records that the fixture was authored locally, while
`RecordNature=synthetic-fixture` prevents it being treated as an operational
expectation. Such records are permitted only in fixture-only packages, must
declare `SourceKind=SyntheticFixture`, and cannot carry a publisher source object
or obligation. This uses the existing native choices without suggesting a new
provenance category or implying a local service decision.

The migration contract is additive and conditional, and its fixtures prove that
validation does not mutate the existing graph/package and that changing an
expectation retains its previous version. The focused AC-10 plus AC-01/02 contract
suite passed 33 tests and 2 subtests under Python 3.15.1, using offline uv with
pytest 9.0.3 and `PYTHONPATH=.`. The fixture validator returned 2 expectations,
4 responsibility records, 2 evidence reviews and 3 explicit reuse decisions, with
one due-review cue and no outcome change. Its private validation receipt is at
`OWNER_LOCAL_EVIDENCE`. No project
dependency or native object was changed.

The focused `tests/test_accreditation_refinements.py` file was rerun on 26
October with the repository-local interpreter verified as Python 3.15.1 and an
offline isolated `pytest==9.0.3` overlay: 15 tests passed. The bare `.venv`
does not include pytest; the overlay left project dependencies and locks
unchanged.

The 26 October M365 CLI read refreshed the exact schemas and ACLs of the five
existing lists. `PPG Review Contexts` has indexed `ReviewContextKey` and `ScopeKey`;
`PPG Evidence Versions` has indexed `EvidenceVersionKey` and `EvidenceKey`;
`PPG Standards Mappings` has indexed `MappingKey`, `ReviewContextKey` and
`EvidenceVersionKey`; `PPG Requirement Assessments` has indexed `AssessmentKey`,
`ReviewContextKey` and `RequirementKey`; and `PPG Standard Requirements` has
indexed `RequirementKey`, parent, node-kind, edition and capture fields. The exact
field inventory and permission receipts are retained privately in
`OWNER_LOCAL_EVIDENCE`.

The saved M365 CLI connection's local pins match the expected browser connection,
application, tenant and account. The current M365 CLI read of the exact site
returns `IsSiteAdmin=true`; a retained earlier read reported `false`, and a
guarded silent-only SDK read of `web/currentuser` returned HTTP 403. The latter
remains a route-specific denial. The fresh SharePoint Owners-group member list
contains the site's Microsoft 365 Owners group principal; a targeted Entra
membership lookup of that exact group found the current account in both its
Member and Owner role. This resolves the assigned-owner identity for the
qualified M365 CLI route; the account need not be a direct SharePoint-group row.
All five bound lists inherit site permissions and have versioning enabled. The
fresh CLI schema read confirmed their existing custom columns and indexed keys;
no field or record was added to these five existing lists. A separate additive
AC-11/12/13 schema migration created six empty lists with 101 fields; exact
readback, inherited permissions and version settings are recorded in
[`accreditation-native-schema-20261026.md`](accreditation-native-schema-20261026.md).
The CLI `spo list get --withPermissions`
route failed on these Lists because the command attempted a document-library-only
property, so it did not change or disprove the separate role evidence. Exact
identities, field payloads and tool receipts remain in the private
`OWNER_LOCAL_EVIDENCE` record. Proceed with
the approved CLI route using a conditional additive diff, preserve all existing
keys, edits and versions, and read back the same exact target. Fictional role
references in fixtures remain test identities, not SharePoint principals.
The official workbook/addendum still need action-level source links; an authorized
local expectation and real accountable owner remain open. Therefore AC-10 and the
overall track remain incomplete.
