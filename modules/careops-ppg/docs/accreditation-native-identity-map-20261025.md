# Accreditation identity and native binding map — 25 October 2026

> Historical technical evidence: observations, test results, permissions and task-state language below refer to their dated checkpoints. Later owner-only technical results supersede earlier partial-status statements; current delivery status is recorded in the [accreditation plan](../conductor/tracks/ppg_accreditation_evidence_20261024/plan.md). Other-person testing belongs to the roadmap. These records do not establish current clinical authority or production acceptance. Exact original text and operational bindings are preserved in owner-local evidence.

This records the selected NSQHS implementation bindings after the May 2021
requirement register and synthetic review pilot. Stable text keys remain the
portable identity. SharePoint list item IDs, file UniqueIds, version labels and
capture hashes remain separate native/source identities.

## Producers and assigned boundaries

| Concept | Existing source of truth / native binding | Writer boundary and current qualification |
|---|---|---|
| Publication, edition, capture | External publication catalogue (`PublicationKey`, `EditionKey`, `CaptureKey`) | EC owns identity and selection; FS owns acquisition receipts and exact bytes. AC binds, never mints a competing catalogue identity. |
| Framework edition | `PPG Framework Editions`, keyed by existing `FrameworkKey` (NSQHS `nsqhs-2-2021`) | Preserve all values and native bindings; join only through explicit catalogue `frameworkKeys` membership. |
| Requirement node | `PPG Standard Requirements`, keyed by `RequirementKey`; publisher code and canonical node kind are separate fields | AC owns the requirement ledger. Register report proves 533 expected nodes, current source capture/hash/locators, key reconciliation and reverse/forward links. `RequirementText` remains an editable summary; normative prose stays in the rights-qualified capture. |
| Evidence identity/version | Existing document owner retains `DocumentUID` and native file identity/history; `PPG Evidence Versions` uses `EvidenceKey` and `EvidenceVersionKey` | AC records a typed reference and exact source version; it does not copy or re-own the source file. The pilot evidence's native identity/version/hash are read back. |
| Scoped review context | `PPG Review Contexts`, keyed by `ReviewContextKey` with `ScopeKey`, purpose and period | AC pilot wrote a synthetic context with explicit scope and dates. No authoritative service-scope directory/owner was bound. |
| Evidence-to-requirement mapping | Existing `PPG Standards Mappings`, stable `MappingKey`, plus optional `ReviewContextKey` and `EvidenceVersionKey` | Preserve `DocumentUID`, `DocumentVersion`, state, rationale and existing keys. Existing mappings are not silently backfilled or rekeyed; pilot mappings carry explicit version/context references and remain Proposed. |
| Requirement assessment | `PPG Requirement Assessments`, keyed by `AssessmentKey` | Synthetic pilot rows retain native edit history. Applicability/outcome are explicit Unknown. A human service reviewer/assessor authority is not assigned by this technical pilot. |
| Crosswalk | Existing `PPG Requirement Crosswalks` (zero rows in the pre-migration snapshot) | Preserve existing binding; correspondence never transfers acceptance. No crosswalk was invented for the pilot. |
| Policy document identity | Existing policy/document catalogue keyed by `DocumentUID` and native document version | Its existing document-control owner retains identity, source revisions and permission control; AC stores references only. |
| Scope, cycle, award, snapshot | No authoritative scope registry or qualified cycle/decision/snapshot binding in this selected native contract | The technical review context is cycle-free. Do not create a fake cycle, award, readiness score or decision. These remain open for a scoped authorized operational case. |

The isolated recovery test uses a second set of versioned lists and a separate
artifact library in the same SharePoint site. Their exact native bindings and
schemas are in the private export `OWNER_LOCAL_EVIDENCE`. It does not
replace any live binding and inherits the same site access boundary.

## Compatibility and validation

The native schema contract is [v3](../config/accreditation-native-schema-v3.json).
`RequirementKey` remains the stable local node key; `PublisherCode` may be empty
for unnumbered nodes; `RequirementNodeKind` distinguishes the nine supported
publisher node kinds while legacy `RequirementKind` values remain unchanged.
Cross-list references are text keys, not SharePoint-enforced foreign keys, so the
workflow must validate exact keys, edition, scope and version on reads/writes.

The local contract validator now rejects a requirement kind outside those eight
supported kinds. The 26 October targeted run passed 18 tests and 2 subtests under
repo-local Python 3.15.1 using offline uv with pytest 9.0.3 and `PYTHONPATH=.`;
the bare virtual environment does not contain pytest. Coverage includes
duplicate-key/code, edition/parent, scope, crosswalk, mapping/assessment,
unknown-state, no-cycle and human-edit snapshot cases. This is local contract
evidence; it does not qualify an authorized operational scope or close AC-01,
AC-02 or AC-10 by itself.

The cross-track identity handoff is pinned in the private
`OWNER_LOCAL_EVIDENCE` receipt: accreditation contract
v1 hash `0b556b1731b426a7cefb4e33af0b2ef59364d4307ed316c0d9ef4ef01da33494`,
external catalogue contract v4 hash
`78b667d9dabb5fc3f271f557753b278246d971874f1cecb9f1c16864856e7455`, and the
existing May 2021 capture SHA-256. The join resolves the exact existing
publication/edition/capture by edition membership and byte hash; it issues zero
catalogue writes. FS01 retained bytes are verified, but the receipt states
`fullAcquisitionQualified=false` and does not bind a complete native sourcing
flow. EC/FS remain the assigned producers; AC consumes their keys and receipts.

## Remaining contract decisions

- AC-01 remains partial until EC-02/FS-02 producer receipts and the exact current
  native contract are reconciled as one versioned contract, with accountable
  scope/case and human-assessment ownership for any operational pilot. The current
  receipt proves the identity/hash join only, not full FS acquisition or source-owner
  acceptance.
- AC-02 now has a source-bound NSQHS rating vocabulary and distinct publisher versus
  accrediting-agency authority roles; its local crosswalk fixture coverage includes
  duplicate, dangling, same-edition and acceptance-transfer cases. It remains
  partial pending additional scheme coverage and source-valid native
  save/promotion validation. See the [crosswalk contract check](accreditation-crosswalk-contract-20261025.md).
- AC-10 remains open: official versus local expectations, currency/sufficiency,
  effective responsibility and explicit shared-evidence applicability need their
  own source-backed and native field/workflow proof.

No source row, human assessment, permission or live record was changed by this map.

## 27 October current-contract and native-identity recheck

The original handoff remains immutable. Its accreditation-contract hash
`0b556b1731b426a7cefb4e33af0b2ef59364d4307ed316c0d9ef4ef01da33494` matches
the 25 October repository revision it observed. The current contract file has
hash `a65aed774360c0c2f44dcedae2dae77cc711a793c111d3e92b0a595c4e982fef`; its
source join now names the explicit existing capture key. The external catalogue
contract v4 remains at the handoff-pinned hash
`78b667d9dabb5fc3f271f557753b278246d971874f1cecb9f1c16864856e7455`. This is
contract evolution, not native-record drift.

A fresh exact-target read of the assigned `PPG External Publications` list
confirmed its list ID and versioning, then queried only the three pinned NSQHS
keys. Each key returned one exact record, and each stored payload hash matched
its `RecordJSON`. Publication, edition and capture records remain `Proposed`
with source status `Published`; the edition retains the existing
`nsqhs-2-2021` framework membership and the capture retains the original
source hash and byte length. No list rows were changed.

The exact native capture file still has the pinned UniqueId and server-relative
path. Its SharePoint current version is now 2.0; historical file version 1.0
(ID 512) remains available. Both versions were read and hashed in memory: each
is 2,794,382 bytes and matches SHA-256
`f9432f4b52e8465d36f4ec5ff9c7bbc849d98f2877df05b3f6a37b16784d0f97`. This
confirms file-history continuity while keeping SharePoint version labels
distinct from the source `CaptureKey`. The private receipt is
`OWNER_LOCAL_EVIDENCE`.

This closes the stale contract-hash and exact identity-join discrepancies for
this selected slice only. The three catalogue records remain Proposed, source
authority is still unaccepted, the full sourcing acquisition is still
unqualified, and FS-02 owner-confirmed cohort/producer acceptance remain open.
No permission, source row, capture file, or checkpoint changed.
