# Power Automate standards sourcing — NSQHS first

## Current scope decision — 29 October 2026

The user directs that PDFs already uploaded be assumed correct at this stage,
without comparison with publisher websites. The fresh-page check for that purpose
is removed from the plan. Preserve existing dated evidence, the failed direct
page response and the distinction between raw bytes and an extracted view as
history. This assumption does not qualify new writes or clinical applicability.

The user directed that automated website sourcing be removed from the current
delivery scope and placed on the roadmap because the sources change infrequently.
The immediate starting point is assistant-operated downloading and use of the
existing CLI to place verified material in the appropriate existing SharePoint
destination. Begin with the already-ratified one-Capture pilot; preserve exact
source, byte/hash, version and destination evidence and existing editions.

This decision supersedes the earlier requirement below that the current delivery
must include a Power Automate public-website download. It does not make a CLI
capture evidence of native flow acquisition, authorize deletion or replacement
of flows, or qualify the currently held catalogue write operations. Coordinate
with the existing native-file, catalogue and authentication owners and retain
operation-specific permission, effects, create-only, readback and recovery gates.
No Power Automate Premium entitlement is available for this workload. Existing
RSS and recovery evidence remains in its recorded scope; automated website
discovery, acquisition, merged processing and scheduling are deferred roadmap
capabilities, not completed implementations.

## Historical automated-flow outcome — deferred

Provide a qualified Power Automate route that discovers selected NSQHS sources,
retrieves publication metadata and original documents, stores traceable observations
and captures in the existing workbench, and identifies changes for review. The
external catalogue track owns publication/edition identity and tranche coverage;
the relationship track owns evidence-backed local PPG assessments. This track owns
flow acquisition, persistence/replay, source-channel reconciliation and recovery.

The [source discovery report](../../../docs/nsqhs-flow-source-discovery-20261024.md)
is the initial evidence, not a current flow-access receipt. At discovery time public HTTP/XML reads
verified RSS and sitemap endpoints; no native connector runtime was then qualified.
The [current task-level continuation](task-checklist.md) records later selected
native transport/hash and RSS persistence/resume qualification and remaining gates.
The existing on-demand standards/relationship flow checks stored records; it is
not evidence that remote-source acquisition already works. Inspect its actual
definition and the surveillance capture/comparison implementation for reuse.

## Historical automated-flow execution route — deferred

Use the existing Microsoft 365 CLI/browser-authenticated Agents Toolkit connection
and repo-local Python 3.15.1. Follow [bootstrap and harness](bootstrap-and-harness.md).
Only standard connectors are permitted: initial candidates are RSS, OneDrive for
Business and SharePoint. Exclude generic HTTP/HTTP with Entra ID, custom connectors,
Dataverse flow actions, AI Builder and Copilot dependencies. CLI management HTTP
requests are distinct from flow connector actions and must use the qualified route.

Qualify OneDrive for Business **Upload file from URL (CopyFile)** first for public
HTML/XML/PDF acquisition. Use unique staging paths and overwrite=false. Its action
can report success after 20 seconds regardless of actual upload outcome: require
bounded metadata/content readback and representation/integrity verification before
promotion or checkpoint. A documented standard label does not prove tenant/source
support. If this fails, hold that adapter and use existing CLI/manual staging for
independent catalogue work; do not silently substitute premium HTTP or claim native
acquisition complete. Office Scripts cannot fetch external URLs in Power Automate.
Any standard-only parser/hash helper must be separately qualified on supplied data.

## Delivery scope

### Early usable increment: selected publication acquisition

After a minimal shared identity/destination contract, qualify a manual web-triggered
flow against one selected official NSQHS publication page and its linked document.
Reuse an exact retained capture if it is already qualified; still prove the flow's
actual read/store/readback path with a selected representative source. Store
metadata observations and verified raw bytes in the existing approved library and
records. Prove unchanged replay before expanding batch size.

Use bounded allowlisted source records as inputs, not arbitrary user-supplied URLs.
Resolve relative links against the inspected official page. Redirects must remain
within explicitly qualified publisher/download bindings; unexpected destinations,
login/challenge/error pages, wrong identity or wrong representation remain held.
Record publication/edition IDs supplied by the catalogue contract, source URL,
final URL, capture time, response metadata, representation, content hash and run ID.
Preserve publisher assertions separately from derived metadata and human corrections.

Choose supported parsing and hashing operations using actual connector capabilities.
Do not assume arbitrary HTML is valid XML or that a cloud expression can calculate
every required digest. Reuse qualified helpers where available; any new helper
needs an explicit runtime/owner/capability decision and actual invocation proof.
Development CLI may generate and validate definitions, but routine operation must
remain available through the supported web route. A manual uploader is a fallback,
not evidence that a remote acquisition flow is complete.

### Bounded discovery and reconciliation

Use the Commission's selected official indexes/resource/advisory pages as the
authoritative collection context. Add the verified RSS feed and XML sitemap as
complementary discovery routes:

- RSS: observed site-wide feed has ten items and non-sequential publication dates.
  Evaluate List all RSS feed items with persistent GUID/content reconciliation;
  do not rely solely on an increasing pubDate trigger or treat the feed as complete.
- Sitemap: inspect the index and each required child page with pagination/count
  accounting. Use configured NSQHS/resource/advisory scope, not unrestricted crawling.
  lastmod is a discovery hint, not an edition/effective date or withdrawal decision.
- HTML collections: use tested selectors/structured extraction and explicit
  completeness checks. Parsing failures and layout changes must remain visible.
- Linked PDFs/HTML originals: retain exact source bytes with publication/edition
  associations. Changed bytes at the same URL become new observations; previous
  editions and captures are preserved.

Keep discovery observations in existing staging/evidence structures until validated.
A newly discovered URL does not establish publication identity or local applicability.
Use durable deduplication across RSS, sitemap and HTML signals; retain all originating
evidence without creating duplicate publications or review leads.

### Conditional sources

Public newsletter archives can supply supplementary signals. An incoming-email
adapter is conditional on an explicitly selected mailbox/folder, permitted connection
and subscription scope; no subscription enrolment, mail connection or outgoing email
is commissioned by this plan. No standards API/CSV/full-content XML export has been
verified. Record those channels as conditional and add an adapter only after a real
endpoint/schema/coverage need is established; they do not block the core flow route.

### Persistence, concurrency and recovery

Assign one writer per native target/field set. The catalogue writer owns promotion
of reconciled publication identity/edition records; the flow may write only the
agreed observations/captures or explicitly assigned fields. A run ledger records
source/tranche IDs, definition version, input manifest, request/result, stored item
IDs/versions, verification outcome and checkpoint. Reuse existing records where
equivalent; add no parallel identity registry or general-purpose ingestion framework.

Use create-or-reconcile keys bound to publication, edition assertion, source and
capture identity as appropriate. Query uncertain creates before retrying. Conditional
updates preserve changed human records. Checkpoint after complete verified persistence,
with partial failures visible and resumable. Overlapping runs must not create duplicates
or overwrite each other. Do not retry native mutations through a test runner.

Distinguish transport failure, missing listing, metadata change, moved URL, new
edition claim, changed bytes and unchanged source. Compare against retained prior
observations; propose affected-PPG review leads through existing relationships without
automatically accepting applicability or replacing accepted baselines/decisions.

## Native qualification and acceptance

Core completion requires all of the following:

1. Current exact flow ownership, connections, source endpoints, destination access,
   connector entitlement/DLP and parsing/hash/storage limits are read back. A standard
   connector label or public browser response alone is insufficient. Record concrete
   unsupported operations and choose the simplest supported route without new consent,
   licence purchase, settings changes or replacing an in-flight owner/runtime.
2. Intended native definitions and connection references match the reviewed saved
   implementation. Existing flows retain identity where reused. New owned flows begin
   stopped for inspection; inspect direct/indirect email and alert paths before any run.
   No unapproved outbound delivery is enabled.
3. A real on-demand run retrieves selected NSQHS metadata and original document,
   stores them, and produces exact native readback plus downloaded-byte verification,
   working links and complete provenance. Run success alone is not output proof.
4. RSS, sitemap and selected authoritative-index routes each have bounded actual
   retrieval/parse evidence and complete selected-scope accounting. Deduplication and
   missing-feed-item backstop are tested; no whole-site completeness is inferred from
   the first child map or the short RSS response.
5. Replay, concurrent claim/conditional conflict, interrupted persistence, old-dated
   edited feed item, feed truncation, failed child-map retrieval, HTML layout failure,
   redirects, error-as-HTTP200 and same-URL changed bytes have focused evidence.
   Fixtures may prove failure handling, explicitly distinguished from live outcomes.
6. Metadata/capture manifests and native records reconcile for the selected proof
   cohort. The catalogue owner can consume the output; the relationship route can
   follow its exact evidence links. Broader tranche population remains accounted
   under the catalogue track, not duplicated as flow acceptance.
7. Exported definitions, bindings references, manifests, checkpoints and captured
   evidence recover into an isolated qualified target. A bounded replay is verified;
   secrets stay outside exported source. Web operator instructions are exercised.
8. Completion states on-demand flow qualification separately from scheduled operation,
   full catalogue coverage and human applicability. No scheduled operation is claimed
   without actual scheduled-run evidence; absence of a schedule does not block the
   explicitly commissioned on-demand acquisition capability.

## Boundaries

Local bootstrap and harness setup is implemented. Native acquisition implementation
has started: selected combined transport/hash execution and subsequent CLI association
persistence/replay have evidence; full producer integration, web operation, discovery
coverage and isolated native restore remain incomplete. See [numbered tasks](task-checklist.md).
No emails, external messages, subscriptions, permission/billing changes, clinical
approval or replacement of issued documents. Scheduled activation remains a later
selected operation after on-demand reliability, cadence and limits are qualified.
Preserve all original source editions, native history, existing owners and unrelated
active work. Keep real records, tenant IDs and detailed receipts private.

Use repo-local Python 3.15 at the newest qualified patch (currently 3.15.1), verify
the actual interpreter, and follow targeted test/cache rules. No global retries,
blanket coverage threshold or extra phase approval ceremony. Generated Word reports
are optional consumers; if introduced, evaluate the preferred SharePoint structured
document route against the explicit no-Copilot/no-premium constraint first; retain
existing supported outputs if it requires excluded capabilities. No new helper or custom application solely for this plan.

## Accreditation interface — 24 October 2026

FS-02 binds the [shared identity contract](../../tracks/ppg_accreditation_evidence_20261024/identity-and-relationships.md)
after AC-01/EC-02's minimal compatibility slice. Preserve publication/edition/capture
IDs and source observations so the accreditation requirement hierarchy can cite
exact originals. FS-04 remains a one-source capability proof; full NSQHS acquisition
uses the [separate completeness contract](../../tracks/ppg_accreditation_evidence_20261024/nsqhs-completeness.md)
through EC's corpus manifest. Standard-only adapters may later accept PMAQ sources
after source-specific qualification; no hard-coded NSQHS-only identity or duplicate
pipeline is required. Source discovery never creates accepted assessment outcomes.
