# Review Report: Button-input CLI route and mandatory-role qualification

## Summary
The selected client's API Hub route is blocked by first-party preauthorisation. The native new-input form has recovered, and the active Workbench owner has delivered a separately verified missing-mandatory-endorsement first/replay increment. Full lifecycle acceptance remains incomplete.

## Route qualification

Installed FlowAgent source was inspected directly: new inputs for gated Button triggers use the Logic Flows connector runtime, with a per-environment `primaryRuntimeUrl` and an API Hub audience token. Management run and unchanged-input resubmit are distinct operations; a successful management read or resubmission does not prove new-input delivery.

The documented Connectivity GetConnectorById route succeeded for the exact Default environment through the retained M365 CLI Toolkit client and existing Power Platform resource. It returned the selected first-party Logic Flows connector and runtime. No runtime hostname was fabricated and no callback URL or credential was transferred.

The cached API Hub SDK result contained no account and empty identity claims. The unchanged identity validator correctly refused it (`SDKPrincipalUnverified`). One materially different silent forced refresh through the same client/resource then returned AADSTS65002: the first-party client/resource pair needs API-owner preauthorisation. No token from that result was used, no identity fields were attached from another result, no guard was weakened, and no interactive consent, app registration or alternate-client workaround was attempted. This scopes the denial to that client/resource; it does not invalidate existing qualified management/SharePoint operations or the browser.

The guarded management-input probe was not sent. Its exact-target preflight found the shared lifecycle flow Started with a changed qualification profile; the management guard refused installation before transport (`STOPPED_REQUIRED`). A current chat snapshot confirmed Workbench/integration had resumed and owned that profile. The reviewer did not stop, overwrite, invoke or restore that owner's active work. No separate probe flow was created.

Private route evidence: `.local/lifecycle-button-20261028/`, including connector discovery, SDK shape-only diagnostics, silent-refresh result and the zero-mutation preflight. Signed URLs, credentials and native bindings remain private.

## Verification Checks
- [x] Current installed implementation inspected for trigger-kind routing, runtime discovery and authenticated audiences.
- [x] Exact Default-environment connector GET succeeded with the retained client.
- [x] Unverifiable cached identity refused; one silent refresh established the scoped preauthorisation denial.
- [x] Active native writer preserved; no native runtime or business mutation by this reviewer.
- [x] Independent retained-result review passed on actual repo-local Python 3.15.1 for the missing-role first/replay.

## Independent native-result review

The owner's first saved run observation is Running with 81 actions; it is preserved as provisional evidence. The separate terminal poll has the same run identity, Succeeded and all 135 expected actions. Replay is separately terminal with the same 135 action names. Both actual trigger bodies match their submitted intents. Preparation and readiness-observation actions actually succeeded, so this result reaches the intended consultation/readiness guard rather than stopping at an earlier context boundary.

The added fictional mandatory role has zero requests and zero responses. Native context is current, consultation coverage and readiness consistency are false, and writeCount/progression/real-policy effects stay zero. First/replay observations agree after removing only run identity and observation time. The profile has only SharePoint GET actions.

Complete before/after/replay collections preserve 28 cases, 136 assurance, 93 consultation and 26 readiness records. Every field/audit value agrees, excluding only response-generated odata.id. The owner's terminal restoration snapshot matches the original semantic definition and exact connection references, Stopped with alerts Off. This is a dated owner snapshot, not a later live-state claim. No native operation was repeated for review. Independent assertions are retained in `.local/lifecycle-button-20261028/independent-mandatory-review.json`.

## Findings and completion decision

No defect was found in the bounded missing-role result. The provisional Running snapshot must not be used as terminal proof; the reviewed terminal poll supplies that proof. Current owner documentation correctly distinguishes this result from unanswered/declined recording and wider readiness combinations, and records that the native fresh-input form is now available again.

The API Hub blocker cannot be resolved merely by another login or consent attempt under the retained client. The active native owner can continue via the recovered form and existing qualified management/replay routes. The original lifecycle requirements, including remaining adverse cases and authority/ordinary-user boundaries, are still open. Keep the existing technical archive partial; do not mark the whole track complete or archive it as accepted.
