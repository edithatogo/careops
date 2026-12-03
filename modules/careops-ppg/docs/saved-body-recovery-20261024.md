# Saved-body qualification and operating handoff — 24 October 2026

The selected native saved-body DOCX/package route is technically qualified,
including controlled post-claim interruption, same-revision recovery and unchanged
replay. This supersedes the saved-body qualification holds in the dated
[package closeout](package-closeout-20261023.md) and
[implementation handoff](lc05-em-up-ce-handoff-20261023.md).
The isolated qualification profile is restored to its normal 100-action definition
and Stopped/Off state. Existing working profiles, failed outputs and edited
revisions remain preserved. No production replacement or schedule was introduced.

## Native proof

| Check | Actual observed result |
|---|---|
| API draft versus published designer | Designer publication followed by full definition readback. Only the temporary Terminate action and its dependency differed from the normal logic. An unintended empty condition row was removed before invocation; expressions were subsequently equal. |
| Controlled post-claim interruption | A new fictional revision started with no outputs. The native run committed, reread and validated the saved-body claim, then deliberately terminated. All 174 actions were retrieved across two pages; package creation/move and receipt commit were skipped. |
| Independent partial-state readback | The saved DOCX and both immutable claims existed and matched hashes/pins. ZIP and completion receipt were absent. |
| Same-revision recovery | Restored the normal published graph and reran the same request/revision. The run succeeded, reusing both claims with GET and skipping DOCX creation/move; only the missing ZIP and receipt were created. All 173 actions were retained across two pages. |
| Actual output verification | The 65,917-byte saved DOCX matches its ZIP member exactly. The 2,889,104-byte ZIP passed CRC and all five manifest-member size/hash checks. The 6,789-byte receipt binds the saved body, final job and both claims. |
| Unchanged replay | A separate run succeeded. All four DOCX/ZIP creation/move actions were skipped; generated-claim, saved-claim and receipt operations used GET. All five file hashes and native pins were unchanged. |
| Preservation | The earlier deliberately edited revision retained all five file hashes/pins. Request, case and catalogue fields, item identities and ETags stayed unchanged. No source or case writes or sends are recorded by the receipt. |
| Restored state | Temporary stop removed. Normal action logic, flow identity, creator and logical connection references retained; fresh API readback and Details show Stopped/Off. |

The actual native request used `catalogue-current` intake and its expected case
identity matches the final job. This proves technical admission and saved-byte
package handling for that selected fictional case. The receipt intentionally
retains `existing-frozen-package`, `caseCurrencyEstablished=false` and
`DRAFT / HUMAN CHECK REQUIRED`; no current-policy judgement or approval follows.

Comparison details remain explicit. Designer round-tripping omits empty action
`runAfter` objects and the exact default connector authentication annotation;
no expression or input parameter change was accepted. Final published responses
retain the same Embedded logical connection references but omit resolved
`connectionName` values. Native connector execution succeeded; the final response
alone does not re-prove underlying connection-ID mappings. Publication changed
the workflow revision identifier, while the flow/entity identity and creator
remained stable. Record comparisons excluded only response-scoped `odata.id`;
`Id`, `odata.editLink`, `odata.etag` and every other returned field matched.

## Operating and recovery route

1. Use the existing qualified profile and pinned inputs. Keep the trial Off except
   for a deliberately bounded qualification. Inspect actual send-capable actions
   and current runs before activation; this profile has no known email actions.
2. Treat an API-saved draft as preparation. Publish through the supported designer,
   then reread the executable definition and logical references before invocation.
   Native publication can activate this manual profile; read its actual state and
   stop it when the bounded operation is complete.
3. For an unknown run result, retain the existing handle and complete native action
   pagination. Do not resubmit merely because a polling/read command failed. The
   generic helper lost an action-read error; raw-file GETs with retained stderr
   recovered the same run evidence without another mutation or sign-in.
4. A saved DOCX without its verified immutable saved-body claim remains uncertain.
   Preserve it and reconcile its original run, or prepare a new revision. Do not
   manufacture a claim or weaken byte equality to adopt uncertain output.
5. After a verified claim but before ZIP/receipt completion, the normal profile can
   recover the same unchanged revision. Require claim GETs, preserved DOCX/claim
   pins, exact downloaded ZIP members and completion receipt before acceptance.
6. A completed unchanged replay must skip output writers and reuse claims/receipt.
   Changed source, edited output, changed claim or conflicting receipt remains a
   hold; preserve the failed/edited revision and use a separately prepared revision.
7. Restore the normal definition and Off state and read them back. Preserve all
   earlier evidence. Actual review, authorisation and issuance remain separate.

## Scope and evidence

UP-04's selected automated saved-byte parity/recovery requirement is complete;
UP-05's corresponding operating handoff is delivered. Prior qualified cover,
existing-artifact, full-review and optional PDF routes retain their dated scopes.
This saved-body profile itself still refuses PDF. New document shapes, preferred
SharePoint creator entitlement, production adoption and deferred third-party
acceptance are not established by this trial.

Detailed definitions, handles, raw native pages, output downloads and independent
assurance remain private under `.local/saved-body-recovery-20261024/`; earlier
first-run/edit proofs and guarded mutation receipts remain under
`.local/saved-body-native-20261024-SVyfrC/`. `final-assurance.json` records the final
preservation and scope results. No premium connector, permission, billing,
connection creation or authentication change was used.
