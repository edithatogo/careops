> **Archived closeout — 29 October 2026:** The user accepted completion of the bounded one-Capture assisted no-write pilot. Existing source and native evidence remains dated. Future-write qualification and automated website sourcing are unimplemented follow-on work on the [roadmap](../../../docs/roadmap.md#power-automate-sourcing-follow-on--deferred). Already-uploaded PDFs are assumed correct at this stage without website comparison; this is not clinical or source-authority acceptance. The original task statuses below are preserved as historical evidence.

# Assisted one-Capture sourcing procedure

This is the current FS-11 working procedure for the user-ratified NSQHS
one-Capture pilot. Automated website sourcing is deferred. The existing no-write
pilot procedure has been reviewed; the open gates in the
[task checklist](task-checklist.md) must still be resolved before claiming
broader operational acceptance or conducting a new write.

1. For an already uploaded PDF, follow the user's current instruction to assume
   it is correct without comparing it with the publisher website. Preserve its
   existing Capture and prior versions; this is an assumption, not evidence of
   clinical applicability. For a newly commissioned acquisition, use the
   separately agreed scope and [FS-02 contract](fs02-contract.md).
2. If a new acquisition is commissioned, obtain source bytes with the existing
   bounded CLI route. Record the requested
   URL, observation time, status, content type, redirects or their absence,
   size and SHA-256 in a private receipt. Retain original bytes privately.
   Validate the representation with the existing
   `scripts.ppg_external_acquisition.validate_representation_bytes` helper;
   for the selected HTML shape use
   `scripts.ppg_page_link_guard.parse_selected_publication`, which supplies the
   exact full heading to the discovery parser rather than the flow's shorter
   title substring. This is an offline shape check, not source authentication.
   Reject challenge/error pages and unexpected or empty content. If a request
   is challenged, retain the specific hold and do not bypass it or retry it
   unchanged. The 29 October PDF's existing checks remain historical evidence;
   no fresh snapshot or website comparison is required for already uploaded PDFs
   at this stage. An extracted view is not raw-page or hash evidence.
3. Coordinate with the existing native-file and authentication owners before
   accessing the shared session. Use the retained qualified client and exact
   original binding. Reuse already uploaded PDFs without requiring a new source
   comparison. Retained metadata/content/metadata receipts record file identity,
   path, version, ETag, byte length and SHA-256 where previously checked; the
   29 October original may be reused without another upload.
   If the identity, metadata or bytes differ, stop and reconcile with the owner;
   preserve the prior original and do not overwrite it.
4. Reconcile the existing Capture and consumer through the catalogue owner's
   read-only route. Verify exact publication/edition/Capture joins, selected URL,
   hash and current status against the contract and retained native receipt.
   Do not turn a byte match into an identity decision or a catalogue update.
5. Verify duplicate-free reuse or replay from the existing exact evidence. Any
   necessary new write requires its own qualified exact destination, permission,
   effects, collision and recovery checks; the catalogue mutation hold remains.
   Do not retry an uncertain mutation or use another client to bypass a denial.
6. Record the outcome, residual source and consumer gaps, and independent review
   in FS-11 at task level. A prepared guide, retained PDF or successful read alone
   does not establish end-to-end acceptance. No schedule, flow activation,
   notification or clinical promotion is implied.
