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
| LAI-07 | Strict ty 1.0.0 candidate | Compare same scope against existing mypy, validate diagnostic parity and performance, update exact declarations/hash lock only on promotion |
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
