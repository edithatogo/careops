# NSQHS native access and isolated recovery gate

> Historical technical evidence: observations, test results, permissions and task-state language below refer to their dated checkpoints. Later owner-only technical results supersede earlier partial-status statements; current delivery status is recorded in the [accreditation plan](../conductor/tracks/ppg_accreditation_evidence_20261024/plan.md). Other-person testing belongs to the roadmap. These records do not establish current clinical authority or production acceptance. Exact original text and operational bindings are preserved in owner-local evidence.

Completed 25 October 2026 for the synthetic technical case `NSQHS-TECH-PILOT-20261025`. This proves a bounded native recovery exercise on the existing workbench site SharePoint site. It is not a service assessment, readiness result, or organisation-wide acceptance.

## Export and isolated target

The exact selected-case preimage is retained privately at `OWNER_LOCAL_EVIDENCE`; the native target bindings and upload receipts are adjacent in `recovery-target-bindings.json` and `recovery-file-receipts.json`. These identify the selected requirement rows (`nsqhs-2-2021-1.01`, `.1.02`), edition and capture keys, exact source locators, evidence file/version/hash, context period and scope, mapping and assessment stable keys, list GUIDs, field bindings, and assessment version history. The private verification receipt records per-query pagination and reconciliation results. These files are local export/recovery inputs, not a substitute for native readback.

An isolated versioned artifact library and six versioned lists were created on the same authorized SharePoint site with quick-launch display disabled. Their exact bindings are retained in the private receipt. They inherit existing site access; no permission or sharing settings were changed. Original live case rows were not overwritten. The recovered record graph contains one context, one evidence-version record, two mappings, two assessments, two requirement references, and two capture-version references. Stable keys, source/edition associations, locators, mapping rationales and evidence version identity were reconciled against the preimage.

## Native recovery proof

The source PDF's current native version 2.0 and the synthetic evidence file's version 1.0 are present in the isolated artifact library. Readback bytes matched the source SHA-256 `f9432f4b52e8465d36f4ec5ff9c7bbc849d98f2877df05b3f6a37b16784d0f97` (2,794,382 bytes) and evidence SHA-256 `35c4672461aeefc14f052de6ea01a4f066a39435114769886d89baa0dff27e6f` (1,313 bytes). Their recovery-library native file version labels are both 1.0; the source record explicitly retains the original file identity and original source version 2.0 represented by that copy.

Page-size-one native queries traversed all selected lists through terminal empty pages: 2 requirements, 1 context, 1 evidence-version record, 2 mappings, 2 assessments and 2 capture-version references. Stable keys were unique. Forward navigation from each requirement reached the matching mapping, evidence version, explicit Unknown assessment and exact page-10 source capture locator. Reverse navigation from the evidence-version key returned both requirement keys. The receipt also records the exact list and field bindings required to interpret these relationships.

The recovered assessment retained native versions 1.0 and 2.0. A stale conditional update with `If-Match: "1"` returned HTTP 412. Fresh native readback confirmed the version-2 test-sentinel edit remained intact, with `Applicability=Unknown` and `Outcome=Unknown`; the stale version did not overwrite it. This sentinel is a technical preservation marker, not an independent reviewer judgement. Stable-key replay produced no duplicate rows and made no additional create, update or delete requests.

## Access behavior and limitations

Unauthenticated GET probes against the two recovery file links returned HTTP 403 with redirects disabled. Response bodies were never read, so the probe did not expose protected titles or snippets. This confirms anonymous access denial for those URLs only. No authenticated nonmember principal was available to test a specifically restricted user; the test does not prove behavior for every access group. Permissions were not changed.

The original source's historical version 1.0 bytes could not be retrieved through the available qualified SharePoint CLI file-version route (HTTP 401); the source's earlier direct REST probes returned HTTP 403, including on current content. The cause is not established. Its native historical version metadata is retained, but its content hash and exact bytes are unverified and no historical binary was restored. Therefore this gate qualifies recovery of the selected case records, the current source version 2.0, and evidence version 1.0; it does **not** qualify complete source file-history recovery. The isolated source copy is its own native file version 1.0 representing original source version 2.0, not a recreation of the original version chain.

The final verification receipt is `OWNER_LOCAL_EVIDENCE`. Earlier native download receipts and hashes are retained beside it. The recovery target is isolated from the live case, but it shares the site's inherited access boundary; this is not a separate security boundary. No claim is made about organization-wide readiness or accreditation.

## 26 October source-history extension

The historical source version 1.0 described above as unavailable was subsequently retrieved from native SharePoint native version ID [private receipt] through the exact REST `$value` endpoint. Its 2,794,382 bytes and SHA-256 match the pinned capture and the current source version 2.0 bytes. It was uploaded as a second, separately named artifact in the isolated library, without overwriting either existing artifact. Fresh native byte readback confirmed the new file's hash and its own native version 1.0.

The version 1.0 capture-reference row now points to that isolated artifact. One conditional update from ETag `"1"` returned HTTP 204, producing list-item version 2.0 while retaining the previous reference version 1.0. Exact stable keys, source version labels, hashes and links read back; the capture list contains exactly the source v1.0 and v2.0 references, with page-size-one pagination reaching a terminal empty page. The v2.0 capture and synthetic evidence artifacts were retained; the selected record graph, Unknown assessments, zero-duplicate state and prior conflict receipts remain intact. Detailed receipts are in `OWNER_LOCAL_EVIDENCE` and `OWNER_LOCAL_EVIDENCE`.

The assigned writer was qualified through the same M365 CLI route: the pinned user is a member of the Microsoft 365 group linked into the SharePoint Owners group, which has Full Control; the target library inherits these permissions. A `currentuser` endpoint GET still returned HTTP 403 for the separate SDK request path, but the qualified CLI role, target, file and item reads and the conditional write succeeded. No ACL changed. The isolated library continues to inherit the same-site access boundary. No authenticated nonmember test or full-corpus recovery is claimed.

## 26 October full-corpus requirement recovery

The earlier statements above describe the selected-case recovery gate as it stood on 25 October. On 26 October the 533-node May 2021 NSQHS manifest was restored to the separate versioned SharePoint list `PPG NSQHS Recovery Requirements 20261025` (list `[private native identifier; see the .local receipt]`) through the qualified M365 CLI Toolkit identity. The source register was read only. Six compatible recovery-only fields were added and read back before row writes; the source register's three out-of-manifest 2026 draft keys were preserved unchanged.

The full-corpus writer added 526 candidate rows in sequential batches of up to 25, reconciling keys and list count after each batch. A final fresh owner-aware preflight and read-only replay verified all 533 stable keys and expected fields, parent closure, source locators, edition/capture associations, and page-specific capture links. Pagination covered six pages with a terminal page; forward traversal reached all 533 nodes, and the reverse capture query returned all 533. The source PDF capture was 2,794,382 bytes with SHA-256 `f9432f4b52e8465d36f4ec5ff9c7bbc849d98f2877df05b3f6a37b16784d0f97`; the source edition label is 2.0 and the separately stored SharePoint copy label is 1.0. Five pre-existing legacy links were retained and their target bytes, page fragments, and file-history label were verified.

The recovery list had 533 items before and after final replay; the replay made zero writes and found no duplicate keys. The seven rows present before recovery retained their identities and source links. Earlier history for the original 14-row recovery baseline was preserved (22 native versions across those rows). The final receipt reports zero permission changes and unchanged versioning. The recovery list inherits the same site's permissions, so it is separate from the source register and live case data but **not an independent security boundary**. Authenticated restricted-principal behavior was not tested. The recovery does not assert clinical applicability, evidence sufficiency, readiness, or an accreditation decision.

Private native receipts: `OWNER_LOCAL_EVIDENCE`, `OWNER_LOCAL_EVIDENCE`, and `OWNER_LOCAL_EVIDENCE`. The receipt also records the seven candidate rows reconciled from the earlier HTTP 201/readback timeout and the 519 rows created and individually verified in the subsequent run. An intermediate finalizer stopped on a local verification helper error after completing the row replay; the corrected finalizer then passed without further writes.

## 27 October current exact-list spot read

Using the existing saved M365 CLI Toolkit connection, a fresh silent SharePoint
read verified the exact recovery list binding, `ItemCount=533`, and versioning
enabled. An exact stable-key query returned one action node (`6.05`) with its
parent, edition and capture associations, source locator, source version 2.0,
source hash, and both source and recovered-copy links. The signed-in SharePoint
browser independently opened the same list and showed the matching item fields.
No native writes occurred. The private readback is
`OWNER_LOCAL_EVIDENCE`.

This is a current representative-item check; it does not replace the earlier
533-key paginated reconciliation or re-prove every relationship. The browser
list view displayed a virtualized subset, so no full-count claim is based on
that view. The exact SharePoint read is what verified the current item count.
The authenticated restricted-principal test remains open; the recovery list
inherits the site's existing access boundary.

## 27 October fresh full-corpus exact reconciliation

A second owner-aware, read-only preflight paged the current source register and
recovery list, rechecked the assigned writer and exact list bindings, compared
all expected source and recovery fields, inspected compatible recovery schema,
and streamed the recovered PDF for a fresh byte hash. The source register had
536 rows, including three out-of-manifest draft keys; the pinned May 2021
manifest contained 533 unique keys. The recovery list had 533 rows across six
pages, with zero missing keys, zero source-field mismatches, zero recovery-field
mismatches, and no missing or incompatible recovery fields. The 2,794,382-byte
recovered PDF remained source version 2.0 / SharePoint storage version 1.0 and
matched SHA-256
`f9432f4b52e8465d36f4ec5ff9c7bbc849d98f2877df05b3f6a37b16784d0f97`. This is
a fresh exact read of the 533-node requirement corpus and its single pinned
source capture, not a complete history export of every source file in the
wider collection. No native write occurred. Private receipt:
`OWNER_LOCAL_EVIDENCE`. An independent local
stable-key join against the pinned manifest reproduced zero source-field and
recovery-field/link mismatches; its private receipt is
`OWNER_LOCAL_EVIDENCE`.

Authenticated restricted-principal behavior and recovery of all native file
histories across the wider source collection remain open.
