# Imported managed flow: connected read-only qualification

28 October 2026. The user explicitly approved one owner-only Standard SharePoint
connection, its existing empty reference, one selected managed flow's **Check
context** operation and identical replay. The qualification is complete. Broader
production migration and external-object restoration remain unperformed.

## Observed result

- Exactly one connection was created in the existing snapshot qualification
  environment and read back Connected. No new site permission or sharing was added.
- The existing SharePoint reference was bound through extension PAC Power Fx.
  Exact native readback proves the binding; the other two package references
  remain empty in that readback. No flow definition was edited or package reimported.
- Both selected managed runs succeeded. Each returned 234 native action statuses,
  a valid fictional case context and all six writer actions Skipped. Trigger
  bodies match exactly; the business context matches, with separate run identities
  and observation times as expected.
- Final exact-target reads cover all 18 managed definitions: unchanged, Stopped,
  owner failure alerts Off. Only the selected flow's modification time changed.
- Source bytes/hash/opaque pins, baseline bytes/pins, case business fields, native
  identity, ETag, version and modification time match before/after. The response's
  request-specific `odata.id` annotation differs; both raw responses are retained.
  No ETag or native version is normalised to manufacture equality.
- Native Flow checker reports zero errors and one warning, **This flow is off**.
  This is the required terminal state. No schedule or delivery action was run.

## CLI route and corrections

Reuse the selected extension PAC profile and explicit target environment. PAC
`connection list` and `env fetch` qualify exact connections/references; `pfx`
provides the supported existing Dataverse workload for the reference update and
workflow state update. Never transfer a token/cache to another client.

PAC `connection create` in this installed version accepts application-secret
Dataverse parameters, not this delegated SharePoint connection. Native connection
creation therefore used the approved Standard connector dialog. Initial Button
input also used the native form because the selected Toolkit client's API Hub
invocation route is denied. Readback, unchanged-input resubmission and final stop
used the qualified CLI management route.

The first management start was refused with `CannotStartUnpublishedSolutionFlow`;
no run began. The documented Dataverse workflow activation through PAC then
succeeded without changing the definition. See Microsoft's
[cloud-flow code operations](https://learn.microsoft.com/en-us/power-automate/manage-flows-with-code).
The Toolkit client's separate Dataverse-resource silent request was denied with
AADSTS65002 and was not retried through new clients or consent.

Activation recreated the runtime with owner alerts On. Before submitting any run,
the native **Repair tips off** control disabled them, and exact CLI readback proved
Off. Treat activation as a fresh notification preflight even if the imported row
previously reported Off. The final stop preserved Off. The weekly digest remains
the separately recorded scope exception, not a newly verified suppression claim.

Power Fx record `Set` copying is unsupported here; use a direct exact-row lookup.
For process state, the accepted display enum was `'Status (Processes)'.Activated`,
not the internal enum spelling printed by the REPL. UTF-16 input with `--echo`
produced actual file execution; exit code zero alone did not establish execution.
Every mutation had a fresh intent, exact target and one invocation, with no blind
retry. Local guards are not claimed as atomic server-side compare-and-swap.

An additional post-closeout PAC reference read encountered sign-in-frequency
expiry (AADSTS70043). No mutation or blind retry followed. The successful binding
readback and both connected runs remain retained; final flow/source/state audits
used the still-qualified Toolkit route. Future PAC work needs the existing
workload's ordinary recovery, not a new client or credential transfer.

## Evidence and remaining scope

Detailed private records are in `.local/six-track-blockers-20261028/`, including
connection approval/creation intent, reference pre/post reads, activation and
notification correction, first/replay trigger and result records, all native
action statuses, 18-definition pre/post snapshots, source/case pins and
`managed-runtime-final-assurance.json`. They contain native bindings and signed
run-content links and must remain outside Git. Preserve the older release and
unbound snapshot as historical evidence.

This qualifies connected **read-only** imported runtime for one selected flow.
It does not qualify the other 17 runtimes, writer branches, external-object
restore, a newer owner-guide solution release or production migration. Existing
source/publication chats retain their objects and files. The track remains in its
existing archive with broader acceptance incomplete; do not archive it a second
time or promote it to full completion.
