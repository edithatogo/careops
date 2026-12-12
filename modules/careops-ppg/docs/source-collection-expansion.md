> Scope update, 31 October 2026: cross-tenant recovery is removed from commissioned scope. Clean same-tenant recovery remains supported; Power BI stays on the roadmap. Historical statements below retain their original dates. See [commissioning](product-commissioning.md).

# PPG source collection expansion

30 October 2026. Current total: fourteen qualified collectors, sixteen source channels,
five destination lists. Commission adoption and the reusable source-module
installer are delivered; see [installation](source-installation.md).

The original expansion below delivered eleven native collectors. Eight
TGA RSS collectors and one internal SharePoint collector are enabled daily at
07:00 Brisbane; two newsletter arrival collectors now have verified folder routing and are enabled. Existing
Commission RSS service is preserved; this increment has not changed its schedule
or native definition. Cross-tenant recovery stays deferred.

## Reuse and behaviour

`config/source-update-channels.json` contains nine RSS profiles (Commission and
eight non-aggregate TGA feeds), plus two QH newsletter profiles qualified against genuine original messages. The broader [channel catalogue](source-update-channel-catalogue.md)
keeps missing senders, subscriptions, endpoints and current activity explicit.
All collectors belong to PPG. Separate operational staging datasets are acceptable;
they are not separate products and are not created until an input is qualified.

The generator parameterises publisher, channel name, feed URL, fallback URL and
allowed link hosts. Private bindings supply connections, destination, folder,
verified senders and a subject selector. Names use
`PPG | Source updates | Publisher | Channel | Type`; content version is 1.1.0.0.
Newsletter profiles contain candidate public hosts only: qualify their exact
links and add internal hosts in the private source configuration when justified.
Unknown redirect hosts are not silently accepted or followed.

Deduplication uses a source-specific ChannelKey and stable publisher identity.
The Commission profile alone retains the existing `rss` namespace and observation
shape to address historical leads without rewriting them. Empty IDs fall back to
a link (RSS) or message ID (email); missing/oversized identities fail visibly.
Unchanged observations create nothing; changed observations append a new lead.
Human processing state and older observations are never overwritten. One flow
owns each source namespace; concurrency one is per flow, not a global lock.
Do not activate both a manual qualifier and an arrival/scheduled collector for the
same source, or both aggregate and individual overlapping TGA alert feeds.

Email receipt time is `receivedAt`; `publishedAt` stays unknown until the publisher
provides it. Subject selectors exclude replies/forwards. The manual newsletter
qualifier reads one exact existing message through the retained standard Outlook
HTTP operation and checks its sender; it sends, moves and marks nothing.
The arrival definition uses the standard folder-bound OnNewEmailV3 trigger.
Folder delivery is a separate requirement: creating a folder does not route mail.
No filing rules or subscriptions are created implicitly.

The unchanged serial append writer records failures in the destination and fails
the run. A destination outage may prevent that error record; native failed-run
history remains the fallback. Reads must be complete before deduplication; no
checkpoint advances on partial retrieval. Mutation retries remain disabled.

## CLI

Use repo-local Python 3.15.1. Keep generated definitions and manifests private.
A prepared definition always starts stopped; generation does not deploy it.

```sh
.venv/bin/python scripts/ppg_source_update_flows.py \
  --channel rss --source-key tga-safety-alerts \
  --binding .local/qualified-rss-binding.json \
  --output .local/tga-safety-alerts-stopped.json \
  --manifest .local/tga-safety-alerts-manifest.json \
  --source-commit "$(git rev-parse HEAD)"
```

Use `--source private-source.json` instead of `--source-key` for a qualified
newsletter profile with internal link hosts. Its binding requires `subjectContains`
and exact `senders`, `folderId`, `outlook`, `sharepoint`, `site` and `listId`.
For a manual original-message qualification add `--manual` and private `messageId`.
The manifest binds source commit, configuration and definition/connection hashes;
it deliberately sets native and runtime verification false. Retain native IDs,
readback, runs and final activation separately in private deployment evidence.
Outputs refuse overwrite and are created with mode 0600.

## Native continuation and ALM

Use the existing qualified CLI adapters and one-send journals. Resolve an existing
flow by the exact private ID/name before creating another; reconcile an uncertain
send before retrying. Save stopped, suppress owner failure alerts and read back
actual definitions, bindings and alert state before any run. Qualify one collection
and unchanged replay; read destination records before switching to the daily
07:00 Brisbane recurrence or qualified newsletter arrival. Keep unqualified flows
off. No test emails, subscriptions, notification actions or automatic decisions.

The eleven new collectors were adopted into the existing the deployment's PPG solution
solution through its supported Add existing / Outside Dataverse operation. PAC
confirmed their workflow rows and exported all eleven definitions with solution
connection references. Native flow identities, definitions, enabled/stopped states
and alerts-Off settings were unchanged after adoption. The existing solution is
0.1.0.0; collector definition contentVersion is 1.1.0.0. The original Commission,
newsletter guard and METEOR definitions remain preserved outside this adoption.
Five Text environment variables now supply the lead site/list, newsletter folder
and internal source site/list across all eleven collectors. Native resolved
definitions preserve the earlier behavior; effective values and exports remain private. No pipeline or new
environment was created. The private solution export contains tenant bindings;
it must not be published or treated as a clean portable deployment package.

The qualified CLI alert suppression operation is POST to the exact flow's
`unsubscribeFlowFailureAlerts?api-version=2016-11-01`, followed by a flow read
confirming `flowFailureAlertSubscribed=false`. A create payload's false flag was
not sufficient. Reuse the existing authenticated client and one-send journal.

## Evidence and remaining work

Focused tests cover source isolation, unchanged/changed observations, empty IDs,
partial query refusal, sender/subject bindings, received/publication separation,
manual read-only qualification, no-send actions and manifest fingerprints.
Native collection created 352 TGA leads, two newsletter leads and 62 internal
patient-safety notice leads: 416 new observations, plus the existing 10 Commission
leads. Each source passed unchanged replay with zero creates. Internal observations
retain stable item GUID, modification time and source version. The source register
was read only. Newsletter collection retains original-message metadata and verified
publisher links, not attachment content or a claim of full issue extraction.

The original newsletter messages are outside the dedicated Policy newsletters
folder. No subscription, historical message move or test email was performed.
Two narrow sender-and-subject routing rules now precede the existing broad sender
rules, excluding replies/forwards. All 315 earlier rules remain preserved except
expected sequence shifts. Both arrival triggers are enabled. Natural arrival and the next natural daily
schedule are separate, not yet evidenced acceptance conditions.

Permission-trimmed searches found a usable internal patient-safety register.
Exact newsletter searches did not verify equivalent structured internal newsletters;
zero search hits do not prove absence. A promising committee library read returned
HTTP 500 and remains unresolved. The register's category and description fields
were inspected before binding; its Title field was empty. An earlier empty-selector
run and an intermediate partial destination snapshot are retained as history, not
qualification. The terminal baseline and final replay contain 62 unchanged records.

API/download sources retain the exact individual dependencies in the catalogue;
historical/static archives remain reference-only. No premium workaround is enabled.
Cross-tenant recovery stays deferred.

## Delivery receipts

Reusable definitions/configuration and fictional fixtures merged in
[careops-ppg PR 76](https://github.com/edithatogo/careops-ppg/pull/76), merge commit
`e05243e8d676d1c7959984c92cf3d2d0b2e3a176`. Fourteen focused tests passed on
repo-local Python 3.15.1; required GitHub checks passed. Private journals, native
readbacks, deployment manifest and solution export are retained under
`.local/source-expansion-20261030/`. The original 22 unfinished paths are preserved.


## Environment conversion and routing closeout — 30 October 2026

Five native solution environment-variable definitions were created and exported
with all eleven collectors. PAC imported only owned collector components; exact
native readback resolved parameter expressions to the prior definitions and all
eleven resumed Started with alerts Off. The initial package import failed before
changing any definition; exact readback confirmed that before the repaired import.
No unrelated solution flow was included in the conversion package.

TGA shortages and the internal patient-safety collector succeeded with the
converted Scheduled_collection definitions invoked manually. These runs prove
runtime parameter resolution, not natural recurrence. Newsletter natural arrival
remains pending; original-message collection/replay evidence remains valid.
The earlier Commission history also contains only successful manual runs.

The two routing rules use exact verified sender and subject conditions, exclude
RE/FW/FWD, move future matching messages to Policy newsletters and stop subsequent
rules for those matches. No send, subscription or historical rule execution occurred.
The original guarded mailbox probe was restored Stopped after exact rule readback.

Reusable helpers and two focused Python 3.15.1 tests are published in
[PR 77](https://github.com/edithatogo/careops-ppg/pull/77). Private native evidence,
conversion manifests, routing receipts and solution exports are under
`.local/source-alm-routing-20261030/`. Cross-tenant recovery remains deferred.
