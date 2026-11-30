# FS-07 merge, conflicts and recovery — task-level review, 25 October 2026

Current review — 28 October 2026: [implementation audit](review-implementation-audit-20261028.md). The one-Capture contract is ratified and exactly reconciled. Native cancellation/replay of a complete association does not prove recovery of a new incomplete write set. A new Default-environment isolated graph is saved/read back with three matching Connected bindings, Stopped, alerts Off, zero runs and no checker errors. Prepare an independent fixture/receipt namespace and lease before activation/run; the copied source lease is consumed. The older Developer policy block is target-scoped. Full FS-10 closeout and archive remain open.

## Scope and result

This review advances the existing component evidence for FS-07.2–7.5. It does
not claim a completed integrated producer: FS-03.2–3 and FS-04.3 remain partial,
the FS-02 cohort is still a proposal pending catalogue-owner confirmation, and
the sitemap child route is held under FS-01.4/FS-06.3. No native flow was run or
changed in this increment, and no catalogue or relationship records were written.

The source lane retains its existing ownership boundary. Discovery merge and
occurrence receipts belong to sourcing; Publication/Edition/Capture identity,
source assertions and promotion belong to the catalogue owner; PPG relationships
and applicability decisions belong to the relationship owner. Exact URL is a
candidate join only. It does not verify page content, establish a redirect, or
assign identity.

## Task evidence

| Task | Qualified evidence | Remaining acceptance |
|---|---|---|
| FS-07.2 | `tests/test_sourcing_discovery.py` preserves every cross-channel occurrence while deduplicating leads. `tests/test_sourcing_catalogue_bridge.py` joins exact URLs as candidates, preserves occurrences and flags multiple Publication identities as conflict. A fresh offline reconciliation confirms retained official page/PDF content and exact selected-capture byte hashes; see the private content receipt. | Resolve the exact linked/requested URL contract, bind identity/content in the integrated producer, and obtain catalogue-owner confirmation plus exact native consumer readback. |
| FS-07.3 | `tests/test_acquisition_handoff.py` preserves distinct replay keys across editions and refuses unknown/conflicting identities. `tests/test_external_catalogue.mjs` refuses human-state conflicts and changed canonical URLs without overwriting. Association tests preserve a changed native pin and late source changes. | Exercise same-URL changed bytes and new-edition claims end-to-end in the integrated producer, with exact native before/after readback proving original bytes, assertions and human records remain unchanged. |
| FS-07.4 | `tests/test_acquisition_association.mjs` covers overlapping atomic claims, lost create response, explicit reconciliation, source drift between members, late drift after commit, uncertain HTTP failure, and missing commit members. Exact M365 CLI evidence now also proves interruption of the integrated source flow after durable claim read/guard and explicit recovery from the existing observation/commit, with no duplicate catalogue/original-capture/checkpoint writes. | Native overlapping-run conflict behavior and human-edit preservation remain open. Continue exact read-before-resume; no automatic retry. Private interruption receipt: `.local/fs04-interrupted-claim-20261027-v1/native-interruption-recovery-cli-readback.json`. |
| FS-07.5 | [Relationship versioning qualification](../../../docs/relationship-versioning-qualification-20261025.md) records fictional version-bound history, interrupted-write recovery, exact replay, isolated restore, and impact leads that do not retire or accept links. A retained standards-context output includes the official edition page URL. A fresh exact SharePoint snapshot at 06:10Z read 43 unique relationship rows, all Proposed. | Search of the exact refreshed catalogue, assessment and relationship rows found no selected publication, edition or capture key, page/PDF URL, capture hash or native capture filename. Read-only evidence: `.local/fs10-relationship-current-20261027-v1/summary.json`, `native-lists.json` and `fs07-selected-evidence-search-v2.json`. The current snapshot confirms the navigation gap; it does not establish FS-02 cohort acceptance, source-bound integration or clinical applicability. |

## Durable-claim interruption and recovery — 27 October 2026, 13:27 UTC

M365 CLI run `PRIVATE-NATIVE-RUN-0013` was cancelled after exact
`Read_capture_claim` and `Require_capture_claim` actions succeeded. The native
run readback shows `Create_observation`, `Create_occurrence` and `Create_commit`
were skipped. A single explicit resume, `PRIVATE-NATIVE-RUN-0014`,
succeeded by reusing the existing observation and verifying the committed
association. Exact reads of catalogue items PRIVATE-SOURCING-PILOT-ROWS (three items) matched all three bound
RecordJSON preimages; all remained Proposed, with no catalogue changes, original
captures or checkpoint advance. This closes the bounded integrated interruption/
resume subcriterion. It does not prove overlapping native runs, human-edit
preservation, authenticated source provenance, full acquisition, or owner
acceptance. See the private [exact CLI receipt](../../../.local/fs04-interrupted-claim-20261027-v1/native-interruption-recovery-cli-readback.json).

## Exact relationship readback refresh — 27 October 2026

The retained read-only SharePoint read completed at `2026-10-27T04:47:03.390Z`
with zero native writes. It contains 987 PPG catalogue rows, 987 assessment rows
and 36 relationship rows; the relationship list has 36 unique keys and all rows
remain `Proposed`. A bounded exact-value search across the three row sets found
zero occurrences of the FS-02 publication key, edition key, capture key, selected
page URL, linked PDF URL or capture SHA-256. The NSQHS-labelled Proposed relation
rows retain PPG-document passage/candidate evidence, not navigation to the exact
selected Commission capture. Therefore FS-07.5 and FS-10.3 remain partial. The
refresh made no relationship mutation and did not contact the owner.

## Fresh exact relationship evidence recheck — 27 October 2026

A second read through the retained CLI SDK binding completed at
`2026-10-27T06:10:06.166Z`, with zero native writes. It read 987 catalogue
rows, 987 assessment rows and 43 relationship rows; all 43 relationship keys
are unique and all rows are Proposed. Seven exact selected-cohort literals
(publication, edition, capture and digest keys, source page URL, linked PDF URL
and native capture filename) were searched across every field in all three row
sets. Each list returned zero matches. Private receipts:
`.local/fs10-relationship-current-20261027-v1/summary.json`,
`native-lists.json` and `fs07-selected-evidence-search-v2.json`.

This refresh supersedes the 04:47 snapshot as the current row count and confirms
that the selected capture still has no exact relationship navigation path in
the existing lists. The extra seven Proposed rows do not establish that any
row belongs to this source cohort. No relationship row was edited and no owner
was contacted. FS-07.5 / FS-10.3 remain partial pending a source-bound handoff
through the relationship owner.

## Focused review run

Using the explicitly selected `.venv/bin/python` (reported Python 3.15.1):

```text
.venv/bin/python -m unittest tests.test_sourcing_discovery tests.test_sourcing_catalogue_bridge tests.test_acquisition_handoff tests.test_integrated_acquisition tests.test_relationship_versions tests.test_relationship_context
Ran 49 tests — OK

node --test tests/test_acquisition_association.mjs tests/test_external_catalogue.mjs
28 passed, 0 failed
```

The local fixture runs pass. They do not count as native producer, current
catalogue-consumer, relationship-owner, or operational acceptance.

## Review findings and fixes

1. **Status risk: component proofs could be mistaken for integrated completion.**
   Fixed by marking FS-07.2–7.5 partial and naming the missing integrated/native
   evidence per task in the task checklist and this review.
2. **Ownership risk: exact-URL joins could be read as identity or promotion.**
   Reaffirmed the candidate-only boundary and explicit catalogue-owner gate.
3. **Recovery risk: a passing fixture might imply safe native resume.**
   Clarified that current native member/pin readback must precede explicit resume;
   no blind retry or integrated recovery claim is recorded.
4. **Relationship risk: a versioned fictional relationship proof could be
   mistaken for the sourcing cohort handoff.** Fixed by preserving the proof as
   component evidence and leaving exact source/cohort navigation with the
   relationship owner open.

No code defect was exposed by the focused run, so no implementation code was
changed. The checklist and task-level evidence record were corrected to reflect
what the evidence does and does not establish.


## Official page/document content reconciliation — 27 October 2026

A fresh offline check of the retained direct GET captures confirms that the
official Commission page names the NSQHS Standards second edition and says it
was updated in May 2021; its selected PDF link occurs once and exactly matches
the retained PDF request. PDF metadata identifies the same publication and the
Australian Commission on Safety and Quality in Health Care; first-page text
identifies the second edition (2021), and its 92-page byte digest matches the
selected native Capture receipt. Both original direct requests were captured
without following redirects. This corroborates source page/document content and
selected bytes. It does not resolve the distinct single-slash versus double-slash
URL identity, authenticate native-flow provenance, establish owner acceptance,
or qualify the integrated relationship handoff. Private evidence:
[content reconciliation receipt](../../../.local/fs03-page-live-20261025-v1/fs07-official-content-reconciliation-20261027.json).

## Pilot URL and producer binding reconciliation — 27 October 2026

The earlier URL-identity wording above is superseded for the bounded pilot: the
user selected the exact double-slash page-linked PDF URL, a create-only claim was
made for that exact URL, and the current-pin producer binding was saved and
exercised by the source-flow run and replay recorded in the FS-03/FS-04 receipts.
This resolves the requested pilot URL choice and producer binding. It does not
establish that the single-slash URL is equivalent, assign catalogue identity,
confirm the catalogue owner's destination/field boundary, prove a fresh PDF
transfer, or establish broader cohort acceptance. FS-07.2 remains partial for
those owner and acquisition gates; FS-07.5 remains partial because exact
relationship evidence navigation is still absent.


## Fresh exact relationship and catalogue refresh — 27 October 2026, 07:54Z

A read-only exact SharePoint snapshot completed at `2026-10-27T07:51:09.865Z`. It
contains 987 catalogue rows, 987 assessment rows and 44 unique relationship rows;
all relationship rows remain `Proposed`. Literal searches over every row in the
three lists found zero matches for the selected publication, edition, capture,
SHA-256, page URL, linked PDF URL or native capture filename. Receipt:
`.local/fs10-relationship-current-20261027-v2/summary.json`; exact search receipt:
`.local/fs10-relationship-current-20261027-v2/fs07-selected-evidence-search-v3.json`.

A separate fresh read-only export through the exact external-catalogue CLI binding
at `2026-10-27T07:53:59.823441Z` read 852 rows and exactly one selected capture
key (item PRIVATE-SELECTED-CAPTURE-ROW, `Proposed`). Its RecordJSON digest and PayloadSHA256 both equal
`983eb0f6a8c228f9d6fb042b3b32d5ee96f26b6d8b91fb9e006fffc7bc5745dc`, matching
the selected binding. Receipt: `.local/fs10-current-reconcile-20261027-v1/fs10-current-catalogue-capture-proof-v2.json`.
This supersedes the older 548-row export for row-count/current-row claims. It does
not refresh the file metadata pin, confirm the cohort, establish acquisition or
qualify the relationship route. FS-07.5 / FS-10.3 remain partial; no relationship
write or owner contact occurred.

## Fresh relationship and external-catalogue readback — 27 October 2026, 12:00–12:02 UTC

A new read-only pass through the retained CLI SDK binding completed at
`2026-10-27T12:00:59.713Z`: 987 catalogue rows, 987 assessments and 48 unique
relationship rows, all `Proposed`. Exact selected publication, edition, capture,
hash, page/PDF URL and capture-filename searches returned zero matching rows in
each list. The newer rows do not supply an exact source-bound navigation path.
The search receipt is
`.local/fs10-relationship-current-20261027-v3/fs07-selected-evidence-search-v4.json`.

A separate read-only export through `tools/external-catalogue/native.mjs` at
`2026-10-27T12:02:34.504898Z` read 852 external-catalogue rows and found exactly
one selected capture row (item PRIVATE-SELECTED-CAPTURE-ROW, `Proposed`). Its RecordJSON digest and
PayloadSHA256 agree with each other and the prior selected binding. Receipt:
`.local/fs10-current-reconcile-20261027-v2/fs10-current-catalogue-capture-proof-v3.json`.
Neither read establishes FS-02 cohort/owner confirmation, fresh acquisition,
catalogue promotion, relationship navigation or applicability. No native writes
or owner messages occurred; FS-07.5 and FS-10.3 remain partial.


## Relationship identity crosswalk diagnostic — 27 October 2026, 12:07 UTC

The selected external Capture is native external-catalogue item PRIVATE-SELECTED-CAPTURE-ROW, `Proposed`,
with `ReferringDocumentUID` null and no explicit DocumentUID in its RecordJSON.
The current relationship consumer identifies edges through
`FromDocumentUID`/`ToDocumentUID` plus version fields. The fresh exact-literal
search also found no selected Capture key, URL, hash or filename in its 48
relationship rows. A broader read of the same retained export found five `Proposed` edition-resolution
rows for the exact `edition:nsqhs-2-2021`, each pointing to a local PPG
`DocumentUID`; only one of the 48 current relationship edges touches those five
candidate UIDs, and that edge is also `Proposed`. No exact Capture-level
Reference/Resolution row or approved edge was found. This supplies candidate
navigation paths for the existing owner, not owner approval or a unique capture
map. The owner must select/approve the intended DocumentUID and edge or provide
a capture-exact mapping and field boundary. Do not synthesize a DocumentUID from
the Capture key or create a relationship row to close this gap. Private receipts:
`.local/fs10-relationship-crosswalk-20261027-v1/crosswalk-readback.json` and
`.local/fs10-relationship-crosswalk-20261027-v1/candidate-navigation-readback.json`.


## Current relationship/capture owner-map refresh — 27 October 2026, 12:18 UTC

A fresh retained-CLI SharePoint read at `2026-10-27T12:18:06.753Z` again returned
987 catalogue rows, 987 assessments and 48 unique relationship rows, all
`Proposed`. The selected publication/edition/capture keys, hash, source page/PDF
URLs, native filename and external EvidenceURL had zero literal row matches in
all three relationship-consumer lists. One assessment row changed after the
12:00Z read; it does not match the selected source literals. The external
catalogue was freshly exported at `2026-10-27T12:18:25.797Z`: 852 rows, one exact
selected Capture (item PRIVATE-SELECTED-CAPTURE-ROW, `Proposed`), `ReferringDocumentUID=null`; the RecordJSON
and payload digests still match. Five separate `Proposed` edition-resolution
rows point to five local PPG `DocumentUID`s; one `Proposed` relationship edge
touches a candidate UID. No exact Capture-level Reference/Resolution row or
approved unique edge exists. All 368 rows in the NSQHS external-publication group
remain Proposed, with zero owner-approved mappings. This is a candidate navigation path for the existing
owner to decide, not an accepted link. No native writes or owner message occurred.
The five Proposed candidate pairs are listed in the [FS-10 acceptance review](fs10-acceptance-consumer-review-20261025.md#current-relationshipcapture-owner-map-refresh--27-october-2026-1218-utc). Resolution 511's only touching edge is relationship ID PRIVATE-TOUCHING-RELATIONSHIP-ROW (`references`, from `PRIVATE-NATIVE-BINDING-0073` to `PRIVATE-NATIVE-BINDING-0140`), also Proposed; it does not establish a Capture link. The owner decision must specify the intended DocumentUID, edge direction, versions and Capture reference field boundary.
Receipts:
`.local/fs10-relationship-current-20261027-v4/fs07-selected-evidence-search-v5.json`,
`.local/fs10-current-reconcile-20261027-v4/fs10-current-catalogue-capture-proof-v5.json`,
and `.local/fs10-relationship-crosswalk-20261027-v1/candidate-navigation-readback-v2.json`.

## Fresh M365 CLI relationship projection — 28 October 2026, 22:53Z

The exact M365 CLI command
`m365 spo listitem list --webUrl <private-site-url> --listId <private-list-id> --fields RelationshipKey,FromDocumentUID,ToDocumentUID,FromVersion,ToVersion,RelationshipType,ReviewState`
returned 48 rows. All 48 are `Proposed`. The candidate-touching edge remains
item `47697aedd6115f38013cd5de0a8f4d50e342f2dbdcd56af2899e11919f602bf1`,
`references`, from `PRIVATE-NATIVE-BINDING-0073` to
`PRIVATE-NATIVE-BINDING-0140`, also `Proposed`. The selected capture
hash is not represented in this projection. This read supplies no owner
approval, exact Capture navigation, or authority to mutate the existing list;
FS-07.5 remains partial pending the existing owner's mapping decision.

The catalogue row was freshly re-exported through the existing M365 SDK adapter
at 13:38Z. The exact list identity passed, 852 rows were returned, and the
selected Capture remained one Proposed row with a matching RecordJSON and
PayloadSHA256 and no `ReferringDocumentUID`. This does not change the relationship
owner decision or exact Capture-navigation status. Receipt:
`.local/fs10-current-reconcile-20261027-v4/fs10-current-catalogue-capture-proof-v5.json`.

The 13:40Z M365 CLI exact relationship read returned 48 unique rows, all
Proposed, with no changed core-projection rows from the preceding snapshot and
no selected-Capture hash match. The one edge touching an edition candidate
remains Proposed `references`; owner approval and Capture-level navigation are
still absent. No relationship write occurred. Receipt:
`.local/fs10-current-reconcile-20261027-v4/fs10-current-relationship-readback-v6.json`.


## Exact relationship owner-map recheck — 28 October 2026, 22:48Z

M365 CLI read the exact existing PPG Document Relationships list again. It contains 48 unique rows, all Proposed. The only edge touching the five candidate edition DocumentUIDs remains relationship `47697a...` (`references`, from `PRIVATE-NATIVE-BINDING-0073` to `PRIVATE-NATIVE-BINDING-0140`), also Proposed. No selected capture hash literal or approved mapping exists. The exact selected Capture item PRIVATE-SELECTED-CAPTURE-ROW was also reread: its RecordJSON SHA-256 matches PayloadSHA256, it remains Proposed, and `ReferringDocumentUID` remains null. No native write or owner contact occurred. FS-07.5/FS-10.3 stay partial until the existing relationship owner supplies the approved DocumentUID, direction, versions and Capture field mapping. Private receipts: `.local/fs10-owner-map-refresh-20261028-v1/relationship-readback-summary.json` and `capture-readback-summary.json`.

## Relationship handoff in plain language — 28 October 2026

### User scope direction — 28 October 2026

The Workbench user selected no relationship write for this sourcing lane and
asked to defer extended relationship functionality to later roadmap work. No
edge or Capture reference is to be inferred or created here. This records the
user's lane scope; the relationship owner still owns the substantive PPG
relationship decision. FS-07.5/FS-10.3 remain partial until that owner records
an explicit no-link/hold disposition (including rationale/revisit condition)
or an exact approved mapping. Any later relationship implementation belongs
in the appropriate roadmap/track and is outside this lane's current write scope.

The user said they do not know what “mapping” means. This is an owner decision,
not a request that the user guess a UID. The existing relationship owner for the [catalogue-wide PPG relationships
track](../../tracks/ppg_catalogue_relationship_completion_20261024/plan.md) needs to say
which, if any, of the five Proposed exact-edition candidates should be used, confirm the `FromDocumentUID`/`ToDocumentUID` direction and endpoint
versions, and decide whether that edition-level edge is enough or whether the
Capture itself needs a reference. If no link applies, the owner can record a
no-link/hold disposition and why. The catalogue owner separately confirms the
selected Capture keys and destination field boundary. The current Capture's
`ReferringDocumentUID` is empty; the edge list contains only Proposed PPG-to-PPG
relationships. Do not infer or write any relation from the candidate titles or
source URL.

A fresh exact M365 CLI read at 23:06Z confirmed 48 unique relationship rows,
all Proposed, with zero selected Capture hash matches. The only edge touching
the candidate UID remains Proposed. Capture item PRIVATE-SELECTED-CAPTURE-ROW remains Proposed, its
RecordJSON SHA-256 equals `PayloadSHA256`, and `ReferringDocumentUID` is null.
No native writes occurred. Private sanitized receipt:
`.local/fs10-owner-map-refresh-20261028-v3/native-readback-summary.json`.


## Exact relationship/Capture CLI refresh — 28 October 2026, 09:16 AEST (27 October 2026, 23:16Z)

The exact M365 CLI read returned 48 unique relationship keys and all rows remain Proposed. The selected Capture item PRIVATE-SELECTED-CAPTURE-ROW is still Proposed with a matching RecordJSON/PayloadSHA256 digest and null `ReferringDocumentUID`. No owner decision, approved mapping, or native write was observed. The exact handoff remains open. Private sanitized summary: `../../../.local/fs10-cli-recheck-20261028-v1/summary.json`; raw exact-target outputs are in the same private directory.


## Exact Capture-file versus relationship recheck — 28 October 2026, 23:21Z

The current selected Capture file was downloaded through M365 CLI and verified against its pinned hash with stable native metadata. This confirms the catalogue side can open the exact source file. The simultaneous relationship-list read remains 48 unique rows, all Proposed, with no selected Capture hash match; Capture item PRIVATE-SELECTED-CAPTURE-ROW remains Proposed with null `ReferringDocumentUID`. No approved CR edge or capture navigation exists, so FS-07.5 remains partial. No native writes occurred. Private [receipt](../../../.local/fs10-capture-file-recheck-20261028-v1/consolidated-summary.json).

## Exact relationship evidence-field read — 28 October 2026, 03:03Z

The M365 CLI read of the exact list schema shows that Document Relationships has
`Rationale` and `EvidenceRef` fields, but no `RecordJSON` field. An exact read of
all 48 rows finds all `ReviewState=Proposed`; all rows contain rationale and
evidence references, but none references the selected Capture key, source hash
or exact URL. Four rows contain generic NSQHS mentions; none matches the selected Capture key, PDF hash or exact source URL. This adds direct evidence-navigation coverage
without establishing an owner-approved edge or field mapping. No writes occurred;
FS-07.5 remains partial. See private [schema and readback](../../../.local/fs10-cli-refresh-20261028-v2/relationship-evidence-summary.json).

## Exact owner/native record search — 28 October 2026, 03:42Z

Current exact M365 CLI reads return 48 unique Proposed relationship rows and
Capture item PRIVATE-SELECTED-CAPTURE-ROW Proposed with `ReferringDocumentUID=null`; zero relationship
evidence-field matches were found for the selected Capture key/hash. Two
site-Path-constrained SharePoint searches returned no indexed owner-decision
records for the bounded cohort/destination or `ReferringDocumentUID` queries.
No mapping is inferred from the five Proposed edition candidates or the one
Proposed PPG-to-PPG edge. Keep FS-07.5 partial pending the existing owner's
decision. Private [exact receipt](../../../.local/fs10-owner-native-search-20261028-v1/summary.json).
### Review-fix verification refresh — 28 October 2026, 03:51Z

Reran the six focused default-profile Python 3.15.1 selectors, two locked
external-catalogue Python 3.15.1 selectors, 49 sourcing/association/relationship
unit tests, and both focused Node suites (29 tests). All passed with no skips
or failures. This rechecks the candidate-only identity boundary, immutable
claims, overlap/lost-ack recovery guards, human-state refusal, and relationship
version fixtures. It remains component evidence; current native human-edit
preservation and owner-approved Capture navigation are still unproven. Receipt:
[FS-02/FS-07 review verification](../../../.local/fs02-fixture-recheck-20261028-v3/summary.json).
## Exact relationship-owner state refresh — 28 October 2026, 04:04Z

The current exact relationship-list read has 48 unique Proposed rows and zero
matches for the selected Capture key/hash in the evidence fields; Capture item PRIVATE-SELECTED-CAPTURE-ROW
remains Proposed with no `ReferringDocumentUID`. No approved edge or exact
DocumentUID mapping was found in the bounded indexed searches or current
repository review. The pending decision remains with the existing relationship
owner; no relationship write or contact occurred. The route/owner gap remains
partial. See the current [native receipt](../../../.local/fs10-owner-native-search-20261028-v3/summary.json).
## Cross-track relationship-owner contract check — 28 October 2026, 04:08Z

The external-catalogue reconciliation assigns substantive local PPG edges to
the CR relationship owner and explicitly keeps external `Reference`/`Resolution`
candidates separate from PPG `Relationship` records. It contains no approved
Capture-to-PPG DocumentUID, edge direction/version or destination-field mapping.
The current exact relationship list still has 48 Proposed rows and no selected-
Capture key/hash evidence reference. The broader EC cohort flag does not qualify
Capture rebinding. Keep FS-07.5 partial; no owner contact or relationship write.
See private [cross-track/exact-read evidence](../../../.local/fs10-owner-native-search-20261028-v5/summary.json).

## Current relationship projection and user scope — 28 October 2026, 08:30Z

The exact M365 CLI read now returns 53 unique relationship keys, all Proposed,
with zero selected-Capture key/hash matches; the candidate-touching `references`
edge remains Proposed. The earlier 22:53Z projection had 48 rows, and no cause
for the count change is inferred. The selected Capture remains Proposed with
`ReferringDocumentUID=null`. The user selected no relationship write in this
sourcing lane and deferred extended navigation to the roadmap. This is a lane
scope choice, not a CR owner's substantive no-link disposition or edge approval;
no relationship was written. See the current [task checklist](task-checklist.md)
and private [exact CLI receipt](../../../.local/fs-final-recheck-20261028-v2/summary.json).
