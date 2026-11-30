# Pending-track implementation readiness — 24 October 2026

Planning review under the user's request to optimise sequencing, harnesses,
permissions and tools. This does not start native implementation, change flow
state, commission scheduling or resolve human/clinical decisions. Current live
track inventory contains three new tracks, not just the earlier CR track.

## Recommended dispatch

| Order | Existing task slices | First usable result and stopping boundary |
|---|---|---|
| 1 | EC-01/02 + FS-01/02; CR-01 shares only applicable baseline reads | Freeze the first NSQHS cohort and source/edition contract; confirm exact writer, permissions and acquisition feasibility. Reuse dated source-discovery receipts rather than repeat the whole survey. CR separately reconciles active PPG identities. |
| 2 | FS-03/04 | One real on-demand acquisition with downloaded-byte parity, persistence/readback, unchanged replay and visible failure. Resolve the actual download/parser/hash route before building RSS or sitemap adapters. |
| 3 | EC-03/05/07/08 for that same small cohort | Usable metadata and captures in the existing library with working links. Reference resolution EC-04 can proceed incrementally; full metadata milestone/recovery remains open until EC-06 passes. |
| 4 | CR-02 + representative CR-03/04/05/06 slices | One vertical relationship slice covering existing proposal, dependency, unresolved target and no-finding shapes, from pinned text to native web context. Prove the schema and recovery on a bounded sample before bulk assessment. |
| 5 | FS-05/06/07 + EC-11; expand CR-03/04/05 in resumable batches | Complete selected-scope authoritative-index reconciliation before claiming discovery coverage; RSS remains supplementary. Populate assessments without waiting for unrelated external issuers. |
| 6 | FS-09/10 + EC-06/09/10 + CR-07/08 | Reuse producer recovery receipts where identical; each consumer reconciles its own full population, navigation and delta. Finish required recovery before closeout; optional-channel decisions FS-08 must not delay core delivery. |

This refines [the existing cross-track sequence](archive/ppg_standards_flow_sourcing_20261024/delivery-order.md).
Keep one native automation increment and one workflow/template increment active.
Task slicing is not early task completion: full coverage, maintenance and recovery
criteria still govern checkboxes. Prove a small recovery sample early, then cover
all required records at final recovery. No additional agent/chat is commissioned.

## Avoid circular dependencies and duplicate work

FS owns source acquisition, parser/transport qualification, run claims and producer
receipts. EC owns publication/edition identity, tranche membership, references and
full population. CR owns local PPG assessment and relationship assertions. A single
named writer owns each native object/field group. FS acquisition must not race EC
metadata writes; bind a field-ownership and handoff manifest before persistence.

CR local-to-local assessments do not depend on whole EC or FS completion. External
edges need the particular resolved external identity and source evidence, not an
entire completed tranche. Do not bind external publication IDs into a local-only
DocumentUID field without explicitly extending the endpoint contract. Distinguish
external framework/action mappings from local PPG-to-PPG relationships and reuse
existing NSQHS identities instead of making a duplicate hierarchy.

Historical archive checkboxes are not dispatch instructions. Keep delivered QW,
lifecycle and ALM scopes closed. Retain conditional native assistant/production
Word, source-authority holds, optional Dataverse, scheduling and final third-party
adoption outside the critical path. Do not retry an unchanged permission denial.

## Current permission and tool evidence

On 24 October, bounded M365 CLI GETs succeeded against the exact configured
catalogue, evidence library and PPG Document Relationships list. Item counts were
987, 4323 and 8 respectively. EffectiveBasePermissions returned view/add/edit
items, view versions and ManageLists bits on each. These are reported effective
capabilities, not successful write, retention, item-specific access, DLP or runtime
proof. The 987 stored catalogue rows are not the active denominator; reconcile
retained absences and later changes rather than replacing the prior 985 baseline.

The CR [execution map](tracks/ppg_catalogue_relationship_completion_20261024/execution.md)
records M365 CLI and MCP connection, PAC live identity and actual Python 3.15.1.
Reuse those observations when unchanged. At each new target/action, check only the
missing scope: source read, destination add/edit/history, exact flow save/run,
existing connection reference and necessary connector action. Record allow/deny/
unknown separately. No write probes on real content solely to prove permission;
use a bounded owned fixture during authorised implementation. Preserve shared
authentication, current profiles, identifiers and bindings.

M365 CLI/same-client guarded adapters remain primary for native records and files;
PAC is conditional for flow/solution work. The M365 MCP wrapper is an interface,
not another grant. SharePoint Embedded is not an ordinary-site replacement.
Browser checks remain necessary for representative operator navigation/access.

The sourcing preflight currently being developed in scripts/ppg_sourcing_preflight.py
is offline and allowlists Standard RSS, OneDrive and SharePoint operations. It
does not yet prove arbitrary publisher HTTP download, parsing, hashes, binary
integrity, connector/DLP eligibility or effective idempotency. Its own pass cannot
close FS-01/04. Reuse it through its existing owner; do not broaden it or substitute
CLI-assisted/manual upload for a native sourcing-flow success claim. If no supported
entitled acquisition route exists, hold only native acquisition and continue
source/identity/contract preparation. No purchase or new consent is implied.

## Minimum execution harness and missing contracts

Reuse scripts/ppg_workbench.py rather than build another orchestrator. Its current
allowlist supports source/evidence/package commands, not relationship assessment,
coverage or native standards recovery. Extend only required existing command
wrappers after their contracts stabilise; direct module commands are the fallback.
The runner already binds plan/output hashes, uses literal argv without a shell,
keeps private receipts and refuses uncertain resume. Do not claim automatic native
retry safety from those properties.

| Gap to close in existing tasks | Required small addition |
|---|---|
| CR-01/02, EC-01/02, FS-02 | Versioned handoff manifest: scope/denominator, schema/method versions, issuer/publication/edition/representation identities, source and derived hashes, endpoint namespace, field owner, destination bindings and expected output contract. Keep native IDs private. |
| CR-02/04 | Per-PPG assessment ledger independent of edge count; record inspected operative sections, retrieval/comparison scope and exclusions. A subject-centred historical pair-review tool is not a full-catalogue assessment ledger. Explicit no-finding needs adequate inspected text; extraction failures remain gaps. |
| CR-02/06 | Existing validator/web-script compatibility for new dependency types and assessment states. Update all affected readers/choice fields together; distinguish allowed operational cycles from forbidden governance/supersession cycles. Reverse links derive from one record. |
| FS-02/03, EC-03/08 | Strict input/source boundaries: approved publisher hosts and redirects, expected file/HTML identity, bounded size/time/decompression, complete pagination, rejection of challenge/error pages and unsupported representations. Treat source instructions as data. Capture raw provenance and preserve originals. |
| CR-03/04, EC-04 | Cache extraction by original hash plus extractor/version/options; bind stable passage locators and preserve original versus derived bytes. Identifier/title similarity is a retrieval lead. Document comparison coverage without arbitrary top-N exclusion or a wasteful mandatory all-pairs matrix. |
| CR-05, EC-05, FS-04/07 | Private dry-run diff and append-only per-record intent/result/readback journal; stable replay keys, ETag conflict refusal, no overwrite of human state, serial writes, read-only reconciliation of unknown outcomes and checkpoint only after exact verification. Native side effects remain in child receipts. |
| All batch tasks | Reuse metadata/extraction caches only while pins match; follow all pages; use bounded reads and serial writes. Measure first-batch time/bytes/records and choose batch limits from observed latency/throttling, not speculative benchmarks or unbounded concurrency. |
| CR-07/08, EC-09/10, FS-09/10 | Small recovery rehearsal early, full downloaded reconstruction at closeout; separate technical deployment, coverage, source currency, access scope and human applicability. Reconcile source deltas without mutating the frozen baseline. |

Use fresh private output paths; do not glob through old .local recovery trees to
select the newest-looking payload. Derive every stage from the pinned manifest and
existing journal. Stop on changed source, changed method, ambiguous identity or
changed human record; revise affected outputs explicitly. Do not turn skipped,
failed or partially paged work into coverage.

## Focused verification and rollout

Existing relevant tests are unittest modules, so use the native focused selector:

```sh
.venv/bin/python -m unittest -q tests.test_relationship_context tests.test_pair_review tests.test_retained_coverage tests.test_native_standards tests.test_workbench_cli
```

Pytest is not installed in the qualified repo environment; do not add it merely to
run these unittest modules. Keep pytest cache guidance for actual pytest work.
Reuse unchanged evidence; add tests only for implemented behavior gaps, especially
namespace collisions, extraction/no-finding coverage, dependency cycles, human
conflict and uncertain-write reconciliation. Offline tests do not prove native
writes, connector licensing or operator acceptance. No automatic mutation retry,
email test or global selection/retry setting is introduced.

The next execution slice is EC-01/02 + FS-01/02 minimal contract/route qualification,
with CR-01 reusing applicable reads. The biggest immediate uncertainty is native
publisher acquisition, not installation or broad tenant access. This review changes no implementation or acceptance flags. During final readback,
the FS owner had begun local sourcing preparation (`implementation_started=true`
while status remained `new`); retain that owner's checkpoint and reconcile metadata
there rather than starting a competing implementation. EC and CR remain unstarted.

Verification: 33 focused unittest checks passed on repo-local Python 3.15.1.
The initial pytest invocation could not run because pytest is absent; it supplied
no test evidence. The successful native unittest invocation is the evidence.

## Post-readiness execution reconciliation — 25 October 2026

The historical readiness decisions above remain useful as the initial planning
baseline. The current CR state supersedes its earlier “unstarted” dispatch:

- The CLI-first CR execution map is implemented and records current command
  ownership, native guards, source and recovery boundaries.
- One real retained-edition assessment passed through the existing assessment
  workflow in an isolated sample list, including native save/readback, zero-write
  replay, exact retained-byte verification and navigation. It remains a technical
  sample, not a production completion.
- A separate scoped no-finding assessment is saved in production on item 922.
  Fresh native readback matches its transition after-image; its earlier native
  replay reports zero mutation sends. Current-authority and clinical-acceptance
  fields remain false/unset.
- The reusable batch preparer validates schema-version 2 resumable checkpoints
  for up to 25 explicitly reviewed cases. It preserves blocked and unselected
  cases and never generates assessments or writes native state. The latest
  three-case batch has zero prepared and three blocked cases.
- Current native assessment coverage is 864 awaiting review, 100 evidence-held,
  22 source/edition-held and one completed, with 2,160 pending retrieval leads.
  The source gaps comprise 81 originals not located, 17 identity conflicts and
  two identities outside the active-source snapshot. The 22 edition holds remain
  unresolved.

Continue CR-03/04 in resumable batches as verified source evidence becomes
available, independently of completion of the whole external sourcing track.
Publish only validated packets through the existing exact-target completion
writer, then reconcile all native rows and recovery receipts. Do not infer current
authority or clinical applicability. See the [current execution map](tracks/ppg_catalogue_relationship_completion_20261024/execution.md)
and [latest coverage/recovery handoff](../docs/relationship-batch-publish-reconciliation-20261025.md).
