# GrantConnect incoming-notice transport preparation — 6 November 2026

The selected scope is incoming GrantConnect notices in the existing QH mailbox
and QH source archive. CSIRO SME Connect, Advance Queensland and business.gov.au
remain deferred. This increment prepares capture and reconciliation; it does not
claim that a message has been retrieved or archived, or that an operational
capture flow has been deployed. Existing schedules and RMD-05's pending
1 December checkpoint are unchanged.

`scripts/funding_newsletter_capture.py` supplies three small offline operations:
`build_plan(context)`, `prepare_capture(plan, message)` and
`reconcile_capture(candidate, archive_readbacks, existing_manifest=None)`.
It also supplies `build_qualification_flow(context, message_id, attachment_ids)`:
a Stopped, manual, exact-message **read qualification candidate**, with secure
inputs/outputs and no retries or archive/mailbox mutations. It is not the
production capture flow. No real message, sender address, mailbox, connection or
site identifier is embedded in source. Tests contain synthetic metadata only.

## Connector metadata actually checked

Read-only installed FlowAgent `get_connector` and `get_operation_details` calls
succeeded on 6 November. Private receipts are under
`private/ops/newsletter-capture-20261106/`:

- `GetEmailV2`: `messageId`, optional `mailboxAddress`, `includeAttachments`,
  `internetMessageId` and sensitivity-label controls.
- `ExportEmail_V2`: `messageId`, optional `mailboxAddress`.
- `GetAttachment_V2`: `messageId`, `attachmentId`, optional `mailboxAddress`
  and sensitivity-label controls.
- `OnNewEmailV3`: folder, sender and recipient filters and attachment controls.
- SharePoint `CreateFile`: `dataset`, `folderPath`, `name`, `body`.

These are `OpenApiConnection` input schemas. This metadata response does not
provide the original-MIME binary response shape, complete attachment enumeration
or paging guarantees, folder-membership output, archive create-if-absent semantics
or native permissions. No incoming trigger or subscription was created. Existing
accepted standard Outlook/SharePoint connection envelope conventions are reused;
outgoing-mail success does not prove incoming-message or export permission.

## Exact-target preparation and durable replay

The private context pins the tenant reference, mailbox, folder, existing site,
archive root, ledger and existing logical connections. Exact sender allowlist
entries require evidence from a genuine incoming notice; there are no guessed
GrantConnect addresses, domains or subject rules. Context operation-receipt
SHA-256 values identify frozen evidence; the Python module cannot attest the
truth or adequacy of supplied evidence. The native owner must qualify it first.
A sender match routes capture only and never authenticates grant content.

A capture key hashes the tenant reference, lower-case mailbox and exact Internet
Message-ID. The native provider message ID and received UTC remain in provenance.
Missing identifiers or incomplete metadata stop preparation; there is no weak
subject/date fallback. A move preserves the identity key but changes the context
and therefore requires explicit reconciliation against any existing manifest.

The native flow must obtain a unique durable ledger claim before writing, with
one serial worker, and conditionally commit using the claimed version/ETag.
Archive destinations derive from the capture key and attachment-ID hash. Original
attachment names and inline/content-ID metadata remain provenance, never paths.
Original MIME and every file attachment, including inline attachments, must have
original-byte hashes/lengths and native provenance. Reference/item attachments,
unknown completeness, unsupported protected content and missing provenance stop
capture rather than silently dropping material. Provider retrieval timestamps,
rights/sensitivity decisions and exact operation/run references belong in the
private native evidence record; they do not authorise public redistribution.

The final reconciliation requires one exact native archive readback per blob,
matching hash and byte length. It rejects missing, extra, duplicate or changed
receipts. An identical existing manifest produces `reuse`; a conflict stops.
Python reconciliation is a pure comparison of supplied metadata, not a native
write or independent native proof. `native_verified` stays false. An uncertain
claim or partial archive stays pending for bounded exact-key reconciliation;
never overwrite an original or automatically repeat a mutation after a timeout.

## Native deployment prerequisites and next operation

1. Native owner selects one genuine existing GrantConnect notice and records the
   exact mailbox/folder/message/Internet Message-ID and sender evidence in the QH
   archive, subject to existing access and sensitivity restrictions. Freeze the
   exact connection references and allowed target before any deployment.
2. Review the Stopped manual read qualification candidate against the operation
   receipts. Qualify exact-message read, original MIME export, attachment-list
   completeness/paging, file/inline attachment download, protected-message behavior
   and original binary representation on that selected message. A separately
   authorised native invocation is required; none occurred in this increment.
3. Qualify the existing QH archive target and ledger schema: unique capture key,
   create-if-absent claim, conditional update, no-overwrite file creation,
   permissions/versioning, original-byte hash/length readback and a recovery path
   for a claim that outlives its worker. Ordinary `CreateFile` metadata alone does
   not prove these guarantees. Do not repurpose the outgoing delivery ledger
   without its current owner's scope/compatibility evidence.
4. Bind the proven response fields to the offline contract and assemble the
   stopped production flow using the frozen accepted operation schemas. A missing
   folder or attachment-completeness field remains a specific qualification gap;
   do not guess output property names or rely on a subject filter.
5. Separately authorise a bounded capture commissioning and replay: retain the
   complete original and attachment hashes, manifest, conditional ledger receipt,
   duplicate no-write proof, and interrupted-run reconciliation. Native capture
   acceptance, unattended trigger activation and future natural execution remain
   separate. No automatic subscriptions, schedules or activation are included.

Private metadata, bodies, MIME, attachments and native receipts stay in QH. No
newsletter content or capture manifest goes to GitHub or Hugging Face. Public
GrantConnect source-archive work is a distinct lane with its own rights boundary.
The mechanism performs no eligibility, ranking, interpretation, registration,
mailbox moves/deletion, external forwarding, message sending or opportunity/model
admission.

## Focused verification

Repo-local `.venv/bin/python --version` reported Python 3.15.1.
`.venv/bin/python -m unittest tests.test_funding_newsletter_capture -v` passed
nine synthetic tests covering exact scope, complete metadata, unsupported
attachments, private-content field rejection, immutable destinations, hash/length
readback, durable replay/conflicts and the stopped read-only candidate. Integration
milestone checks remain with the repository integrator; these tests prove no
native mailbox, archive, deployment, runtime or scheduled outcome.
