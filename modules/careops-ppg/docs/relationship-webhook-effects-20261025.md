# Production assessment webhook qualification — 25 October 2026

The previously unidentified production list subscription has been bound to SharePoint's first-party list realtime service. The write guard now supports an exact, fresh qualification of that service. This resolves the unidentified-webhook hold for this evidence set; it does not authorize unreviewed assessments or establish clinical acceptance.

## Native evidence

Private receipts: `.local/relationship-webhook-effects-20261025/` (registration tokens and native rows stay private).

- Exact list: `PRIVATE-NATIVE-BINDING-0080`, `PPG Relationship Assessments`; versioning enabled, 987 rows.
- One subscription has the system-managed marker documented by the maintained M365 CLI and an Australia East Microsoft push endpoint. Eleven receivers are the SharePoint Core `SPWebhookItemEventReceiver`, events 10001–10011, all using the same endpoint. These are the receiver fanout for the single registration, not evidence of eleven separate automations.
- The list-specific native `subscriptions/socketIo` GET returned the **same subscription ID, clientState, expiration, host, path and token**. Its URL additionally supplies the application ID. The subscription collection remained unchanged after this read.
- Official npm `@microsoft/sp-list-subscription` 1.23.2 source uses that exact native GET route, connects to the returned notification URL, and registers browser callbacks. Package integrity matched npm's SHA512 metadata; archive SHA256: `2afeb059e477e23380e6cee9bac2d17a97bdcaf55d6e13c7c19b9bc348364cb9`. The package was inspected privately, not installed or incorporated into project code.
- Zero list rules. Both visible web alerts resolve to other Documents libraries, not this assessment list.
- Current accessible Default-environment personal/team solution/non-solution inventory: 75 flows, 30 active definitions inspected, zero relevant file triggers. This is **not tenant-wide or all-environment coverage**.

Expected established effect: change notifications reach connected list clients, whose registered callbacks can refresh list content. This is a real notification effect, not a claim that list updates are effect-free. Native service identity and accessible trigger inspection do not prove the behavior of every browser callback or inaccessible automation.

Primary references: [M365 CLI webhook output](https://pnp.github.io/cli-microsoft365/cmd/spo/list/list-webhook-get/), [SharePoint list notification callbacks](https://learn.microsoft.com/en-us/sharepoint/dev/spfx/subscribe-to-list-notifications), [Socket.IO subscription API](https://learn.microsoft.com/en-us/graph/api/subscriptions-socketio?view=graph-rest-1.0).

## Guard and recovery

`assessment-effects.mjs` requires a reviewed private qualification, exact target and native effects digest, a matching live socket registration, matching resolved alert targets, the recorded accessible-flow inspection, and evidence no older than one hour. Regional service names or system markers alone never qualify. Unknown, expired or changed effects remain held. The CLI rereads subscriptions after the socket GET and rechecks effects immediately before any conditional row mutation. Existing sealed transition, preimage, exact ETag, readback, lost-acknowledgement recovery and duplicate-free replay requirements remain in force. No automatic mutation retry was added.

A check performs native reads and the rules-query POST only; it never calls the row merge path:

```sh
node tools/review-intelligence/complete-assessment-cli.mjs \
  --binding .local/catalogue-relationships-20261024/assessment-binding.json \
  --effects-qualification .local/relationship-webhook-effects-20261025/qualification.json \
  --receipts .local/relationship-webhook-effects-20261025/NEW-CHECK \
  --mode check
```

For a later reviewed save, use `--mode save` plus the existing sealed private `--transition` file and a new receipt directory. Do not reuse an expired qualification or bypass a changed-effects rejection. Refresh the native snapshots, socket binding, resolved alert targets and accessible-flow inspection; review the source identity evidence before sealing a new private qualification. Existing native object and row owners retain ownership.

## Validation and boundaries

The production check passed with `first-party-list-realtime`, zero mutation sends and zero row writes. Focused effects and existing assessment tests: 13 passed. Before/after row and effects comparison is retained privately in `preservation.json`. All 987 full row payloads, subscriptions, receivers and rules matched their before snapshots. The list-level LastItemModifiedDate advanced from `2026-10-24T10:27:11Z` to `2026-10-25T00:56:29Z` during initial inspection; its cause remains unattributed. Subsequent isolated subscription, receiver, rules-query and socket reads left that timestamp unchanged (`timestamp-isolation.json`). This metadata anomaly is explicitly retained as an unresolved gap; row payload equality does not establish that no background list metadata activity occurred. The original subscription was retained; no subscriptions were disabled or deleted. No assessment rows, schedules, notification settings, permissions or connection bindings were changed.

The independently reviewed progress refresh is now applied and read back: 65 guarded merges, 921 already-current rows, and one preserved human row. A fresh 01:49 UTC read matched all 987 assessment payloads to the final readback, and the 987 catalogue and 18 relationship rows matched the 01:40 UTC reconciliation; the refresh qualification returned zero remaining writes. One scoped production assessment is complete; current-authority verification and clinical acceptance remain unset. Resumable corpus batches and final coverage/recovery reconciliation remain open. The one-hour effects qualification is specific to its observation and cannot be reused after expiry or any effects change.

## Fresh effect reconciliation — 25 October 2026, 01:51 UTC

A read-only refresh captured the current assessment list, subscription, all eleven
receivers, list rules and visible alerts. It again found one first-party list
realtime subscription, eleven SharePoint Core receivers for events 10001–10011,
zero list rules, and two alerts whose target lists are other Documents libraries.
The 01:15 UTC accessible-flow inventory was still within the one-hour qualification
window: 75 flows observed, 30 active definitions inspected, and no relevant file
triggers in that bounded scope. The refreshed socket binding, native effects digest
and alert-target digest matched the qualification; the exact-list check passed with
zero mutation sends and zero row writes. No notification infrastructure was changed.

The fresh inventory read 987 assessment rows and `LastItemModifiedDate`
`2026-10-25T01:31:37Z`. A separate native snapshot at 01:49 UTC matched all 987
assessment rows to the saved progress-refresh final readback and matched all 987
catalogue and 18 relationship rows to the 01:40 UTC reconciliation snapshot.
Fresh receipts, including subscription tokens and row payloads, remain private in
`.local/relationship-webhook-effects-refresh-20261025/` and
`.local/assessment-status-20261025-0149/`. The fresh effects qualification expires
one hour after its 01:51 UTC observation; it is not a standing approval for later
writes. The metadata-advance anomaly from the initial inspection remains separately
unattributed.
