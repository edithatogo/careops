# Local AI repository maintenance harness (2026-12-03)

Owner-requested optional source candidate. Existing parent suite CI/CD,
privacy, native platform and protected merge gates remain controlling.
Source base: 28d03a7a239fbafcd2b129ac7432705858cfeb66.
Related destination-policy reconciliation PR #384 remains separate.

| Package | Candidate scope | Receiving gate |
|---|---|---|
| LAI-01 | Digest-pinned CPU llama runtime, one 7B cache, isolated model requests | Exact Python 3.15.1, CPU health, real token count, JSON grammar, namespace and negative controls |
| LAI-02 | Deterministic-first PR review and bounded Python diff3 candidates | Upstream PR-Agent lock/runtime, synthetic and held-out merges, real static checks |
| LAI-03 | Issue readiness, constrained classification and TF-IDF duplicate candidates | Synthetic issue corpus, idempotent owner-preserving labels/comment, licence review |
| LAI-04 | Static diagnostic repair candidates, original failure replay and bounded retries | Exact failing-command/test replay in qualified filesystem/network sandbox, privacy and current-head acceptance before any mutation |
| LAI-05 | API/CLI/workflow doc-drift and tag notes | Synthetic drift and release range checks; qualified comment/draft-release route separately |
| LAI-06 | Weekly local scanner digest | Verified scanner invocation, metadata-only findings and single-issue update |
| LAI-07 | Strict ty 1.0.0 sole-checker migration target | Compare same scope against existing mypy, validate diagnostic parity and performance, then remove active mypy declarations, invocations and hash-lock entries in one qualified migration |
| LAI-08 | Runner qualification and receiving integration | Cold/warm disk/RSS/latency receipts, cache scope, no artifacts, all exact-head checks, reviewed merge and main verification |

No active repository-wide mypy replacement, auto-push, cloud provider,
automatic release or native business action is authorised by a source
candidate. All operational switches default off. Qualification and normal
integration are open. See [operator design](../../../docs/local-ai-workflows.md).

## Receiving security correction — 4 December 2026

#387 exact head af4adf51742f0636da81e6175468570339deee97 had shared workflow security failures for
workflow_run, issue_comment and broad issues-write permission, plus a harness
failure caused by a fictional Git credential-output fixture. The first safe
candidate removes the high-risk triggers, uses explicit default-branch manual
PR/CI-repair dispatch with canonical same-repository/current-head checks,
keeps triage/audit read-only, and removes the need for dummy credential output
while retaining the invocation/rejection test. Public summaries emit only
candidate category and digest rather than raw model content. No exemption,
new authority, activation or weakened gate. Automatic CI discovery, qualified
filesystem isolation, publication and write authority remain follow-up slices.
Reconcile descendants and exact receiving main before claiming integration.

Receiving reconciliation: merge current main `6bc9ee8faaa5bff6de37822926338515b5b8e0e9` into the LAI branch.
Keep all current-main privacy policy, scanner, exact review, guard and workflow
bytes; older #384 copies on the LAI branch are superseded, not reintroduced.
Retain the 27 new LAI paths and reconcile the explicit inventory and track link.
This is source reconciliation only; old branch checks do not qualify the new
head. Descendant stacked branches must receive this revision independently.

## Frontier continuation — 3 December 2026

CareOps is the reference implementation; promote the smallest proven reusable
slice to repository-standards only after exact receiving-main, independent
replay and cross-repository qualification. Do not create a second portfolio
orchestration framework. Owner direction selects strict ty as the sole target
Python type checker; complete same-scope diagnostics and speed comparison,
fix regressions, replace active mypy invocations, configuration, dependency
declarations and regenerated hash locks together. Preserve historical receipts
and independently pinned modules until their owner-qualified migration. No
weakening of required checks, blanket ignores, or simulated parity.

Sequence: receive #384 and #387 independently through their existing owners,
then retarget the continuation to actual receiving main. Reuse EF task packets,
gateway and isolation; N06/N09 remain separate optional operational inference
and native authority. Reuse PAC/Microsoft ALM validators, not a duplicate engine.

| Package | Deliverable | Acceptance |
|---|---|---|
| LAI-09 | Reconcile receiving heads, review findings and privacy/security gates | All current-head required checks and independent review |
| LAI-10 | ReviewBench corpus eligibility and native adapter | Pin corpus and judge; 25-task adapter smoke then all 219 tasks, per-case outcomes, no golden leakage |
| LAI-11 | Compact model/quantisation tournament | Deterministic and current 7B baselines versus Qwen3.5-4B, Nanbeige4.2-3B, other rights-cleared compatible candidates; measure quality, warm/cold time, RSS and disk before promotion |
| LAI-12 | Native deterministic repairs then constrained generation | Safe Ruff fixes, attributable diagnostic families, original failure and clean replay |
| LAI-13 | Semantic merge resolution | Git merge-tree, approved rerere, AST/schema rules; held-out behavioural replay for both parents |
| LAI-14 | Selective repository context | Exact-head file/hunk partition, token counts, callers/tests/schemas, stable finding deduplication; account for all files or abstain |
| LAI-15 | Independent verifier and receipts | Trusted test selection, immutable base/head/patch and validator identities; separate clean verification, no model-written pass claims |
| LAI-16 | Calibrated routing | Risk/coverage curve, no-model baseline, budgeted escalation, uncertainty/abstention |
| LAI-17 | Optional retrieval and ranking | Lexical baseline before embeddings/rerankers or learned patch ranker; promote only on held-out incremental benefit |
| LAI-18 | Native ALM repair oracles | Reuse PAC, Power Query, TOM/TMDL and existing schema validators; no tenant actions |
| LAI-19 | Recursive self-healing and learning | Same task identity, bounded attempts/depth, repeated candidate detection, independent replay, kill switch and rollback; proposal only |
| LAI-20 | Optional fine-tuning | Rights-cleared, temporal/repository-separated repair triples; no private records, test/golden leakage or automatic weight promotion |
| LAI-21 | Champion/challenger and archetype handoff | Frozen offline benchmark plus new temporal holdout, prospective review workload, protected promotion and portable versioned receipt |

ReviewBench pinned source revision:
`86b8fd643e7bbcf41d1cdddd54cc450a420075d1` in review-bench/ReviewBench,
`corpus/manifest.json` Git blob `c12d9f760bd4d79965e5870eb860cbcf78c07c9a`.
Full corpus: 219 PRs; smoke subset: 25 (not an independent holdout).
At this revision 193 pass the 50-file filter and at most 185 pass both that
filter and the optimistic two-byte-per-changed-line lower bound on the 8,000
byte diff. Actual eligibility is lower or equal; the manifest does not contain
patch byte counts, complete representations or model token counts. No executed
or scored cases are claimed. Target all 219 review attempts with explicit
incomplete/abstain statuses and category/severity/language/size-stratified
precision, recall, critical errors, latency, cost and reviewer burden. Use
upstream agent contract and local runner, pin judge/configuration, report
official and alternative judging separately. Never consume golden labels in
review inference or tune and claim the same corpus as an independent holdout.

Recursive improvement: event -> exact identity -> native checks -> constrained
proposal -> independent verification -> bounded retry on a new state -> reviewed
candidate or abstention. Keep a metadata-only receipt of outcome and model,
prompt, policy and validator revisions. Learn candidate rule/prompt/model
changes on separate development evidence; require a frozen comparator, new
temporal holdout, negative controls, independent review and normal PR gates.
Never let an agent edit its own tests, permissions, budget, policy, reviewer,
benchmark, protected branches or promotion criteria to accept its own changes.
No persistent autonomous retraining, arbitrary commands, live credentials,
native writes or email. Operational switches remain off; publish no raw logs.

Owner decisions before enabling: public issue/comment or summary publication
versus private advisory evidence; isolated self-hosted higher-resource compute
versus public CPU runner; allowed scope of auto-created repair PRs (never
auto-merge or approve); and whether any external benchmark judging is permitted.
Confirmed boundaries: public branch and summaries are publication; current
network namespace is not filesystem isolation; exact candidate changes require
independent replay; stale or duplicate retries must fail closed. No claim of an
actual disclosure or successful exploit without evidence. Preserve all source
inventory, Presidio/Gitleaks and existing owner approval controls.


4 December: #384 and #408 are received; #387 branch is reconciled to current main. Preserve the new read-only dispatch and summary boundaries while receiving this continuation. Implement obvious fixes independently of full benchmark completion.

## LAI receiving runtime correction — 6 December 2026

At `e450486608c33032aac22eb6f30bb3b171d4fc75` the hosted source-boundary suite reported five
runtime-bootstrap naming/expected-version contract failures (job 145553450411).
The shared workflow checker rejected the malformed local action reference in
the qualification job (job 145553450649). Align the five existing setup steps
with the parent contract, pass EXPECTED_PYTHON explicitly and verify it before
creating the environment, and use the same exact pinned setup path for the
qualification job. No new runtime, changed acceptance test, scanner exception
or activation. Re-run the existing checks against this new head.
Other OpenGrep findings and the redacted privacy refusal remain open; a source
fix does not waive those gates. Reconcile the dependent LAI PRs in order.

### LAI-10 strict typing correction — 6 December 2026

Exact job 145553937319 at `03d0d7f2ab0b9b25606ba23dfa7b1d3a176ea15a` reported a truthiness-test-of-none-union
diagnostic for the executable search path. Explicitly distinguish absent and
empty strings; retain the existing negative test for both and the same refusal
before any process or file is created. Receive the hardened runtime setup from
#387. No benchmark execution or new model performance is claimed.

### LAI-12 / LAI-19 first implementation candidate

Reuse the existing repair and merge feedback loops; stop repeated candidate
states rather than spend the remaining budget on a cycle. Three distinct
attempts remain possible. The existing CI preflight now tries one isolated,
native Ruff safe-fix pass on the reproduced diagnostic, accepts only a
changed candidate confined to the original enclosing AST block with syntax
and full E/F checks, and skips model provisioning on that advisory result.
No automatic write, arbitrary command, unsafe fix or behavioural acceptance.
Synthetic controls cover repeated and distinct candidates, scope escape and
validation failure. Exact Python 3.15.1 and hosted qualification, complete
independent replay, cross-event budgets, durable metadata-only learning
receipts and owner-approved promotion are pending.

6 December receiving: inherit current LAI parent 31a9d03ed968578b38ce81abc7ffd1b6f68323a4, its metadata-only advisory boundary and exact runtime controls. Preserve native-first repair and bounded-cycle tests; no activation or write authority.

### LAI-07 migration qualification candidate

Six active source scopes are checked with the exact 3.15.1 runtime and existing
module-specific hash locks. Preserve the existing 3.13 static target for the
two root planning scopes during comparison (the executable runtime remains
3.15.1); use the existing 3.15 static target for Approve and Decisions.
Use ty 1.0.0 with all rules as errors and explicit interpreter selection.
The existing local-AI qualification workflow now has a three-group comparison
matrix covering the two root scopes, three Approve scopes and one Decisions
scope; each reports both exit status and elapsed/RSS, plus negative controls
for argument and return-type diagnostics. No change to existing required checks.
These controls are necessary, not sufficient, for strict mypy replacement:
reconcile untyped-definition and Any checks with existing Ruff ANN rules and
other explicit controls; inspect unreachable-code and suppression semantics;
resolve each actual diagnostic without ignores or reduced scope. Compare
development canary separately with exact preview locks and repeat timings.
Then remove active mypy invocations, tool configuration and lock entries,
regenerate affected exact locks and dependency inventory and preserve pinned
historical/shared donor trees. Do not remove the comparator before its receipt.

6 December: receive #403 at 8317bfe6d352fcdca65fdca7b1eeb3ddf2a740aa. Use the same verified repository-local
runtime bootstrap for the comparison matrix; retain all existing scopes and
checks. #407 supplies the observed negative-control correction and source fixes.

### First measured type migration result

At the LAI-07 comparison head `4ff8dd77287d822adaad0b7cbb9f0908793af6f4`,
all six mypy scopes passed; ty passed one (Approve M365 pilot) and rejected five.
The synthetic argument/return negative controls both rejected as expected.
The observed cold/single-run mypy/ty elapsed seconds were 0.79/0.02 and
0.11/0.01 for root planning scopes; 1.52/0.05, 0.53/0.05, 0.23/0.04 for
Approve scopes; 1.14/0.06 for Decisions. These are non-repeated diagnostic
runs, not a performance qualification. Do not remove the existing gate yet.

First remediation: explicit override in native-roadmap test; retain the exact
two deliberately malformed pilot-profile input cases and assertions, type
their heterogeneous fixture boundary as object before the existing casts.
No suppression, changed expected result or production behaviour. The parent
comparison identified additional override, disjoint-cast, redundant-condition,
unsound assignment, deprecated context-manager and incompatible argument
diagnostics in Approve and Decisions; review trust boundaries before changing
them, never remove runtime guards merely because an annotation implies a
narrower type. Independently owned modules and the development canary remain
open. Rerun both checkers and negative tests at each receiving revision.

First receiving candidate `9e40692d294de7f0c18a61e670be729b949cafa5`:
native-roadmap mypy/ty both passed, pilot-profile retained one disjoint-cast
diagnostic in the existing malformed-boolean loop. Keep all six original
malformed values and ValueError assertions; place the intentional test-only
cast at an explicit object-typed function boundary so no runtime conversion
or guard is introduced. Recheck at the new exact head.

At `77bfc287305a14aa1aca712858f3228bf8349300` both portfolio
source scopes returned zero from both type checkers, but the negative-control
job remained red despite exit status 1 from each checker. Diagnostic identity
was not retained. The next increment uses a valid identifier-shaped temporary
Python module name, explicit mypy error codes, full ty diagnostic format, fixed
literal comparisons and synthetic-only diagnostic output. This tests a likely
fixture defect; neither checker is accepted based on exit status alone. If it
still fails, use the emitted synthetic evidence rather than changing acceptance
criteria. Other module scopes, strict diagnostic equivalence, existing gates
and active mypy removal remain unchanged.

Deliver each separately qualified source slice first; full ReviewBench,
specialist tournament, fine-tuning and all-module completion are research or
portfolio milestones, not prerequisites to independent working capabilities.
Preserve actual receiving privacy/security, type-scope and native-write gates.

### Exact ty negative-control correction — 4 December 2026

Portfolio job [144239110495](https://github.com/edithatogo/careops/actions/runs/47102357369/job/144239110495) at `6fe26036083974c1b5978d01a927ed4a049ac79e` reports mypy=0 and ty=0 in both existing portfolio scopes. Both tools reject the fictional wrong return/argument fixture (exit 1). The pinned ty binary reports `invalid-explicit-return` and `invalid-argument-type`, not the previously assumed `invalid-return-type`. Match the observed exact error categories; retain both exit checks and both independent type failures. Re-run the affected hosted comparison and resolve remaining Approve/Decisions scope differences before removing their existing checkers. No relaxation or inferred successful new head.

6 December: receive #404 at 8736980e870a0bc1c025fc47cb70be0591fd5fe2, preserving the exact runtime bootstrap and all six comparison scopes. Retain the previous root test corrections and the measured diagnostic labels. Current-head qualification and remaining Approve/Decisions remediation precede removal of their existing checkers.

## Approve strict ty remediation — 6 December 2026

Hosted comparison job 145903745932 at 203cc091f4f97b14c61a5ea586aaed33169952d5 showed
Approve M365 passing both checkers; reference and Studio had eleven diagnostic
instances. Keep the exact runtime worker/definition enum checks using an
object-typed validation boundary, preserve the original malformed enum/node
test inputs through explicit test-only object boundaries, and decorate the
existing inherited setup/teardown and HTTP logging methods. No production
validation is removed, no diagnostics suppressed, no assertion changed.
Update maintained-file digests only; preserve imported provenance.
Exact new-head source/negative-control, module and full receiving qualification
remain required. The root migration job 145903745956 passed its two source
scopes and both synthetic negative controls; Decisions remediation and
independent ty-only replacement remain open.

## Decisions strict ty continuation — 6 December 2026

At c1d365ee4af50ef6300bc9677f9ab43c4a7457ee, hosted job 145906884324 passed all three Approve scopes;
145906884280 passed both portfolio scopes and the negative controls. Job
145906884265 retained 25 Decisions source/test diagnostics. Preserve runtime
type and authority checks across the object boundary, use an explicit mutable
mapping for dataclass serialization and the generator return annotation for the
transaction context, and keep all original malformed-input assertions and
setup overrides. Update maintained source hashes only; imported provenance is
unchanged. The new head still requires exact-host comparison and module checks.
No type checker removed, no new diagnostic suppression or native action.

Job 145908133043 at 663a0c9a99200136c7bd63cdc014fa842b44fa7f reduced Decisions from 25 diagnostics to one
redundant-condition diagnostic in the optional-context identity loop. The
other two matrix groups and Local AI harness passed. Factor the existing
nonempty runtime-text predicate through an object-typed function boundary;
reuse it for required text. Preserve identity, missing-context and freshness
semantics; no new suppressions or removed negative controls. Requalify exact
head before selecting ty as the sole active checker.

### Full static gate correction — 6 December 2026

The all-six strict ty comparison and negative controls passed at 9947fb191b69ae301847101ea2ce8af1457cb6f0
(run 47594656089). The broader Decisions Reference safety job 145909112358
reported UP043 and four I001 findings. Apply the exact Ruff suggested default
generator annotation and import ordering changes; maintain all behavioral
assertions, type guards and original provenance. Re-run both the broader
static gate and strict typing matrix at the next head. The shared filelock,
privacy and offline runner gates remain separate; no checker removal or
receiving-main claim is established by this correction.

### Public maintenance proposals and conflict observation, 28 December 2026

At `246cc2e44c3b908bcb3898829b45ef150ac37754`, the conflict observer listened
to all workflow completions, including its own. The main revision recorded
26 startup failures for that event. Restrict completion events to the
unfiltered Harness gate. Keep main pushes, the daily schedule and manual
dispatch. The read-only observer uses the same pinned code for its workflow
and tools. No PR code runs in the observer.

Use the [local proposal procedure](../../../docs/local-maintenance-proposals.md)
for assigned edits. The hosted AI jobs stay advisory. The shared workflow
regression failed on the old routing and passed with all 11 focused checks
on the proposed routing. The PR records validation and any outstanding checks. No native release or model qualification is implied.

To roll back, revert the change through review. If the previous observer
would resume listening to itself, keep the bounded trigger while investigating.
