# Plan

Source candidate prepared; no task is complete without qualification. Keep one
active bounded task; follow the current owners,
repo-local interpreter pin, existing test selection and protected merge process.

## Phase 0 — Reconcile source and provider contracts

- [~] DS-00A Confirm exact source/owner, standard connector operations/entitlements,
  DLP, mailbox scope, records destination, account visibility, retention and
  permitted evidence. Compare native Outlook GET/Graph mail access and manual
  export; qualify pagination/exhaustion before relying on any route. Fix blueprint
  and placeholder evidence assumptions in separate compatible changes.
- [ ] DS-H01 Pin reviewed certified connector/API/event sources and accepted
  sanitized export examples. Compare maintained validators/diff tools; extend
  existing WDL/source audit for used operation/field/deprecation/profile drift.
  Detect incompatible schema changes and premium dependency closure; no network
  credentials in PR CI. Isolate upstream drift and preview candidates.

## Source-candidate receipt

The normalized observation and capture receipt schemas, deterministic reference
projection, JSON/CSV projection snapshot, selected connector profile/guard and
SharePoint descriptor/bootstrap selection are authored. The existing mailbox
blueprint and native connector behavior remain unqualified. The Python 3.15.1
runtime, full branch-coverage gate, lint/type checks and native readback must
execute in the receiving checkout. No task is marked done from source presence.
See [implementation notes](../../../docs/docusign-source-candidate.md).

The subsequent static review adds per-partition replay conservation, canonical
UTC time representation and whole-history terminal-state conflict detection,
and refuses connector intent profiles whose method/trigger contradict their kind.
The regression tests are authored, not executed on the pinned interpreter.
Receiving qualification remains the first task; no live acquisition is enabled.

## Phase 1 — Deterministic standard core and recovery

- [ ] DS-01 Specify versioned account/envelope, message, event, document and run
  identities; typed minimized observations; preserve legacy source contract.
  Use a minimal reducer and independent synthetic oracle with stateful tests.
- [ ] DS-04A Reuse typed bootstrap; provision minimal indexed Lists and document
  library descriptor with stable IDs, unique constraints, conditional updates,
  serial writer, versions, classification, ACL and filtered completed view.
  Test cross-account collision, replay, stale events, conflicts and partial writes.
- [ ] DS-04B Implement portable JSON/CSV snapshots with schema/version manifest,
  tombstones, document version/identity/length and verified digest where supported;
  do not claim unsupported cloud hashing. Publish manifest last; detect drift,
  corruption and incomplete capture; restore to isolated test target preserving
  logical IDs. Propose 24h RPO and 4 business hour RTO, subject to measured results.
  Optional XLSX and one-way Dataverse recovery replica do not block core.

## Phase 2 — Historical and prospective integration

- [ ] DS-02 Qualify standard DocuSign List envelopes and documents/certificate
  retrieval across bounded windows and account permissions; explicit coverage,
  quota, pagination, retention and catch-up. Optional direct API only if justified.
- [ ] DS-03 Reuse authorized Outlook folder/paging owner; extract minimal trusted
  candidates, separate message identity and folder sightings, no link following;
  secure run inputs/outputs. Distinguish email claims from verified completion.
- [ ] DS-05 Reuse reconciliation/completion/routing worker for Connect and scheduled
  catch-up; event order, retry, receipt and durable checkpoint tests; no sends.
- [ ] DS-06 Map approved logical template/version, roles, request type, policies
  and delegation; classify unknowns for review. Preserve existing authority.
  Outbound flow remains disabled pending explicit scope and approval.
- [ ] DS-H02 Qualify isolated DocuSign Demo + synthetic SharePoint/PAC readback;
  differential comparison with oracle, bounded read-only fixtures first. Optional
  official SDK/Postman/Newman only when the approved direct API needs it; never run
  mutating collections or infer production connector parity. Demo sends require
  explicit approval as well. Native tests and CI remain distinct.
- [ ] DS-H03 Qualify account/organization scope, incoming Recipient Connect
  availability and fallback, duplicate subscriptions, notification delivery,
  sender/recipient identity, HMAC/OAuth for optional custom receiver, request
  budgets, bounded backoff and missed-event reconciliation. Verify exact provider
  limit and retry headers; no aggressive per-envelope polling. Connect Dashboard
  and readback telemetry without raw logs in Git.
- [ ] DS-H04 Read-only template inventory/drift; bind logical revision to private
  environment ID; verify roles, tabs and routing. No automatic template upload.
  Agreement Manager CLI preview only if independently selected and justified.

## Phase 3 — Reporting and operational acceptance

- [ ] DS-07 Lists/Excel/static reporting and minimized OCEL projection; separate
  envelope, document, recipient and event grains; coverage/overlap/freshness,
  turnaround, exceptions, filing and authority. Power BI/Process Mining optional.
- [ ] DS-07X Assess local document extraction, candidate-only probabilistic linkage,
  pyHanko signature checks, TLA+/symbolic verification or native Git integration
  preview in isolated qualification only when useful. No automatic decisions.
- [ ] DS-08 Verify exact-head executed tests, managed privacy gates, affected PAC
  pack/unpack, connector readback, synthetic native differential results and
  restore drill. Separate standard and premium profiles. Obtain source/records/
  privacy/native owner approval before bounded read-only pilot and activation.
  Preserve originals; stop selected flows and restore last accepted projection
  on rollback. Record incomplete coverage and explicit blockers; no gate bypass.

## Acceptance invariants

No duplicate canonical identity, no lost accepted observation, no inferred decision
or envelope completion from recipient status alone, no unapproved send, no stale
state regression, no partial-run closure, no undeclared premium dependency, no
unverified restore claim. Unchanged replay creates zero new identities. Every
candidate accounted for, every covered partition exhausted, inaccessible scope
explicit, all actual results revision-bound. Existing authorities stay intact.
