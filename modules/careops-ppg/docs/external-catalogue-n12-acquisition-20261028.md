# N12 accepted-cohort acquisition — 28 October 2026

N12 remains **partial**. The accepted N11 matrix is unchanged: 69 targets, comprising 44 HTML, 22 PDF and three DOCX representations. All 81 no-retrieval decisions remain in force. No native records or files were changed in this run; no authentication renewal, permission change, subscription change or email was performed.

## Demonstrated progress

| Scope | Result |
| --- | --- |
| N11 predecessor | Accepted gate and exact matrix hash verified; 69 unique targets reconciled |
| Existing native originals | 65/65 exact-file metadata/body/metadata readbacks; stable native pins and expected bytes/hash |
| Existing catalogue associations | 65/65 Capture records match publication, source URL, bytes and hash |
| Representation checks | 43 existing HTML pages and 22 existing PDF signatures checked; original bytes preserved |
| Missing originals | Four official HTTP 200 acquisitions retained locally: one HTML and three DOCX |
| New-file native persistence | 0/4; all four held before any create attempt |
| Source retrieval failures | Zero in the four-target run |
| Editions | Accepted target associations remain 23 evidenced and 46 explicitly unverified; no edition inferred or new association persisted |
| Native writes | Zero |

The four new originals are the governing-body attestation template offered with Fact Sheet 7, the NSQHS resource landing page, the paper-based medication-chart assessor checklist and the Accreditation Workbook addendum. Publisher-offered download relationships are preserved: a companion template is not asserted to be textually equivalent to a PDF. A copyright year, URL, placeholder date or mention of another framework's edition does not resolve an unknown edition.

Originals have content-addressed filenames and retained request/final URL, observed headers, retrieval time, redirect chain, byte count and SHA-256. DOCX checks inspect package structure, main content type, bounded XML, bibliographic metadata and licence statements without executing or altering the files. HTML checks inspect document/headings and reject obvious sign-in/error/challenge pages. PDF checks establish the expected signature, not complete PDF structural validity or clinical correctness. These checks do not establish clinical applicability, obligation strength or accreditation acceptance.

## Exact persistence hold

The existing List mutation guard refused the **document library** with `UNKNOWN_EFFECTS_SURFACE`: it expects 11 first-party realtime handlers; the library exposes 17. The additional observed handlers are:

| Receiver | Event type | Assembly/class family |
| --- | --- | --- |
| TaxonomyItemSynchronousAddedEventReceiver | 1 | Microsoft.SharePoint.Taxonomy / TaxonomyItemEventReceiver |
| TaxonomyItemUpdatingEventReceiver | 2 | Microsoft.SharePoint.Taxonomy / TaxonomyItemEventReceiver |
| OneNoteItemAddedEventReceiver | 10001 | Microsoft.SharePoint / SPOneNoteItemEventReceiver |
| Content Following Item Updated Event Receiver 101 | 10002 | Microsoft.Office.Server.UserProfiles / ContentFollowingItemEventReceiver |
| OneNoteItemUpdatedEventReceiver | 10002 | Microsoft.SharePoint / SPOneNoteItemEventReceiver |
| OneNoteItemDeletedEventReceiver | 10003 | Microsoft.SharePoint / SPOneNoteItemEventReceiver |

These handlers have observed Microsoft assembly identities and no remote receiver URL. That observation alone does not qualify their complete mutation effects. The current guard was preserved; none was filtered out, disabled or whitelisted to obtain a pass. This was an application guard rejection, not an automatic approval review rejection or a demonstrated permissions denial.

Corroborating read-only inspection found no library Rules, no observed alert targeting this library and no relevant file triggers among 33 accessible active flow definitions (91 accessible flows, 35 GETs). This is the recorded accessible Default personal/team solution/non-solution scope, not a tenant-wide guarantee. The separate catalogue List passed its own short-lived effects qualification; that does not qualify uploads to a different native object. Qualifications expire and must be refreshed before any write.

## Required continuation

1. Qualify the exact document-library baseline and mutation behavior through the existing supported effects/writer route. Retain the List guard and the no-email boundary. Additional platform receivers need evidence and focused negative tests, not a blanket Microsoft-assembly allowlist. If effects cannot be qualified, retain the upload hold.
2. Reuse the four retained originals, checking their hashes against these receipts. Before create, reconcile the exact native filename to handle intervening work. Use the existing create-only writer and one-send journal; do not retry an uncertain mutation.
3. Save the four missing original files and supported Capture/provenance associations. Preserve existing records/human edits. Keep accepted edition links and explicit null-edition uncertainty traceable without rewriting historical assertions silently.
4. Read back every newly saved file and metadata association, verify bytes, native identifiers, final URL/provenance, rights/access and exact edition/uncertainty associations; prove unchanged replay creates nothing. Reconcile all 69 targets and record any held or failed target.
5. Leave N15, Milestone B and N16 open pending their own recovery and acceptance evidence. Current CLI operator access to 65 existing files is not proof of all web paths, new-file access or full-set restoration.

## Evidence and tests

Private evidence directory: `.local/ec08-n12-accepted-cohort-20261028-v1/`.

- `predecessor-proof.json` and `native-preimage.json`: exact accepted matrix and current catalogue export.
- `existing-file-readback.jsonl` / `.json`, `existing-bytes/`: all 65 fresh native file checks.
- `source-acquisition-receipts.jsonl`, `source-acquisition-results.json`, content-addressed originals: the four official downloads.
- `library-effects/observations.json`, `source-effects/qualification.json`, `flow-inspection/`: exact effects observations and separate catalogue qualification. Contains private binding material; do not publish these files.
- `cohort-reconciliation.json`: one row for every target, all 81 protected source IDs, demonstrated results and explicit save holds.
- `summary.json`: counts, scope and next operation.

Repo-local Python **3.15.1**: `tests.test_external_acquisition` passes all **11 tests**, including malformed/wrong representation, unsafe DOCX package and explicit-unknown-edition cases. These focused tests are not native save, replay, recovery or production acceptance.
