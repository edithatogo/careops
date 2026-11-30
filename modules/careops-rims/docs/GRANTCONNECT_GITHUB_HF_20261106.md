# GrantConnect GitHub → Hugging Face handoff — 6 November 2026

Status: implementation packet prepared; remote deployment and archive publication
remain blocked. No GitHub/HF write, source publication, native flow creation,
activation, mailbox subscription, send or schedule change occurred. RMD-05 remains
pending for the natural 1 December occurrence.

## Selected resource alignment

| Resource | Disposition |
|---|---|
| Existing private `edithatogo/careops` | Suitable candidate orchestration host following the user's suggestion; no new repository. Current dirty checkout is untouched; integrate only the scoped packet through its existing integrator. |
| Existing public RIMS/CareOps-RIMS source repositories | Source templates only; no QH records, mailbox content, credentials or native receipts. No broad reconciliation-branch push. |
| HF dataset | Stores original public RSS XML plus content-addressed completion manifest. Exact existing target not yet selected/qualified; no dataset created. |
| HF collection | Discovery grouping of the dataset, rather than file storage. Existing Policy AUS collection describes MBS/PBS evidence; do not silently broaden it. Dataset Estate Catalog is a registry/view collection. Resolve placement through that existing estate registry. |
| Existing QH SharePoint archive/ready folder | Remains the private staging and canonical Power Automate intake surface. Reuse existing ready producer/consumer, register, history reader and relevance exclusions. |
| Incoming newsletter capture | Separate private QH transport preparation; see the [newsletter design](NEWSLETTER_CAPTURE_DESIGN_20261106.md). Initial scope GrantConnect notices; other previously deferred newsletters stay deferred absent new selection. |

No additional dashboard or SharePoint list is selected. The newsletter implementation
requires qualifying reuse of an existing ledger/folder before deployment; it does
not silently commission another list or repurpose the outgoing delivery ledger.

## Concrete implementation packet

- `scripts/grantconnect_hf_archive.py`: validates bounded RSS, official links,
  unique GUIDs, observed timestamp and explicit rights-reference input. Original
  bytes are preserved; the manifest records SHA-256, byte count, item count,
  key-set hash, timestamp and returned-feed-only coverage. Observation identity
  includes metadata, so later observations of the same bytes remain distinct.
- `deploy/grantconnect/archive-github.yml`: manual-only workflow candidate for
  CareOps, not an installed workflow. Needs the companion script at the specified
  path. Selects one ancestor commit's fixed `archive-intake/grantconnect/source.xml`
  path; no arbitrary URL, mailbox source, cron or new upstream scraper. Python
  3.15.1 is verified at runtime; the installed local HF SDK version 2.4.0 is used.
- Publisher uses an existing exact dataset already in the selected collection;
  no repository/collection creation or membership change. One parent-commit-bound
  commit contains XML and completion manifest. Every file is downloaded at the
  resulting immutable revision and byte-compared. Exact duplicates are verified
  and skipped; partial generations and differing bytes stop. An uncertain commit
  requires read-only reconciliation before any subsequent dispatch. No automatic
  workflow mutation retry is configured.

The rights URL is provenance supplied by the operator, not automatic legal
validation. Public redistribution must have its actual source terms/attribution
retained before staging into a public dataset. QH registry/review/exclusion data,
newsletter MIME, attachments, cookies and private evidence never enter this packet.

## Power Automate sourcing decision

Prefer **immutable HF generation → qualified CLI bridge → existing SharePoint
ready file → existing Power Automate consumer**. The bridge downloads the manifest
and XML at the same exact HF commit, verifies bytes/count/key set, and feeds the
accepted GrantConnect projection/reconciliation producer. Native current values,
ETags and exclusions still control admission. Write the ready file only after
complete validation. Do not submit a raw unversioned bootstrap over existing rows,
use source absence as deletion, or overwrite relevance decisions.

This reuses the accepted single list writer and [standard SharePoint connector](https://learn.microsoft.com/en-us/connectors/sharepointonline/).
It avoids adding a premium HTTP/custom HF connector or exposing QH credentials to
GitHub. Initial CLI staging can be manual; unattended bridge execution is not
commissioned by this packet. It is an additional explicit residual, not a claim
that existing ready-file consumer acceptance proves HF retrieval.

A direct HF HTTP action is shorter in appearance but requires separate connector,
licensing/DLP, exact-target and recovery qualification. A GitHub Actions runner
must not gain QH credentials merely to avoid the bridge. Reuse existing qualified
private execution if later commissioned. See official [HF upload guidance](https://huggingface.co/docs/huggingface_hub/guides/upload)
and [collection guidance](https://huggingface.co/docs/huggingface_hub/guides/collections).

## Current exact blockers and next operations

| Gate | Current evidence | Next useful operation |
|---|---|---|
| HF publishing credential | Connected HF workload reports read-only scopes; local HF CLI signed out. Secret-name inspection found no repository secrets in CareOps, CareOps-RIMS, CareOps-Sim or RIMS. Existing NZ-specific archive secret remains untouched. | Establish the intended existing scoped HF write workload/secret in CareOps, without copying another workload's credential. |
| Exact destination | Existing collection descriptions inspected; no GrantConnect target qualified. | Resolve dataset and collection against the existing estate registry; retain exact IDs as deployment variables. |
| Source redistribution | Retained genuine RSS has 122 items / 185,702 bytes; source SHA-256 is retained privately. Official terms endpoint returned 403 in this bounded check. Secondary descriptions are not rights qualification. | Retain official applicable terms/attribution before public publication; no invented CC licence. |
| Fresh unattended acquisition | Accepted earlier CLI/Flow/GitHub 403 evidence reused. | Use a genuine permitted captured source for bootstrap. GitHub→HF does not itself solve source retrieval; reopen only on changed supported access evidence. |
| CareOps source integration | Existing checkout has active dirty work; no changes made there. | Integrator takes these two scoped source files into an isolated CareOps branch, preserving hooks and unrelated work. |
| HF → ready bridge | Existing ready consumer accepted; HF reader/bridge not implemented or qualified. | After exact target exists, add bounded immutable download/hash verification and reuse version-bound producer; no second register writer. |
| Newsletter runtime | Installed Outlook/SharePoint operation input schemas retained by parallel lane; no exact genuine message/complete attachment response qualified. Graph connector currently has no signed-in account, a client-specific observation only. | Reuse existing QH Outlook workload to qualify one genuine notice and existing archive/ledger, then bind the stopped capture; no generic Graph login or activation. |

## Verification and ownership

Python 3.15.1 verified. Thirteen focused synthetic checks pass (four archive and
nine newsletter); publisher `--help` and compile checks pass. Installed HF SDK
`create_commit` signature and real public collection item shape were read back.
The retained genuine 122-item / 185,702-byte XML was also prepared and hashed
privately; original capture integrity reconciles. Its rights status remains
unverified and nothing was uploaded. Project validation passes 446 checks;
web-first and Conductor structure checks pass. Required full discovery ran
2,598 tests (22 capability skips), with the one previously documented `docx`
import error in the unchanged monthly-document test. No full-suite green is
claimed; do not install/replace the shared runtime to mask that existing gap.
Private log: `private/ops/grantconnect-github-hf-20261106/unit-discovery.log`.
No native publication, deduplication, mailbox capture, unattended acquisition or
HF-to-SharePoint runtime acceptance is claimed by these local checks.

Owner: chat `01a1a944-3a20-75a1-b8a1-7da8910be886`, isolated checkout
`<workspace>/GitHub/RIMS/flow-conductor-reconciliation-20261105`, branch
`codex/flow-conductor-reconciliation-20261105`. Own scope: new archive packet,
parallel newsletter source and this scoped Conductor reconciliation. Private
discovery receipts: `private/ops/grantconnect-github-hf-20261106/` and
`private/ops/newsletter-capture-20261106/`. No native operation is in flight.
Other CareOps and source owners retain their assignments. WHO D2 runtime remains
accepted; source access and D3 admission are not reopened or marked complete.
