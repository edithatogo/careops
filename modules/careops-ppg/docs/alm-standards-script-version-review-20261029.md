# Managed standards-check script version review — 29 October 2026

The retained managed snapshot's on-demand standards check declares an older
script hash than the current repository script. The original hash matches the
script in commit `1288a2b9`; the current script matches commit `2bf80880`.
The later source adds dependency and edition recheck fields. A managed release
claiming those later fields needs a separately prepared and qualified release;
the earlier connected case-flow test did not exercise this standards flow.

## Bounded evidence

| Evidence | SHA-256 |
|---|---|
| Script hash declared in the saved managed-flow before/after definitions | `3d5e7b0a9501b15be121e5092ce4ac6324677b38ca87429fabe91480073b0ea2` |
| Script from commit `1288a2b9` | `3d5e7b0a9501b15be121e5092ce4ac6324677b38ca87429fabe91480073b0ea2` |
| Current repository script, also at `2bf80880` | `4bd9c4987356388fd519571acdb4318dbc73a0023d24e1f7a8f099f63b24574e` |

The 28 October before/after managed definition snapshots both show the selected
flow Stopped and owner failure alerts Off. Its saved graph has a manual request
trigger, six SharePoint reads, one Excel script call and six rechecks. Static
source inspection finds no workbook mutation in the current script; that does
not prove the bytes bound in the target or the effects of running the flow.
Its declared hash is a graph value, not a fresh authenticated download of the
bound script. No fresh native read, flow run, connection or write occurred in
this review. The snapshots are historical, not a claim about current live state.

The retained 21 October native storage receipt records an actual download of
the Office Script envelope. Its downloaded hash matches the retained local
envelope, and the script body hashes to the older declared value above. The
historical native file identity, drive and item ID match the saved managed-flow
script binding. This establishes a historical binding/content chain; that receipt
alone does not establish present bytes or execution. Private verification is retained in
`.local/owner-guide-recovery-20261029/alm-standards-historical-binding-review.json`.

## Current exact-target read — 29 October 2026

After the separate sourcing recovery reached its Stopped, alerts-Off checkpoint,
the existing qualified account performed a read-only exact-target check. Managed
flow identity, state, alerts, definition, connection references and script binding
were checked before and after the script read. The script's file identity, ETag,
length, version, modification time and path were stable around the downloaded
bytes. Its envelope hash was `bc3fbe653bd2bdecf2f1bbbe7e365630e36516fb04edac0085d8c2f6a232fe49`;
its body hash matched the older declared `3d5e7b0a...` value, not the current
repository's `4bd9c498...` value. Three offline guard tests and a retained-shape
fixture check passed before the actual read. No flow was activated or invoked;
there were no native writes. The private result and verifier are in
`.local/owner-guide-recovery-20261029/alm-script-current-read/`.

The version difference is therefore confirmed for the read at that time. It does
not prove a runtime failure or qualify the newer source in the managed target.

## Managed source candidate and existing newer script

A separate private source candidate for solution version `0.1.0.1` preserves the
38 existing templates, changing only the solution version and the standards-flow
template. It adds the current generator's relationship-recheck summary and uses
new, distinct placeholders for the newer script identity and body hash. Its
Office Script envelope contains the exact current repository source. The other
36 templates and all unrelated binding declarations match the original source.
The first corrected candidate was unbound and not deployable.

The first candidate mistakenly reused a binding token assigned to another
component. It was retained as rejected. A corrected candidate explicitly rejects
existing-token collisions and preserves all 192 binding declarations. Independent
comparison checked the exact action against the current generator, preserved the
existing unrelated token, and verified the new script body byte-for-byte. Sixteen
focused release-source and standards-context Python tests passed on Python 3.15.1;
those tests invoke the JavaScript context harness with fixtures. An attempted
standalone Node test invocation was stopped because that harness expects stdin;
it is not an additional passing test.

The existing working standards flow was subsequently found to reference a newer
script. A fresh exact-account read resolved its drive/item identity and verified
stable metadata around its downloaded content: the script body matches the
current repository source and the flow's declared hash. The flow definition,
references, state and alerts were unchanged across the read. No native write or
run occurred. Private readback is retained under
`.local/owner-guide-recovery-20261029/alm-existing-newer-script-read/`.

The existing verified script identity and hash were used with the retained
release bindings to materialise a separate private managed source. Review checked
the hydrated standards workflow against the prior release: apart from those two
bindings and the generated summary action, its parsed definition is unchanged;
the solution identifies version `0.1.0.1` and Managed `1`. This is a bound source
candidate, not an imported package or accepted runtime. No native change occurred.
The corrected candidate, bindings and review receipts remain under
`.local/owner-guide-recovery-20261029/alm-standards-candidate-20261029-v2/`.
The existing PAC 2.13.1 CLI subsequently packed this materialised source as a
managed package on the private external volume. Its SHA-256 is
`824a41f75bd991259a184bc830246a4fbe05fc6557723b69a6124787d0d2d845`.
The archive passes CRC verification and contains 21 members, including 18
workflow definitions. PAC unpack reproduced all 38 materialised source files
byte-for-byte. The private package and `pack-review.json` remain under
`<workspace>/PPG-private/alm-standards-candidate-20261029-2/`.
This was an offline build: target import/recovery, runtime and production use
remain unqualified and require the existing ownership and no-notification controls.

An independent comparison with the previously qualified managed package found
the same 21 member names. Seventeen workflow definitions are byte-identical;
the remaining workflow differs only in the verified script ID, script-body hash
and generated relationship-recheck summary. The solution XML differs only in
the version value. This narrows the proposed upgrade's source delta, but does not
prove how an import will affect target bindings, flow states or recovery. The
private `release-delta-review.json` is retained beside the package.

## Target upgrade preflight

The installed PAC 2.13.1 import help distinguishes a holding import from
`--stage-and-upgrade`, and exposes `--activate-plugins` and `--publish-changes`
as separate options. No import command has been submitted. A narrow package
delta does not imply a narrow native effect: Microsoft's [solution-flow import
guidance](https://learn.microsoft.com/en-ca/power-automate/import-flow-solution)
states that importing a solution can turn flows off and back on, while an update
to an existing flow retains its prior on/off state. Earlier qualification also
observed a selected flow's owner-alert flag reset to On on activation.

The earlier uninstall/reimport recovery was qualified with three unbound
references; the later read-only case qualification connected SharePoint. Do not
assume that older recovery proves restoration of the current connected target.
Before a proposed import, re-read the exact target's solution, all 18 flow states
and definitions, references, connections, ownership and notification effects;
record a target-specific recovery plan preserving the connected preimage and
verify that plan against the actual target. Keep all runs, scheduling and
notifications separately gated. These checks are pending: the saved PAC profile
previously reported sign-in-frequency expiry, shared storage is constrained, and
another lane has an in-flight native run. No new authentication or consent was
attempted during this offline preflight.

Before any runtime qualification, retain the existing package and native object
owners; refresh the exact script read and verify workbook, connection references
and their pins, reconcile the desired release and effects with their owners, and
prepare a fictional request and expected outcomes. A changed script or package
requires its own validated release and recovery. Activation can restore owner
alerts, so establish exact no-notification behavior before any authorized run.
This review does not authorize activation, a run, an email, a schedule or a
binding change. Production use, remaining runtimes and external resources stay
unqualified.

## Review disposition

The version difference is a release qualification hold, not evidence that the
earlier managed import or its separately tested case-flow operation failed. The
source history, historical native download and both managed definition snapshots
substantiate the historical comparison. The later bounded native read confirms
the older script bytes at the observed target; runtime behavior remains untested.
Private snapshots remain in `.local/six-track-blockers-20261028/`.
