# Standard workflows — detached source candidate 0.5

Use the existing restricted Lists, document library and ordinary human-operated Word route. No premium runtime, sibling install, email delivery, new approval authority or new BI feed is required. All examples are fictional and all generated outputs stay in approved private storage. This is source preparation, not permission to deploy, use real data or activate. Use the exact CareOps Python pin at admission. All switches default Off; Publish below means proposed records (offline) or the explicitly accepted native queue creation path only.

## 1. Provision and validate the standard Lists

Follow the existing `reference/migration-and-acceptance.md` and site-script guide. Provision only the chosen empty standard resources, not the optional mirrors or staging by default. Read back exact field IDs, types, choice values, unique keys, index settings, role/permission restrictions, retention, version history, date-only values and actual views. Do not apply a new-site script over a populated List without compatibility review. Follow-up queue `ReminderCycle` is now indexed; qualify additive index creation and its coverage on existing Lists. Use a separate control List/row and a dedicated scope for each active flow. Configure private site/list IDs, exact environment, timezone, scope, service identity and approval reference. Never seed a Publish row or assume a personal view secures records.

## 2. Draft-only onboarding checklist (F01)

Prepare and independently reconcile the eight-table v2 staging packet first. The approved Reference Data row must have kind `Checklist`, a unique active edition, effective dates and an approval reference. Its `ReferenceValue` is a reviewed JSON document; a fictional example is:

```json
{"milestones":[{"code":"DOC","category":"Pre-employment","type":"fixture-document","owner":"fixture-role","dueDate":"2027-02-03"}]}
```

Use explicit reviewed date-only deadlines and responsible role references; do not infer industrial rules or assign a delegate. The request is a JSON object with `applicationKey`, `checklistKey`, `reviewRef` and `effectiveDate`. Commands from the module root (paths are private placeholders):

```sh
python prepare_integrations.py checklist request.json prepared.json readback.json checklist-plan.json --complete --mode Observe
python prepare_integrations.py checklist request.json prepared.json readback.json checklist-proposals.json --complete --mode Publish
```

Check each task against the existing Lists contract and approval. The planner uses stable UUIDv5 keys; it never changes an existing task's state, never silently replaces an earlier checklist edition and holds conflicting due dates or identity. Verify all tasks in the receiving List before interpreting checklist coverage. The native checklist recipe remains a manual operator route: no native creator is supplied until a qualified owner confirms the exact checklist format, identity and date rules. Completion of a checklist does not establish readiness, credentialing, approval or commencement authority.

## 3. Outstanding-document queue (F02)

The existing `automation/flow-build-guide.md` remains the maker and operational acceptance guide. `automation/build_followup_flow.py` adds a **manual, standard SharePoint connector cloud-flow creation draft**, not a deployed flow or importable managed solution. Use the previously qualified Power Platform maker/ALM route to create and inspect it in the approved development environment; the request does not itself turn the flow on. Do not import a guessed connector binding.

For the private binding, extend `sync/binding.example.json` with `applications_list` (the dedicated application List GUID) and `time_zone` (the approved Windows timezone ID). In this flow only, `source_list` identifies the tasks List and `target_list` identifies the follow-up queue. The three business Lists and dedicated single-row control List must be distinct and scoped to the same approved cohort; do not point it at the migration queue or another flow's control List. No real IDs or connection bindings belong in Git.

```sh
python automation/build_followup_flow.py private-binding.json create-followup-draft.json
python prepare_integrations.py followups queue-readback.json 2027-02-01 prepared.json readback.json proposed-followups.json --complete --queue-complete --mode Observe
```

`Off` exits before business reads. Observe computes counts and stale pending work only. After separately authorised native acceptance, Publish can create a pending internal queue item per canonical UUID task/local-day key. It checks complete capped results (cap+1 and continuation), scope/parent application identity, valid source/queue keys, active application eligibility, due dates, owner, duplicates and conflict. It checks the target key index and unique constraint before writes, rereads task/application ETags and the control ETag and local day before each creation, and stops after a failure/change. Writes have no automatic retries and never update existing reviewer state. A changed or completed task with an old pending draft needs manual review; never automatically reopen or send. The source can change between reads and a write: this is not cross-List transactional isolation. Re-read before any real review action and independently reconcile the whole run; partial success is not acceptance.

The draft uses the existing SharePoint `HttpRequest` pattern, `ListItemEntityTypeFullName` and native timezone conversion. Confirm the actual site stores and returns its DateOnly values as expected UTC instants, including local midnight and DST if applicable. Hold non-UTC date formats in this pilot. Test pagination, denied access, invalid fields, concurrent create, ETag change, pause mid-run and local-day rollover in the native designer. The native REST action/expressions have not executed here. Do not switch to recurrence until a manual fictional run and recovery have been accepted. Use indexed cycle/partitioning and a bounded cohort rather than interpreting a capped response as complete. Retain only aggregate run receipts in approved logs. No email or candidate-facing send action.

References: Microsoft [REST Lists and items](https://learn.microsoft.com/en-us/sharepoint/dev/sp-add-ins/working-with-lists-and-list-items-with-rest), [timezone conversion](https://learn.microsoft.com/en-us/power-automate/convert-time-zone), [workflow expressions](https://learn.microsoft.com/en-us/azure/logic-apps/expression-functions-reference).

## 4. Generic Word worksheet (F04)

The actual approved offer template remains outside the candidate. The standard-library generator creates a small generic review-only DOCX with named content controls and visible review warning. It **only** accepts the exact template bytes it generates; do not use it as an arbitrary DOCX editor. Generate the template, record its SHA-256 as `templateSha256` in the v0.5 offer request (and its exact edition/ref), then create the reconciled offer packet using `prepare_outputs.py offer` as in `offline-outputs.md`. Existing v0.4 packets lacking the explicit appointment snapshot must be regenerated for this renderer.

```sh
python render_offer.py template generic-review.docx
python prepare_outputs.py offer offer-request.json prepared.json readback.json offer-packet.json --complete
python render_offer.py render offer-packet.json generic-review.docx review-only.docx
```

The renderer checks the manifest and selected-clause digests, exact reference/edition, snapshot and draft state; it rejects modified or approval-bearing packets. It inserts full text, retains Unicode, whitespace and line breaks, verifies exact XML readback and refuses overwrite. A digest is an integrity check, not approval or authentication. The generic worksheet is not a legally sufficient offer: no real industrial/financial terms or appointment approval have been established. Use the actual controlled Word template through the approved manual process, compare its rendered contents and version, verify terms, obtain delegated review and issue manually. Actual Word/PDF rendering and native permissions remain a separate acceptance. Generated binaries and fictional example outputs are outside the proposed Git source; they need exact artifact review if ever added to source.

## 5. Restricted reporting and Process observation

`prepare_integrations.py timing` calculates open elapsed calendar days and recruitment-start-to-commencement days from explicit recorded dates, with coverage and unknown counts. It cannot infer historical stage-transition times, waiting time or causes from the current snapshot or free-text notes. Inactive applications' outstanding tasks are flagged separately. `metrics` derives a long-form aggregate CSV from the existing report and timing reference, distinguishing unknown from measured zero, point-in-time FTE thousandths from counts and elapsed days. Whole-scope measures have blank TermRef; only establishment metrics use the term. It preserves the scope, source version/digest, as-of and measure basis.

```sh
python prepare_integrations.py timing 2027-02-01 prepared.json readback.json timing.json --complete
python prepare_integrations.py metrics 2027-02-01 term-1 prepared.json readback.json metrics.csv --complete
python prepare_integrations.py observations 2027-02-01T01:00:00Z prepared.json readback.json observation-proposals.json --complete --mode Observe
```

The optional `reporting/recruitment-metrics.pq` is a standalone Power Query import definition. Create a private `RecruitmentMetricsPath` text parameter and paste the M definition into an approved separate test query. Verify schema/type, scope and totals; M execution and actual Power BI acceptance remain untested. Use only restricted internal access until cell-size and release policy are approved. Do not alter the existing Workforce feeds/source-lock or broadly share the CSV. The observation planner matches the existing Process 0.1.0 source-record reconciliation contract (see `consumer-handoffs.md`); output is a **proposal**, with opaque application references and minimal provenance, no names or raw payloads. Treat opaque IDs as personal information. Replay with the same independently retained observation timestamp, version and digest; a new observation is distinct. Observe returns counts only. No lifecycle transition, authoritative result or transport is implemented. Approve remains the accountable decision owner: the existing onboarding revision, routing and conditional delegate contract is not qualified and must be received before actual adapter invocation. No substitute approval schema, automatic ready status or new runtime.

## 6. Optional Dataverse staging planner (WR-05)

`python -m sync.plan_staging input.json proposals.json` consumes the existing Lists-to-migration-queue snapshots and independently observed isolated target snapshots. Input has `control`, `binding`, `queue`, `target`, `source_complete` and `target_complete`; use the existing migration-queue flow's **original applications List** binding. Target rows contain exactly the proposed staging fields and an `@odata.etag`; normalise the native projection explicitly and reconcile the schema first. The planner uses the proposed alternate bridge key, exact scope/epoch/binding, original source version/time and item identity, holds duplicates/stale/drift/moved records, and emits creates or ETag-conditional updates only in Publish. No deletes, blind upserts or protected table writes. Off and Observe never produce writes. This is not an installed staging table or a live Dataverse adapter; confirm the isolated table, active alternate key, types, service rights, licensing and command owner before any native operation. See `sync/dataverse-staging.md`.

## 7. Source and native acceptance

Run the complete module suite, then the applicable parent checks at the exact pinned interpreter. The detached tests cover partial import, exact replay, document text, checklist revision changes, inactive/stale tasks, native flow graph checks, reporting and staging conflict paths. These are synthetic examples, not a native end-to-end execution. Review rights, exact outgoing text, fresh Presidio/Gitleaks, installed managed gate, protected CI and receiving main before admission. No actual data until the native owner separately accepts scope, permissions, recovery, actual template and workflows. Keep optional extensions Off and do not make them initial Lists pilot blockers.
