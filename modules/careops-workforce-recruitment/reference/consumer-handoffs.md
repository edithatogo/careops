# WR-04 — receiving-owner handoffs (design only)

Current parent baseline `82b8ec04ae32d36153d770a11d93c9794895dab3`; confirm exact identities again at source admission. The existing junior medical onboarding track owns manager/delegate policy discovery and implementation. No new core runtime or approval engine is proposed.

| Receiver | Existing source inspected | Compatible next step / gate |
| --- | --- | --- |
| Approve | `careops-approve/contracts/request.schema.json` (blob `0826c781fcd1cb2ef9c1fe67acaaec3694927917`), `decision.schema.json` (blob `8f9484847a97f663d6c5b676f2146b8709f97b16`), `workflow-event.schema.json` (blob `14938ac730bfaea161474c997e9c62fb0b33c1a2`) | Reuse its request identity, response and workflow receipts. The simple request requires requester and assigned approver identities, and does not carry engagement revision or conditional delegate stage. Do not manufacture those fields, omit required fields, infer an approver or translate a generic Approved outcome into ready-to-commence. The owner of the existing onboarding packets 03–04 must supply the qualified revision/routing contract. |
| Process | `modules/careops-process/contracts/existing-system-observation-events.json` (blob `e9ef1ece98751d5c89aca6ae55ce932d27fa62df`) and existing OCEL track | The observation contract records source-record observation/reconciliation and explicitly does not establish authority. It is not a recruitment lifecycle contract. Reuse for separately approved observational records only, with opaque source record references, source identity, observation hash and reconciliation state. The existing onboarding packet 02/06 owns the lifecycle event mapping and deduplication. Do not introduce raw descriptions, candidate identity or private offer/decision content. |
| Workforce BI | `modules/careops-workforce/feed-schema.json` (blob `32c1a97d62210901d782da138077ebc28988d06d`) | Preserve feed headers, source lock and native model. The existing approved extracts are independent. Define prospective stage counts by distinct application, not person; distinguish planned/reviewed, contracted, approved/funded and actual FTE, with service, term, as-of revision and coverage. Establish overlap and time-weighting rules and minimum-cell/privacy requirements with the owner before adding any report/feed. Reconcile the offline staging receipt first; no direct write to a feed. |

## Minimum acceptance for each optional adapter

- Explicit selection and approved scope; Off by default; provider/consumer contract version and stable source-qualified keys.
- Preserve authority and revision, correlate idempotently, reject missing/conflicting/stale evidence; no automatically inferred approvals or registration assertions.
- Use only necessary fields and authorised connections. Test absent providers, incomplete coverage and replay using fictional records; retain manual fallback.
- Record actual readback and versioned receipts. Approve's decisions remain with Approve; no email send, direct Dataverse write, BI source-lock edit or native acceptance is claimed.

The [restricted offline workforce report](offline-outputs.md) now provides stage counts and point-in-time FTE with explicit provenance; it is not a native feed. Split placements, interval-weighted measures, contracted/actual FTE and small-cell release require receiving-owner qualification.

Next implement the smallest adapter **after** the existing owner provides its accepted contract and selected consumer need. A separate speculative approval schema or new reporting runtime adds no value before these gates.

## Increment 0.5

The [standard workflow guide](standard-workflows.md) adds an offline restricted aggregate CSV, a separate Power Query definition, explicit elapsed-day and missingness measures, and proposed observations conforming to the existing Process 0.1.0 observation fields. No actual feed or lifecycle semantics have been admitted. Approve remains held pending the existing onboarding owner’s revision/delegate contract.
