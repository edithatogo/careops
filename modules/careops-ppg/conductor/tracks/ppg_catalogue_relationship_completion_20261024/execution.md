# CLI-first execution map — 24–25 October 2026

This execution map records the qualified routes and current handoff. Implementation
has started; qualification is bounded to the evidence below and does not establish
whole-catalogue or clinical acceptance. Use CLI to the maximum extent supported,
preserving existing native writers, shared authentication and the browser-only
operator workflow.

## Tool allocation

| Route | Assigned use | Qualification and limits |
|---|---|---|
| Microsoft 365 CLI (`m365`) — primary | Existing SharePoint catalogue, source files, relationship/assessment records, schemas, views, exports and native readback | Reuse the intended saved connection and qualified guarded adapters. Use SharePoint commands or scoped REST requests as appropriate. Do not assume generic commands provide atomic create-only protection or zero mutation retries. |
| CLI for Microsoft 365 MCP (`cli-microsoft365`) | Command discovery/documentation and bounded M365 command execution | An alternative interface to M365 CLI, not a separate SharePoint identity or additional permission. Verify the wrapper's actual connection and target; shell batch evidence does not automatically qualify MCP mutations. |
| Repo-local `.venv/bin/python` | Text inspection, candidate preparation, full-denominator coverage accounting, validation, manifests, comparison and recovery verification | Actual interpreter must be Python 3.15 at the newest qualified patch, currently 3.15.1. Reuse existing modules; evidence assessment still requires source passages and rationale. |
| Power Platform CLI (`pac`) — conditional | Flow/solution discovery, configuration packaging and recovery if a required existing-flow change warrants it | Pin the exact environment and existing owner. Successful organisation identity read is not flow-write or runtime qualification. |
| Git / GitHub CLI | Local source history and separately authorised repository publication | GitHub authentication is separate from Microsoft authentication; check exact repository rights when needed. |
| Azure CLI | No identified dependency in the core track | Do not introduce Azure provisioning or a new authentication stack merely to execute this track. |
| Native browser | Representative rendering, link/navigation, editing/access and operator-workflow checks; unsupported native actions | Prefer the in-app browser while preserving an existing authenticated session. Keep browser use bounded to required proof or a documented CLI gap. |

The exposed `sharepoint-embedded`/`spe` MCP registrations serve SharePoint Embedded
app-owned storage. They do not replace the existing SharePoint site, Lists and
libraries. No separate ordinary-site `sharepoint-cli` executable or MCP was
identified in this assessment; ordinary SharePoint CLI operations use `m365 spo`
or qualified same-client REST. Do not install or provision another route by default.

## Authentication and access assessment

Read-only checks on 24 October 2026 established:

- M365 CLI 12.0.0-beta.f682e10 reports the intended QH browser-authenticated
  connection. A live GET of PPG Document Relationships succeeded, returning eight
  items with versioning enabled. This is list-metadata access, not a fresh export
  of those eight payloads or proof of all catalogue/source/write permissions.
- The M365 CLI MCP status operation independently returned the same intended QH
  connection. Its exact-target request and mutation behavior remain to qualify
  if selected; do not infer them from the shell request alone.
- PAC saved profile and live `pac org who` succeeded for the intended QH Default
  organisation/account. No profile switch or login was performed.
- `.venv/bin/python --version` returned Python 3.15.1.
- GitHub.com authentication is valid. An unrelated NSW enterprise GitHub token
  is invalid and is not a dependency for this track.
- Azure CLI has an enabled saved account; live target permission was not checked.
  Browser authentication was not checked.

These are dated observations, not permanent credentials or a completion of CR-01.
At execution, verify intended client/account/tenant/environment and bounded exact
reads for the catalogue, relationship/assessment storage and retained evidence.
Keep identifiers, operational receipts and source data private. Reuse valid
sessions; coordinate shared auth changes, never transfer tokens or bypass denials.

## Flow decision

No new flow is required by default for catalogue acquisition, assessment,
bounded native population, view provisioning, exports or developer-led recovery.
Use M365 CLI and existing local validation/batch tools for that work.

Reuse **PPG | On-demand standards and relationship check** as the first candidate
for browser-only operator execution. Its documented existing behavior reads
SharePoint records and produces exact-version relationship context; it does not
populate assessments or relationships. Its historical qualification does not
prove the new full-catalogue assessment states or dependency types are supported.
See the [web check](../../../docs/standards-web-check.md) and
[operator guide](../../../docs/standards-web-operator-guide.md).

CR-02 must map required no-finding/incomplete states, incoming/outgoing dependency
context and changed-edition recheck behavior against current native views and
that existing flow/script contract. Prefer view/configuration changes; if a
required browser-only action needs orchestration, extend the existing owned
on-demand route through its owner. Record a concrete gap before proposing a new
flow. Manual documented recheck is sufficient only if it actually meets CR-07
and the browser-only operator requirements.

Any necessary existing-flow change needs exact definition/binding/state snapshots,
source-controlled changes, native saved-definition readback, representative actual
runtime/output proof, unchanged replay/refusal checks and a recovery route. PAC
and qualified flow-management APIs are conditional tools for that change.
Scheduling, notifications, email, new connections and premium dependencies are
not required or authorised by this planning update. Existing unrelated flows
and their state remain under their owners.

## Execute a bounded comparison

1. Freeze the selected catalogue and retained-text identities and record explicit source gaps.
2. Compare the source and proposed endpoints. Preserve separate identity, edition and applicability decisions.
3. Preview the exact changes and compare existing annotations. Hold ambiguous, changed or unsupported records.
4. Apply a qualified conditional operation and read back each result before recording the checkpoint. Repeat against the same selection to confirm idempotency.

The dated deployment evidence contains the exact case queue, retained source excerpts and native receipts.


## Retained deployment evidence

<a id="item-538-neonatal-transfer-batch-and-lead-reconciliation--25-october-2026"></a>

The dated installation record and exact selected-row receipts are retained with the deployment evidence. Follow this plan for the reusable contract and task sequence.
