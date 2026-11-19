# AC-14 optional capability disposition

> Retained technical design and dated observations: present-tense source, native and acceptance claims below refer to the recorded checkpoints. Use current track plans for later technical dispositions; other-person testing is roadmap work. No clinical applicability or current-source authority is established. Exact originals and private operational evidence are preserved separately.

Status: **deferred pending a demonstrated gap and exact entitlement/access
qualification**. This is a current design decision, not proof of license
availability, user access, or a deployed view.

| Capability | Decision now | Benefit/privacy/entitlement basis | Native fallback and qualification limit |
|---|---|---|---|
| Excel export or workbook | Defer as a reporting surface | No validated use case requires a second reporting artifact. Exported evidence/assessment rows can become stale or escape source-list access controls. Current user/project constraints exclude premium dependency; no exact Excel entitlement or protected-row behavior was read back for this track. | Keep the SharePoint List as source of truth. A permitted user can use a bounded export for offline analysis only after scope, refresh time, row security, and deletion/retention handling are verified. No workbook created. |
| Power BI | Defer | No demonstrated need exceeds indexed SharePoint views. Workspace, author, viewer, and row-level-security entitlements for this exact audience are not qualified; introducing them now would add another access surface without a proven benefit. | SharePoint Lists remain the planned native fallback. No report, dataset, workspace, or license assumption is claimed. |
| Planner | Defer | No qualified operational action set/owner exists yet; Planner would risk duplicating action truth and introducing notification behavior. Basic-plan availability and recipient behavior were not verified for the intended users. | Keep actions in their existing authoritative records and surface them through a bounded Lists view after the AC-10–13 source/owner gates. No plan or task created. |
| Teams embedding | Defer; allow link-only navigation if later needed | A Teams tab has no demonstrated benefit beyond the existing SharePoint workspace. Team membership and tab access equivalence are not qualified. No posts or messages are authorized by this task. | SharePoint remains directly navigable by authorized users. Any future tab is a link to the same page, not a copied dataset, and requires access readback. No tab or message created. |

## Current native fallback evidence

The current route remains SharePoint Lists with indexed stable-key queries and
versioned source records. AC-05 proves bounded native requirement-list queries,
pagination, and forward/reverse navigation for the 533-node NSQHS register.
AC-09's 27 October reconciliation also records a fresh authenticated browser
render of the exact Evidence Versions list, but its built-in filter pane exposes
only Title; no stable-key UI filter or missing-artifact presentation was proved.
These receipts establish that native lists are available as the current record
surface. They do not qualify AC-14 metric views, restricted-row behavior,
accessible formatting, or a complete assessment workspace.

## Exit conditions

Reconsider an optional capability only when a bounded user need is documented,
the precise assigned entitlement and audience are read back, privacy/access
behavior is tested at that scope, and the output can be reconciled to stable-key
source rows. Keep the current deferral until those conditions are met. AC-14's
native view and count-reconciliation work remains open.
