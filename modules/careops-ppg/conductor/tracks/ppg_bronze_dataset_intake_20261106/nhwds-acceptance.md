# NHWDS summary native acceptance

Commissioned on 7 November 2026 in the existing isolated bronze lane. This covers
the three published HTML summaries under user-confirmed private permission. It
does not cover full registered NHWDS cubes, a current dashboard export, HHS
joins or computed workforce measures.

| Independent dataset | Tables | Explicit source cells | Native retained files |
| --- | ---: | ---: | ---: |
| `nhwds_nursing_summary` | 4 | 161 | 7 |
| `nhwds_medical_summary` | 5 | 246 | 7 |
| `nhwds_allied_summary` | 2 | 187 | 7 |

Each dataset has its own control List, library, hourly serial admission flow and
owner-local 300-second worker job. No combined source importer or watermark is
introduced. The seven files are the unchanged original HTML, actual HTTP proof,
cell Parquet, complete-page Parquet, copyright and disclaimer notices, and an
immutable completion manifest. The original is stored as inert `.html.source`.

All six native stores passed exact ownership/schema/versioning and notification
effects checks. All three flows were created stopped, read back against the
candidate definitions and existing qualified connection references, then started
with failure alerts off. Each has a successful real recurrence admission run.
Workers verified complete local source/Parquet fidelity before native delivery,
checked admitted original native ID/bytes/hash, completed file readback, and used
ETag-protected Complete transitions with exact control-field readback. Separate
completed-batch replay passed for every dataset.

Native mutation journals show seven successful file-create sends and two CLI
control writes per dataset: source Acquired creation and Complete checkpoint.
Cloud admission is retained separately in flow-run receipts. Replay and later
worker checks did not duplicate native files. No source/observation identity or
human-owned field was rewritten to complete this work.

## Ongoing execution and recovery

Each LaunchAgent invokes only its literal dataset worker with `--acquire`.
Acquisition is attempted once daily after 07:00 Australia/Brisbane, retaining
conditional-response proof and previous originals. The 300-second interval is
an owner-local scheduler interval; execution can be delayed/coalesced while the
machine sleeps or a job is running. Hourly cloud admission remains independent.
The owner must be logged in and the computer awake. This is not hosted uptime.

Nursing and medical passed manual completed-batch replay after the user
authorized release of both preserved worker locks. The first post-release
timer cycle recorded SDK coordinator deferrals for nursing and medical and
a missing SDK cache probe file for allied. The following natural cycle
completed for all three with exit code 0. Allied started at 16:01 Brisbane
and nursing and medical started at 16:02 on 7 November 2026. Initial
failures and the exact abandoned lock copies remain in private evidence.

Only the NHWDS preflight read budget was extended to 180 seconds; SDK ownership,
identity, source, permission, definition and connection checks remain intact.
Exact coordinator-busy errors are explicit deferred receipts and permit the next
normal scheduled check. They do not claim Complete, remove a lock or retry an
uncertain native mutation. Authentication, MSAL cache-lock, HTTP, owner-drift and
timeout errors remain failures. Four focused deferral cases include a real
nonzero child-process error shape; the existing fidelity/file/delivery checks
also passed at this commissioning milestone. First failures remain retained.

## Evidence and ownership

Private bindings, originals, acquisition state, all native readbacks and journals,
flow runs and scheduler/worker receipts remain under the existing
`.local/bronze-nhwds-native-20261107` and source roots. Native object identifiers,
authentication context and operational evidence are not moved into Git. The
current chat `01a1af72-f065-78a2-b895-8d16b0c0d097` retains only these three exact
NHWDS scopes in its recorded standard Git worktree; other native owners, main,
MSAL locks and the separate ERP lock remain preserved.

On 8 November Brisbane time, all three scheduled workers acquired the source
and matched the commissioned source hash and batch ID. Each worker read back
one known Complete batch from its dedicated SharePoint control List. Allied
completed at 06:59, medical at 07:02 and nursing at 07:09.

Future publisher schema and release changes,
full NHWDS cubes, directory registration, wider Phase 3 expansion and Phase 4/main
integration remain separate. The [operator runbook](../../../docs/bronze-nhwds-summary-intake.md)
provides literal entry points and resume instructions.
