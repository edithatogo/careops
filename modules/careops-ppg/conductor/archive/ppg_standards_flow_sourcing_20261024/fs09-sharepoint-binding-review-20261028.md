# FS-09.2 SharePoint retained-stage binding — implementation and review

## Implemented scope

Added the offline, copy-preserving `scripts/ppg_sharepoint_retained_stage.py` adapter.
Both independent normal/interruption recovery candidates now bind 17 metadata
reads and two content reads to the selected SharePoint stage using the existing
Standard SharePoint connection. The two former OneDrive download branches terminate
if retained files are unavailable. This deliberately qualifies retained-byte recovery
only; it does not implement fresh native acquisition. Existing OneDrive reads of the
hash helper and the Excel hash operation remain unchanged.

Both exact file GUID/ETag/length/version/path guards precede processing. The three
context/report/observation source-file pins identify the actual SharePoint document.
Existing catalogue, original-capture and claim guards remain; no such record or file
was edited. Neither source flow nor shared authentication was changed.

Microsoft's [SharePoint connector contract](https://learn.microsoft.com/en-us/connectors/sharepointonline/)
provides the shared metadata fields used by existing stable-read checks. Exact native
operation metadata confirms dataset/path and binary content inputs. The FlowAgent
resolver wrapper refused a non-resolver metadata operation; its root-folder resolver
also returned route-mismatch. Neither result is a SharePoint access denial or runtime
qualification. The supported existing M365 SDK route retrieved the exact target flow.

## Native save/readback

The normal recovery candidate passed native preflight with no validation warnings
or errors, and all three existing connections Connected. A definition-only preview
showed trigger and references unchanged. One journaled save applied the candidate to
the existing owned Default recovery flow. A second previewed/journaled edit corrected
two report paths found during review. Final whole-definition CLI readback matches
the locally generated candidate under the existing narrowly qualified projection
(authentication parameter annotation and identical page-action reference aliases).

Eight final checks pass: definition parity, all connection-reference metadata unchanged,
Stopped, alerts Off, unchanged creator, unchanged trigger, valid runAfter scopes and
absence of the retired OneDrive stage path. This task performed two definition saves
and zero flow runs/activations, source/capture/claim/file mutations or notifications.
Private exact evidence: `.local/fs09-sharepoint-bound-20261028-v1/`, especially
`normal-save-intent.json`, `report-path-fix-intent.json`, `preflight.json`,
`target-flow-final.json` and `final-native-readback-proof.json`.

## Review fixes and tests

Review added exact native-URL/site/path validation, preserved optional profile shape,
and corrected both historical stagingPath report fields. Five fictional adapter
regressions plus seven existing page-integrated acquisition tests pass on repo-local
Python 3.15.1 (12 tests). Known communication-action scans pass on both local candidates
and final native readback; native owner failure alerts are explicitly Off. These scans
do not replace a current destination-effects/external-helper preflight before running.

## Remaining work and false-completion audit

The normal retained recovery graph is saved/read back; the interruption candidate is
local only. FS-09.2 remains partial for the final fresh-acquisition graph, and FS-09.3/4
remain unqualified at runtime. Refresh exact destination effects, helper/source/claim/
stage pins, digest preference and unused namespace/lease before the first controlled
interruption run. Keep runAllowed=false meanwhile. Then save/read back the interruption
candidate and qualify incomplete-new-write recovery, normal replay and operator use.

No fresh native page/PDF acquisition, sitemap-child download, integrated signal/content
conflict scenario or full acceptance is inferred. The current user retains native
downloading as required. The track is not complete and must not be archived.

## Interruption graph and runtime preflight follow-through

The single 90-second qualification pause after a newly created association occurrence
was previewed, journaled, saved and exactly read back on the same Stopped target. Both
normal and interruption candidates now have native save/readback evidence (three
definition mutations total including the two-field report fix). An exact native
run-history read still returns an empty array. No activation or invocation occurred.

The same-client SharePoint preflight at 12:03Z passed destination settings/effects,
all protected record and file pins, both stage hashes and the unused receipt namespace.
A fresh account-matched native preference read again reports failingFlows=false.
These are scoped preflight checks, not full runtime-effects qualification.

A further review found the existing Excel hash runtime workbook still uses personal
OneDrive. Prior [native hash qualification](../../../docs/supplied-byte-hash.md) records
Excel normalising/saving a workbook revision despite no workbook calls in the script.
Personal-library push effects are unapproved; do not assume a script with no workbook
calls cannot produce a file event. Keep runAllowed=false while allocating and
qualifying an isolated hash workbook in the selected quiet SharePoint destination.
Preserve the old workbook and helper ownership. This is a fix to the remaining runtime
route, not a new human approval requirement or an assertion that a notification fired.

The exact Excel Standard RunScriptProdV2 contract supports a SharePoint site URL as
workbook source. Its existing connection's native GetDrives resolver returned the exact
selected SharePoint evidence library uniquely. This qualifies the library-resolution
step only; workbook create/readback, action rebinding and actual invocation remain.
Private follow-through: `interruption-save-intent.json`,
`interruption-native-readback-proof.json`, `runtime-preflight-proof.json`,
`sharepoint-hash-workbook-drive-read.json` in the same private evidence folder, plus
`.local/weekly-failure-digest-cli-20261028-v1/user-details-read-proof-fs09-retained-preflight.json`.
