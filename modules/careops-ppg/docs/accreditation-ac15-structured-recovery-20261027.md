# AC-15 structured request-chain recovery — 27 October 2026

> Historical technical evidence: observations, test results, permissions and task-state language below refer to their dated checkpoints. Later owner-only technical results supersede earlier partial-status statements; current delivery status is recorded in the [accreditation plan](../conductor/tracks/ppg_accreditation_evidence_20261024/plan.md). Other-person testing belongs to the roadmap. These records do not establish current clinical authority or production acceptance. Exact original text and operational bindings are preserved in owner-local evidence.

## Scope and result

The synthetic, non-personal request chain was restored into three new versioned
SharePoint Lists on the existing Cairns Services workbench site. These are
additive recovery copies; the live expectation, request, event, assessment,
mapping, evidence-version, requirement and capture records were not overwritten.
No normative requirement text was copied into the new records.

The retained M365 CLI Toolkit client and account matched the private binding.
A fresh current-user read reported the assigned account and `IsSiteAdmin=true`
for this exact site. The new lists inherit the site's existing permissions;
they are not a separate security boundary. No permissions were changed.

## Native target and schema

The exact recovery-list titles were absent immediately before creation. The CLI
created these lists with versioning enabled, minor versions and attachments
disabled, assignment email disabled, Quick Launch disabled, and inherited
permissions retained:

| List | SharePoint list ID | Native item count | Contract fields and lookup fields |
|---|---|---:|---:|
| `PPG NSQHS Recovery Expectations 20261027` | `PRIVATE_NATIVE_IDENTIFIER` | 1 | 23 expectation fields plus `RequirementLink` |
| `PPG NSQHS Recovery Requests 20261027` | `PRIVATE_NATIVE_IDENTIFIER` | 1 | 14 request fields plus four lookups |
| `PPG NSQHS Recovery Request Events 20261027` | `PRIVATE_NATIVE_IDENTIFIER` | 2 | 21 event fields plus three lookups |

The stable-key fields are unique and indexed as specified by the local native
schema contracts. All 66 contract and lookup fields were individually created
through `m365 spo field add` and then read back from the exact lists. The list
creation readback also showed `EnableRequestSignOff=true`, the existing passive
default. No sign-off request was sent, and no message or notification was
issued.

## Reconstruction and navigation

The exact stable keys and source payloads were read from the live Lists before
restoration. Lookup item IDs were resolved against the isolated recovery lists,
not copied from the live lists. The recovered graph contains:

- expectation version `expectation:nsqhs-tech-pilot-20261025:action-1.01:synthetic-v1`
  linked to recovery requirement item 1;
- request `request:nsqhs-tech-pilot-20261025:action-1.01:response-v1`, linked to
  the recovery context, assessment, requirement and expectation items;
- assignment event `event:nsqhs-tech-pilot-20261025:request-assigned-v1`, linked
  to the recovery request; and
- receipt event `event:nsqhs-tech-pilot-20261025:response-received-v1`, linked
  to the recovery request, Proposed mapping and evidence file-history version
  `evidence:nsqhs-tech-pilot-20261025:version:1.0`.

Forward lookup IDs and stable-key queries were read back. Seven reverse queries
used indexed stable-key fields for requirement-to-expectation/request,
context/assessment-to-request, request-to-events, mapping-to-event, and
evidence-version-to-event. Page-size-one pagination reached terminal pages;
the exact expected keys were returned with no duplicates. A subsequent
unchanged replay found one expectation, one request and two events, created no
items, and made zero CLI or conditional relationship writes.

The request remains `open`; its response is receipt metadata only. No human
review, acceptance or closure was added. Applicability and outcome remain
`Unknown`, the mapping remains `Proposed`, and the selected assessment's human
edit and rationale were preserved. The source and evidence file-history
identities remain separate from the recovery list-item versions.

## Evidence and limits

Private native receipts under
`OWNER_LOCAL_EVIDENCE` include:

- `structured-recovery-preflight-v3-20261027.json` — fresh assigned-owner,
  exact-target and target-absence read;
- `recovery-expectations-list-create-20261027.json`,
  `recovery-request-lists-create-20261027.json`,
  `recovery-expectations-schema-readback-20261027.json`, and
  `recovery-request-schema-readback-20261027.json` — native object and schema
  receipts;
- `partial-recovery-reconcile-20261027.json` — exact reconciliation after an
  interrupted verification attempt, before resuming;
- `structured-request-chain-recovery-receipt-20261027.json` — final stable-key,
  list-count and forward-link reconciliation;
- `structured-request-chain-replay-receipt-v2-20261027.json` — zero-write
  unchanged replay; and
- `structured-request-chain-navigation-readback-v2-20261027.json` — indexed
  reverse queries and page-size-one completeness.

An authenticated restricted principal was not tested. Recovery links remain
within inherited site access, and access-safe behavior for a restricted user is
unqualified. On 28 October, the existing draft assessment page was updated with
links to these three isolated recovery Lists. The conditional SharePoint REST
MERGE used the freshly observed full ETag `"PRIVATE_NATIVE_IDENTIFIER,35"`
and saved v0.16 with ETag `"PRIVATE_NATIVE_IDENTIFIER,36"`. Native
readback found all three labels and URLs, the existing seven list/view bindings,
both text controls, the AC-14 metrics, and the `nativeRecoveryQualified=false`
limitation. A fresh authenticated internal-browser tab rendered all three as
links; the page remained Draft and unpublished. No list rows, permissions, or
source file versions changed. Owner-only receipts are
`OWNER_LOCAL_EVIDENCE`
and `ac15-recovery-links-readback-20261027.json`. This closes the page-link
subtask only; AC-09, AC-15 and the overall track remain partial.

## Frozen snapshot link follow-up — 28 October 2026

A fresh read found a newer draft-page revision than the prior 0.16 receipt:
version 0.17, ETag `"PRIVATE_NATIVE_IDENTIFIER,38"`, with the
current six owner-read metrics and all three recovery-list links. The exact
page still had seven List web parts, two text controls, Draft status, and no
link to the frozen snapshot file. The saved metrics and recovery links were
read before preparing a conditional update and included in its candidate content.

The separate attempt used that exact ETag and a new one-send journal. SharePoint
rejected the conditional MERGE with HTTP 423. A fresh read showed the page still
at version 0.17 with the same ETag and canvas SHA-256; the snapshot link is
absent and the page remains Draft. The REST file read reports `CheckOutType=2`
and `LockedByUser=SharePoint App`. The browser editor opened to a blank canvas
with a failed-fetch console error; the tab was returned to the read-only Draft
page. No page content, list rows, permissions, or source versions changed. Do
not retry while the native lock remains. The lock owner and release path are
not yet qualified; after the lock clears, take a fresh exact-target read and
prepare a new conditional attempt only if the current content still reconciles.

Private receipts and the separate attempt journal are under
`OWNER_LOCAL_EVIDENCE`, including
`new-page-version-1793141674599.json`,
`attempt2/send-journal.json`, and `attempt2/readback-receipt.json`. The previous
attempt journal was not replayed. AC-15 remains partial, including authenticated
restricted-principal access.

## Snapshot link saved after lock release — 28 October 2026

A subsequent exact-target read confirmed that the native lock had cleared
(`CheckOutType=2`, `LockedByUser=null`), while the draft still matched version
0.17, ETag 38 and the previously read canvas hash. A new, separate one-send
conditional MERGE then returned HTTP 204. The page advanced once to draft
version 0.18, ETag 39; no publication, list-row change, permission change, or
file-version change occurred.

Native readback verified the snapshot link and manifest digest, retained
`nativeRecoveryQualified=false` as an at-freeze statement, preserved the six
current owner-read metrics in the first text control, kept the three recovery
list links in the second control, and retained all seven List web parts and both
text controls. A fresh authenticated in-app browser read rendered “Open the
versioned recovery copy” as a link to the exact version-1.0 snapshot file; the
page still shows Draft and remains unpublished.

The first post-write verifier incorrectly looked for the AC-14 metrics in the
Frozen snapshot status text control. That receipt remains unchanged and records
the failed check. A corrected read-only verifier checks both controls and passes
all six assertions; it also identifies the mismatch explicitly. The primary
write/readback receipt is `OWNER_LOCAL_EVIDENCE`,
the separate one-send journal is `attempt3/send-journal.json`, and the corrected
verification is `attempt3/corrected-readback-verification.json`. A fresh native
read is `new-page-version-1793141844535.json`. AC-15 remains partial because
authenticated restricted-principal access and broader acceptance gates remain
open.
