# Owner-operated controlled guide — 28 October 2026

The real Workbench operator-guide pilot uses the preserved 1.10.0 guide as source.
It creates a separate proposed edition, a five-area review and an exact-revision
user decision. The user accepted `owner-1-draft-r2` for Workbench use effective
28 October 2026. This is owner authority for the Workbench guide; institutional
policy authority and issuance are separate.

## Actual operating route

1. Open the dedicated **PPG | Owner guide | Prepare review (manual, no sends)**
   native flow. Its exact private identity is retained with the pilot evidence.
2. Enter a new `GUIDE-` reference and purpose. Supply a planning date only when
   explicitly chosen; a blank remains unset. The button reads the pinned source
   twice and queues a request in its native run output. It changes no case/source.
3. In an authorised agent session, retain the actual terminal request and consume
   it with `scripts/ppg_owner_master.py consume-request`. The supplied job, source
   bytes and proposed guide must match the queued request exactly.
4. File the request, editable Markdown draft and preparation record through
   `tools/lifecycle/file_owner_guide.mjs` using the existing qualified request
   adapter and the identified separate evidence folder. Qualify actual library
   effects first. Retain a durable exclusive intent before each create-only write.
5. Review the exact proposed bytes against
   `config/lifecycle-owner-review-rubric-v1.json`. Record evidence, locators,
   severity, uncertainty and disposition for all five areas. Missing evidence,
   open findings and high/critical findings hold acceptance.
6. Present the draft and review to this user. Use `record-decision` only to record
   an actual instruction bound to the exact candidate and review hashes. Do not
   treat a stored flag or agent suggestion as a user instruction.
7. File the review, decision and controlled-master record with `fileAcceptance`.
   It checks the approved native artifact's bytes and exact file token before and
   after filing. The record links the accepted file, source, edition, effective
   date and user instruction. It grants no institutional issuance or notification.

The flow does not launch an unattended agent. The existing authorised agent session
performs preparation, review and controlled filing after the button's request.
This is a bounded guide route, not a generic self-service policy issuer. New source
or candidate bindings require owner-controlled qualification; replay cannot change
the source, purpose, date or revision behind an existing request identity.

## Commands and evidence boundaries

Use the verified repo-local Python 3.15.1. Exact private input paths, native run
exports, binding values and approval evidence remain outside Git.

```sh
.venv/bin/python scripts/ppg_owner_master.py --help
.venv/bin/python -m unittest tests.test_owner_master tests.test_lifecycle_package_selection
node --test tests/test_owner_guide_files.mjs
```

The Python command supports preparation, consumption of retained native requests,
review and recording a supplied user decision. Every output receipt is create-only:
identical replay preserves it; changed content refuses replacement. Native filing
uses server-side `overwrite=false`, downloaded byte parity and exact native tokens.
On an uncertain write, reconcile its existing identity/bytes before another attempt.
A missing proof after known completed draft creation can be recovered independently.

## Output and generation choice

The maintained source is Markdown, not a DOCX generation template. The preferred
SharePoint structured-document route was evaluated against that shape and the
existing no-premium/no-Copilot boundary. Retained exact-library Forms inspection
on 22 October did not expose a generation-capable route. That is dated scoped
evidence, not tenant-wide unavailability. This pilot reuses the maintained editable
Markdown/manual route and standard SharePoint storage. It neither invokes nor
qualifies a production Word-generation service.

Revision r1 exposed 34 broken Git PNG targets. Revision r2 retains all 34 original
frozen-release diagrams in the separate native folder, with independent download
and hash checks, while 84 reference targets resolve to the pinned Git commit.
Earlier drafts, source and frozen releases remain unchanged. Native file-history
version, source release and business edition are distinct.

## Acceptance limits

The accepted content bytes retain their reviewed draft markings. The separate
version-bound control record establishes acceptance for Workbench use; it does
not silently edit those bytes or issue an institutional policy. A subsequent
content change requires a new review and user decision. No clinical effectiveness,
whole-library completeness, other-account access, universal recovery, schedule,
permissions change or broader production migration is asserted.

[Implementation and review](../conductor/archive/ppg_policy_lifecycle_20261017/review-owner-guide-20261028.md).
