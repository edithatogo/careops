# FS-09 native restore and web operator — task-level review, 25 October 2026

Current review — 28 October 2026: [implementation audit](review-implementation-audit-20261028.md). The one-Capture contract is ratified and exactly reconciled. Native cancellation/replay of a complete association does not prove recovery of a new incomplete write set. A new Default-environment isolated graph is saved/read back with three matching Connected bindings, Stopped, alerts Off, zero runs and no checker errors. Prepare an independent fixture/receipt namespace and lease before activation/run; the copied source lease is consumed. The older Developer policy block is target-scoped. Full FS-10 closeout and archive remain open.

## Result

FS-09.1 remains complete for its bounded local package/export deliverable.
At the time of this initial review, FS-09.2 was complete for the original
restored graph: it was restored into a new Stopped native flow and its definition
and bindings read back without mismatch. The later current-pin update was also
fully read back on 27 October as recorded below and in the checklist.
FS-09.3 remains open because the restored graph has not run or replayed; the
catalogue-owner URL/cohort/replay decision and destination/fixture review remain
gates. FS-09.4 is partial: explicit web Run-form resumption is evidenced for the
existing cloud-observation graph, but the complete operator path is not
qualified for the final integrated graph.

At the time of the original review, no native flow was restored, saved, enabled,
run or changed, and no native target or connection was created or modified.

## Isolated target discovery — 27 October 2026

FlowAgent read-only environment discovery found the existing Developer
environments `PPG ALM Default Snapshot Qualification 20261023` and
`PPG Managed Deployment Test 20261022`. Their similarly named standards and
fictional qualification flows are both in the managed `CHHHSPPGWorkbench`
solution (`isManaged=true`) and have distinct owner IDs. They are not eligible
targets for restoring/updating this graph. No update, copy or run was attempted.
The readback is retained in
`.local/fs09-native-target-discovery-20261027-v1/readback.json`.

At this read, two separate Developer environments existed, but the matching PPG
flows in those environments were managed and owner-controlled. This finding is
superseded by the broader 08:11Z environment and target refresh below.

## Evidence reviewed

- The recovery export proof at
  `.local/sourcing-rss-20261025/private-recovery-export-proof.json` records a
  16-entry member manifest, CRC verification and all-member hash verification;
  it explicitly sets `nativeIsolatedRestoreQualified=false`.
- Independent read-only verification found the ZIP archive hash unchanged, CRC
  valid, 16 manifest entries matched in both the archive and local isolated
  extraction, and no hash mismatches. The ZIP has 17 members because it contains
  the manifest alongside its 16 hashed payload files.
- `.local/sourcing-rss-20261025/isolated-restore-v1/restore-proof.json` records
  local extraction only: `nativeIsolatedFlowRestoreQualified=false` and
  `flowExecutedFromRestore=false`. Its payload covers the RSS/discovery components,
  not the final integrated producer graph.
- A fresh exact native read in this increment confirmed the existing cloud-
  observation flow remains Stopped, owner failure alerts are Off, creator/graph/
  connection bindings match the previously qualified same-object version, and
  all seven returned runs are terminal. The run listing had no next page. The
  sanitized summary and private native responses are retained under
  `.local/fs09-native-current-read-20261025-v1/`. This proves current state for
  that existing flow; it is not an isolated-target restore.
- The separate NSQHS native recovery described in
  `docs/nsqhs-native-access-isolated-recovery-20261025.md` restores SharePoint
  lists and a library for a synthetic assessment case. It is not a Power Automate
  flow target and cannot satisfy FS-09.2/9.3.
- `docs/cloud-source-observation.md` records a successful explicit resume through
  the native web Run form for the cloud-observation graph, plus a held missing-
  resume case and exact result/action readback. That graph persists an observation
  receipt only; association commit/checkpoint, full acquisition, final-URL
  observation and isolated flow restore remain false.
- `conductor/archive/ppg_standards_flow_sourcing_20261024/fs04-web-invocation-status.md`
  records a later web attempt where source-key selection stalled before Run; no
  new run was submitted. Therefore the earlier web-resume evidence remains a
  bounded component proof and does not close the final integrated operator path.

## Verification and review fixes

Using `.venv/bin/python` (Python 3.15.1), the focused local selector passed:

```text
.venv/bin/python -m unittest tests.test_cloud_observation tests.test_integrated_acquisition tests.test_sourcing_preflight tests.test_sourcing_rss_persistence tests.test_sourcing_replay
Ran 34 tests — OK
```

Review findings and applied documentation fixes:

1. **Local extraction could be described as native flow restore.** The task
   checklist and plan now distinguish local extraction from a restored native
   Power Automate target and from native copy recovery.
2. **The nearby isolated NSQHS recovery could be mistaken for the flow target.**
   The review records that it contains Lists and a library, not a flow.
3. **The web operator task was marked entirely unstarted despite a prior web
   resume.** FS-09.4 is now partial, explicitly scoped to the cloud-observation
   graph; the later unsubmitted source-key attempt and missing final-graph
   acceptance remain visible.
4. **Recovery package freshness could be read as final-graph coverage.** FS-09.1
   remains complete only for the RSS/discovery package; FS-09.2 stays open until
   the final integrated graph exists and can be restored to a qualified native
   flow target.
5. **The prior native flow-state evidence could be stale.** Added a fresh exact
   readback of current state, graph/bindings, creator and terminal run history;
   the same-object flow remains separate from the required isolated flow target.

No source-code defect was exposed by this focused review, so no implementation
code changed. The parent FS-09 track remains partial and in progress.

## Next eligible sequence

1. Obtain catalogue-owner confirmation of the exact page-linked/requested URL,
   bounded cohort and replay-key treatment; retain it in the existing contract.
2. Complete destination and fixture review. Then run the restored Stopped flow
   once on the confirmed bounded cohort and retain action-level output, byte,
   metadata and association/commit readback.
3. Reconcile uncertain create-only writes from native state before any retry;
   replay only after a successful first run, then verify zero duplicate writes,
   unchanged human state and recovery behavior.
4. Qualify the normal web Run form for successful invocation, held input, result
   inspection and explicit resume on the restored graph. Stop it at handoff and
   retain run/action receipts, state, alerts and history.


## Full Developer target and connection recheck — 27 October 2026, 08:11Z

A fresh FlowAgent read listed all four environments: three Developer environments
and the existing default environment. The two PPG-named qualification/deployment
environments contain 18 and one PPG flows respectively; their candidate flows are
managed `CHHHSPPGWorkbench` solution objects. The first returned no OneDrive,
Excel or SharePoint connections; the second returned OneDrive only.

The third Developer environment, `selected-developer-environment`, has three
flows and exact OneDrive, Excel and SharePoint connection tests all returned
Connected. It also contains an existing Stopped, five-action
`PPG | FICTIONAL STOPPED restore copy` in the unmanaged `Active` solution. That
owner-present flow uses Word and OneDrive and is unrelated to this source graph;
it was read only and preserved. It is not an eligible replacement target.

A supported FlowAgent cross-environment copy of the current stopped source flow
was attempted with auto connection resolution enabled and a Stopped target state.
The API returned `ConnectionNotFound` for the source Excel, SharePoint and
OneDrive reference names. An exact follow-up name search found no new flow. No
connection or existing flow was changed. The current source listing remains
Stopped, last modified `2026-10-27T07:47:38.567643Z`, with 282 actions.

Private exact receipt: `.local/fs09-native-target-discovery-20261027-v2/readback.json`.
This advances target discovery but does not qualify a restored graph. The next
eligible technical route is to reconstruct the exact current definition and
remap its saved connection-reference slots to the three already-connected target
connections through a supported creation/import route, then read back the new
standalone flow as Stopped. Do not run it until FS-02
owner confirmation and safe fixture/destination review pass. FS-09.2/9.3 remain
open at that 08:11Z observation; no schedule or email route was changed. The
08:22Z restore and readback below supersede this next-route statement.

## Stopped isolated restore and exact readback — 27 October 2026, 08:22Z

The first supported cross-environment copy failed `ConnectionNotFound` because
it attempted to reuse source connection names. No target was created by that
attempt. To avoid relying on that copy result, the current source definition was
reconstructed from the retained 05:20 native baseline plus fresh exact FlowAgent
reads of the later source-version preflight actions, the rewired page-attempt
initializer, and the current 153-action association branch. All 197 unchanged
baseline action nodes matched live readback; the one changed initializer was
reconciled to the current `Page_require_source_file_version` dependency. The
two later source-version actions and the 153-action association branch matched
the exact current source. FlowAgent validation and destination preflight passed;
all three existing target Standard connections tested Connected.

Created `PPG FS09 isolated standards-source restore 20261027` in
`selected-developer-environment` through `create_flow`, with target references
and initial state Stopped. Current context places it in the unmanaged,
customizable `Active` solution. Exact native readback at 08:22Z reports 282
actions, Stopped, owner failure alerts Off and empty run history. Path-level
readback verified 200 action nodes (decomposing five oversized parents), the
trigger, parameters and connection-reference projection with zero mismatches.
No existing flow or connection changed; the source flow remains Stopped. No
run, replay, schedule, email, catalogue write or relationship write occurred.

This qualifies FS-09.2 native restore and exact definition/binding readback. It
does not qualify FS-09.3 runtime/replay or FS-09.4 web operation. Do not run the
restored flow until the catalogue owner confirms the exact selected URL, bounded
cohort and replay-key handling and the destination/fixture review passes.
Private exact receipt: `.local/fs09-native-restore-20261027-v1/readback.json`.

## Current-pin restore update and publish hold — 27 October 2026, 11:22 UTC

The current-pin integrated candidate was applied in place to the isolated
Developer restore `PRIVATE-NATIVE-BINDING-0036`, preserving the target's
own three Standard connection refs, Request trigger and Stopped state. The
preview reported 12 changed actions, no trigger changes and no reference changes.
FlowAgent validation passed and native preflight reported 3/3 references
Connected. Initial native path reads matched the modified version-preflight
roots and 11 of 12 root action nodes. On 27 October, the remaining
`Select_fixed_source` branch was decomposed into bounded native paths; all 199
matched the saved candidate exactly, as did its six sibling actions and four
root fields. All 12 root action nodes and the trigger/reference projections now
match with zero mismatches. The detailed count and current state are in the
private update/readback receipt.

Publishing the isolated target was refused with HTTP 403
`ApiPolicyConnectorActionViolation`: the Developer environment's `Advanced
Connector Policy` blocks the SharePoint `HttpRequest` action. The subsequent
manual trigger-token exchange returned 404; run history remains empty and the
flow is Stopped. Its failure-alert subscription currently reads enabled. No
policy, permission, connector or alert workaround was attempted. Private
receipt: `.local/fs09-native-restore-20261027-v1/update-and-policy-hold-20261027.json`.

Separately, the source-owned flow's in-app browser Run form accepted the exact
selected source key and prior origin run ID. The UI confirmed start, then the
refreshed run list displayed `PRIVATE-NATIVE-RUN-0007` as Succeeded.
Its native report verifies replay and the existing association commit with zero
catalogue/original-capture writes and no checkpoint advancement. The source flow
was returned to Stopped with failure alerts Off. This closes FS-04.5's bounded
web replay path; it does not qualify web invocation on the isolated Developer
restore or fresh page/PDF acquisition. See the private
`.local/fs03-selected-url-20261027-r1/web-replay-readback-20261027.json` receipt.

FS-09.3–4 remain partial: the isolated Developer policy is the concrete runtime
blocker; do not bypass it. Source-flow replay proof is maintained separately
from isolated-target runtime and from the still-open catalogue-owner
field-boundary and relationship-navigation evidence.

## Exact M365 CLI access recheck — 28 October 2026, 22:50Z

Using the connected M365 CLI tool, searched the installed command surface and
retrieved `m365 flow list` documentation before making one bounded read against
the exact Developer environment `selected-developer-environment`. The command
`m365 flow list --environmentName selected-developer-environment` returned:
“You are not permitted to make flows in this 'selected-developer-environment'.
Please switch to the default environment, or to one of your own environment(s),
where you have maker permissions.” No admin flag, alternate client, or permission
change was attempted. This is a fresh CLI-scoped maker-access denial for that
environment; it does not alter the retained native publish-policy 403 or prove
anything about the source-owned flow's CLI access. FS-09.3–4 remain partial,
with no run, replay, or web qualification on this isolated target.

## Exact M365 CLI flow-get and target run-history recheck — 28 October 2026, 23:03Z

The M365 CLI command documentation was checked before exact reads. `m365 flow get` succeeds for the source-owned flow and the isolated Developer restore. Both return Stopped and the expected three Standard connection-reference names; source failure-alert subscription is false, isolated subscription is true. The isolated target's exact `m365 flow run list` command fails locally with `flowName: Invalid UUID` although the same ID is returned by the successful `flow get`. No `--asAdmin` or identifier substitution was tried. The existing exact-target FlowAgent run-history read returns an empty array. Thus the CLI limitation is specific to the run-list validator, not a general flow-get or environment permission denial. The earlier maker-permission denial remains specific to `flow list`; the Developer Advanced Connector Policy 403 remains the runtime/publish blocker. No flow mutation occurred. Sanitized private receipt: `.local/fs09-cli-operation-readback-20261028-v1/summary.json`.

## Later exact CLI access recheck — 28 October 2026, 23:29Z

The M365 CLI status still reports the retained browser-authenticated connection, application and tenant. Exact source-flow `flow get` succeeded and reports Stopped, last modified `2026-10-27T22:54:41.9838239Z`. A new exact `flow get` for isolated flow `PRIVATE-NATIVE-BINDING-0036` in `selected-developer-environment` returned “not permitted to make flows” for that environment. This result is scoped to that command and target and coexists with the earlier successful isolated `flow get`; it does not establish why access differed. No admin flag, alternate client, connection change, policy change or flow mutation was attempted. The exact denial is preserved in private [CLI receipt](../../../.local/fs09-cli-current-20261028-v2/summary.json). The Developer DLP publish/run block and absence of isolated runtime proof remain. The source/consumer readback is in private [FS-10 receipt](../../../.local/fs10-cli-readback-20261028-v3/summary.json).

## Exact isolated flow-get recheck — 28 October 2026, 02:56Z

Using the same M365 CLI route and exact Developer environment/flow ID,
`m365 flow get` again returned the scoped maker-permission denial. No admin
flag, alternate client, policy change or mutation was attempted. The latest
known isolated state therefore remains the earlier successful read (Stopped,
alerts enabled, no run history); this recheck does not establish a newer native
state. The source-owned flow was separately readable at 02:55Z and remains
Stopped. The Developer DLP publish/run hold remains independent. See the private
[current CLI summary](../../../.local/fs10-cli-refresh-20261028-v1/summary.json).

## Current exact CLI state — 28 October 2026, 03:08–03:09Z

Filtered M365 CLI reads show the source flow remains Stopped with no run newer than retained-stage success `PRIVATE-NATIVE-RUN-0012`; the previous fresh-transfer run failed as recorded. The isolated Developer flow read again returns the maker-permission denial for that exact environment. This does not qualify the isolated run/replay or change the recorded Developer DLP hold. No admin flag, alternate client, policy change or native mutation was used. Keep FS-09.3–9.4 partial. See private [exact CLI receipt](../../../.local/fs10-cli-refresh-20261028-v3/summary.json).

## Prequalified native read after scoped M365 CLI denial — 28 October 2026, 03:19Z

The M365 CLI exact `flow get` denial remains scoped to that client/operation. The existing qualified FlowAgent reader, using the exact Developer environment GUID from retained target discovery, returned the isolated flow as Stopped and its run history as empty. This resolves current state without changing authentication, invoking the flow or altering policy. It does not qualify runtime, replay or web operation; the Advanced Connector Policy hold remains. See private [exact-target receipt](../../../.local/fs09-flowagent-current-20261028-v1/summary.json).

## Current target access and state — 28 October 2026, 03:23–03:24Z

The exact source-flow M365 CLI read remains Stopped and run history has no entry newer than the retained-stage success. The isolated Developer M365 CLI read is denied for that environment; the already-qualified FlowAgent read from 03:19Z reports the restore Stopped with no runs. The Developer policy still blocks publish/runtime. No authentication change, run, publish or mutation occurred; FS-09.3–9.4 remain partial. See private [exact CLI receipt](../../../.local/fs10-cli-refresh-20261028-v4/summary.json) and [isolated native read](../../../.local/fs09-flowagent-current-20261028-v1/summary.json).
