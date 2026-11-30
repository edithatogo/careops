# ARC bounded recovery qualification — 5 November 2026

## Scope and original evidence

The user selected the ARC award collector's missing bounded recovery evidence.
The exact original collector is Started on its existing Monday 07:00 Brisbane
recurrence. The fresh bounded history read returned five successful runs and no
failed run. This proves retained success, not native fault/recovery behavior.
The selected real 2 November generation declares 34,977 awards, 70 pages per pass
and two complete reads, with 140 archived page envelopes. Award context remains
separate from open funding opportunities and authoritative lifecycle semantics.

This lane owns one manual isolated qualifier, its exclusive output folders and
the existing collector's qualified failure controls.
It makes no ARC provider requests and changes no schedule, business lists,
model, recipient, shared authentication selection or other flow.

## Failure discovered and selected repair

The first isolated missing-second-page run reused the deployed pagination
behavior. Native iteration evidence showed one good read followed by repeated
NotFound reads of the same absent page. It was cancelled after 49 seconds;
its receipt remains retained and is not counted as accepted recovery.

The maintained ARC builder on main already implements `PageFailed`, HTTP/page
failure latches, pass-entry refusal, a failure-aware Until exit, and failure-aware
set/manifest guards. Those controls were absent from the deployed definition.
The selected preparation reuses that existing implementation rather than adding
a second failure-control design. Existing HTTP requests, retry policies, source
parsers, identity/page comparison, manifest content and weekly trigger remain
unchanged in the original-collector candidate.

The qualifier substitutes read-only access to the real retained ARC pages for
fresh provider HTTP requests. It reuses the collector's full validation,
page-to-page replay and archive save/readback chain. All writes are confined to
new `arc-recovery-qualification-<run>` folders. Its final artifact is explicitly
`rims-arc-recovery-qualification-v1`, `fresh_provider_acquisition:false`, and
`qualification-manifest.json`; it is not an admitted new source acquisition.

The qualifier is standalone and uses the original physical SharePoint
connection. Its connection mapping omits the original solution-only logical
reference. The first attempted PPAPI update with that logical reference failed
and left the qualifier's references empty. Readback detected this; the qualifier
was stopped, then its standalone mapping was repaired and independently verified
before another run. The original collector was unaffected. Its save
used the existing Dataverse route, preserving the stored reference structure.

## Native acceptance checkpoints

- Corrected fault case: native run Failed after approximately 24 seconds.
  Exactly two archive reads occurred: page one Succeeded and page two NotFound.
  No second-pass source reads occurred; completion/manifest actions were Skipped.
- Complete replay: **accepted**. The native run Succeeded after 12 minutes
  42 seconds. Both complete passes cover 34,977 awards and 140 archived pages.
  The qualification manifest contains the exact expected file-name inventory,
  its saved native readback matches the emitted content, all completion guards
  pass, and the source-manifest bytes before/after are equal.
- Original collector repair: **saved and independently verified**. One Dataverse
  If-Match PATCH returned 204. Exact stored clientdata and independent runtime
  definition match the candidate. Original Started state, Monday 07:00 trigger,
  physical/solution connection bindings and all five retained runs are unchanged.
  No original-collector invocation or ARC provider acquisition was submitted.
- Qualifier: **Stopped**, with failure alerts independently read back false.
  It remains a separate test component with retained expected failure/cancellation
  history, not an additional operational collector.

Private receipts and one-send journals are in this worktree's ignored
`private/ops/arc-recovery-20261105/`. A generated description and the service's
stored/runtime connection-reference representations differ; the preparation
compares their exact logical identity and preserves the entire stored preimage,
including description and references. No credentials are copied or persisted. The qualifier initially inherited the platform failure-alert subscription; it was subsequently disabled through the Codex internal browser and independently read back false. A raw properties PATCH returned success without changing that setting, so that attempt is not counted as an effective change. No mail-send action exists in the qualifier, but delivery of platform-generated alerts during the earlier fault runs was not independently checked.

## Acceptance limit

The selected qualification covers bounded missing-archive-page failure,
refusal of partial completion and full retained-generation replay. It does not
prove a real ARC outage, every HTTP/ACL fault, original-list disaster recovery,
new provider freshness or that a later natural run has executed the saved repair.
Last-good source generation and normal scheduled collection remain preserved.

## Separate API flows: implementation decision

Separate flows are not required merely because data comes from an API. Keep a
boundary when it has independent scheduling, permissions, rate limits, durable
checkpoint/replay, reusable output or a distinct business side effect. Use scopes
inside one flow when tasks always share a trigger, audience, lifecycle and
recovery contract. A durable committed archive can be the handoff; it need not
be an immediate parent/child call.

| Current split | Recommendation | Reason |
|---|---|---|
| ARC acquisition and award-context export | Keep separate | Full provider acquisition/retention and repeatable downstream export are independent operations. Export should not reacquire ARC. |
| Raw collectors and reviewed register writers | Keep the logical boundary | Acquisition can finish without admitting unreviewed source assertions; consumers can replay accepted archives without provider requests. Do not assume each boundary needs a new flow. |
| DoRA publication and activity collection | Keep separate unless a measured overlap justifies change | Different entities, payload contracts and consumers; common provider does not make them duplicates. |
| OpenCitations counts, metadata and incoming links | Review orchestration; keep endpoint-specific contracts | They capture different products and coverage. A shared manual coordinator or common preparation may reduce duplication; merging is not required and does not close recovery/admission gaps. |
| Current incremental and legacy Crossref flows | One canonical operational collector | Incremental is canonical. Targeted/broad-sweep/notice variants retain quarantine, incident and retirement boundaries. Do not reactivate or delete them from names alone. |
| Runtime and recovery qualifiers | Keep outside the operational chain | They isolate deliberate faults. The new ARC qualifier returns Stopped after acceptance; it is a test component, not another production acquisition flow. |
| Calendar classification/deadline/preference signals | Candidates for consolidation review | If exact current triggers, identities and payload contracts permit, common routing could reduce small adapters. Inspect definitions and genuine-event requirements before changing them. |
| Exporter and delivery monitor | Keep independent | The observer must still detect an absent exporter occurrence; folding it into the exporter removes that independent detection path. |

For genuinely reused callable steps, Microsoft supports solution-aware child
flows. Parent/child placement and embedded connection requirements must be
qualified before conversion; current standalone flows are not assumed to be
child flows. See [Microsoft child-flow documentation](https://learn.microsoft.com/en-us/power-automate/create-child-flows).
No flow consolidation, retirement, new recurring worker or solution-membership
change is commissioned by this assessment.

## Validation and ownership

Python 3.15.1 is explicitly selected through this worktree's `.venv/bin/python`.
The focused recovery/collector suites pass 15 tests; a later additional deployed-shape regression also passes. Complete repository discovery
passes 2,505 tests with 22 capability skips; 446 project checks and web-first
contracts pass. These tests prove preparation behavior; native acceptance comes
from the separate receipts above.

Owner: chat `01a1a944-3a20-75a1-b8a1-7da8910be886`, standard Git worktree
`<workspace>/GitHub/RIMS/flow-conductor-reconciliation-20261105`, branch
`codex/flow-conductor-reconciliation-20261105`. Original private bindings,
other native flows and the sole integration lane remain with their owners.
RMD-05 remains pending 1 December.


## Terminal disposition and documentation follow-up

The bounded recovery gap is closed only for the missing-archive-page/refusal and
complete retained-generation replay scope above. The flow-status row now carries
Recovery ✓ at that explicit boundary; real provider-outage recovery and the first
natural occurrence of the changed controls remain unobserved. Native guide/diagram
publication is explicitly pending through the existing exact documentation route;
no shared-auth recovery or publication is attempted here. Source code, tests and
Conductor evidence remain local/unstaged for the sole integrator's promotion.

The final native UI shows Off, the successful 12:42 replay, and repair-tip alerts disabled. Flow checker reports zero errors; its sole warning is that this retained test flow is Off. The screenshot is retained privately with the terminal receipts.
