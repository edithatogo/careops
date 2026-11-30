# FS-09 SharePoint hash runtime — implementation and Conductor review

## Qualified increment

Created one isolated empty hash workbook in the already-selected SharePoint staging
folder after exact create permission, quiet destination effects and absence checks.
The old OneDrive workbook, script and source flow remain untouched. Existing Excel
connection GetDrives and same-client SharePoint v2 reads resolve the exact library
and file identity; no connection, client, consent, subscription or service was added.

The supplied 1,513-byte workbook downloaded as a stable 12,183-byte native XLSX at
version 1.0. The byte-parity guard stopped the operation and no create was retried.
Read-only reconciliation verified its file identity/access and an ordinary empty
Runtime worksheet: valid ZIP/CRC, bounded unique members, no cells/formulas, macros,
external relationships, connections or embedded objects. Native custom metadata is
retained. The cause of the changed bytes is unverified; do not label this byte parity
or a proven Excel normalisation event. Original upload bytes and native bytes are
separately retained. Acceptance is for an empty technical runtime workbook only, not
for storing acquired originals.

Extended `scripts/ppg_sharepoint_retained_stage.py` to rebind all **seven** hash calls
to that exact workbook. Preserve every Office Script location/parameter, source guard,
trigger and connection. The adapter refuses mixed old workbook tuples and unqualified
new bindings. Review also distinguished native Doc.aspx viewing URLs from canonical
file URLs; do not weaken exact path checks to accept a viewing link. The final normal
graph and the interruption variant both have exact native save/readback proof.

## Actual native runs and replay

One controlled initial invocation on the owned Default recovery target succeeded.
Native page/PDF hash outputs confirm 324,072 and 2,794,382 bytes respectively and
match the selected retained digests. The graph created a new observation and two
association files; its final association report is persisted/created=2/verified=true.
A second invocation with the exact initial resumeRunId succeeded with
replayed/created=0/verified=true. Four receipt files, including the pre-existing claim,
retain identical identities, ETags, versions, sizes and downloaded hashes across
replay. Postflight also verifies all protected source records/originals and stage pins
unchanged, quiet destination effects and the same runtime-workbook identity.

Both reports state zero catalogue rows changed, zero original captures created, no
checkpoint advancement and fullAcquisitionQualified=false. Source provenance and
native downloading are not inferred from these retained-byte runs. Native owner
alerts stayed Off and fresh exact-account preference reads confirm failingFlows=false.
The flow is stopped again; the qualification-only pause was removed and the exact
normal definition reread. No schedule, relationship write or notification was enabled.

## Interruption result: still unqualified

The 90-second qualification pause completed before cancellation. The action-list tool
returned ResponseTooLarge during observation; the subsequent full CLI action read
arrived after commit creation. No cancellation was sent and this is not interruption
proof. Native run history confirms both runs Succeeded. Preserve this failed test
objective rather than relabelling it as recovery.

A bounded same-client GET of the exact pause-action resource now succeeds, resolving
the monitoring-size limitation. The next interruption test needs a fresh owned receipt
namespace and unused scenario lease, a longer pause (15 minutes), exact-action polling
and cancellation while that action is actually Running. Do not reuse the completed
association and claim it demonstrates incomplete-new-write recovery.

## Review, evidence and remaining acceptance

Sixteen focused Python 3.15.1 tests pass (nine stage/workbook regressions and seven
existing page-integration cases). Native proof checks definition parity, all seven
workbook tuples, stopped state, alerts Off, preserved trigger/reference metadata and
absence of the test pause. Communication-action scans remain clear. Private evidence:
`.local/fs09-sharepoint-hash-workbook-20261028-v1/` includes create intent and held
reconciliation, workbook-binding/package checks, binding edit journal, both native
run results/reports/hash outputs, replay pre/postflight/file pins, exact-action read,
final normal flow and `final-runtime-proof.json`. Signed native links remain private.

FS-09.3 run/replay subcriteria are qualified for retained SharePoint bytes; new incomplete
write recovery remains open. FS-04.4, FS-05.4 and FS-07.4 are not closed by these runs.
FS-09.4 still needs the current native web operator path; API invocation is not UI proof.
Refresh the recovery export for the changed SharePoint/workbook graph before final
restore/closeout; the older export remains historical verified evidence. Native fresh
page/PDF acquisition, sitemap children and integrated signal/content/conflict scenarios
remain open. Full technical closeout/archive is not permitted yet.
