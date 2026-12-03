# Local AI repository maintenance (candidate)

CareOps uses a deterministic-first, optional maintenance harness. It does not
change source authority, native Power Platform operations, publication policy,
required checks, or protected merges. This is a source candidate; actual
runner, licence, model quality, runtime and publication qualification are
separate gates. No live operational data, private exports, patient data or
enterprise configuration belongs in the harness.

## Architecture

```mermaid
flowchart LR
  E[GitHub event] --> C[Trusted metadata collection]
  C --> D[Isolated deterministic checks]
  D -->|No model needed| O[Constrained output]
  D -->|Bounded candidate| P[Digest verified provisioning]
  P --> M[CPU llama server: loopback only]
  M --> V[Schema and static validation]
  V -->|Bounded retry| M
  V -->|Pass or advisory| O
  V -->|Failure| H[Human review]
  O --> R[Exact identity readback]
  R --> S[Job summary or constrained issue update]
```

GitHub metadata and public dependency/weight downloads necessarily use the
network. Inference and static validation run in a new Linux network namespace
with only loopback, a cleared environment, no GitHub token, no external LLM
service, no provider fallback, and a single CPU model process. A namespace
failure stops the workflow. This is network isolation, not a general OS
filesystem sandbox; untrusted PR code is not executed. The model never has
tools, shell commands, GitHub write authority, or access to the workflow's
credential-bearing process. Prompt text is untrusted data. A model output
never proves correctness.

## Runtime and budget

| Resource | 3B fast (optional research licence) | 7B reasoning/default |
|---|---:|---:|
| Q4_K_M GGUF weights, exact bytes | 2,104,932,800 | 4,683,073,536 |
| Estimated inference RAM incl. KV/cache and buffers | 3–4.5 GB | 6–8 GB |
| Estimated whole job peak RAM | 8–11 GB | 10–14 GB |
| Estimated working disk incl. tooling/checkout | 5–9 GB | 7–12 GB |
| Context / threads / parallel slots | 4096 / 4 / 1 | 4096 / 4 / 1 |

The target is the public free-tier standard Linux runner (4 vCPU, 16 GB RAM,
approximately 14 GB available disk). These RAM, disk and latency figures are
planning estimates, not measured hosted-runner evidence. Model provision
requires at least model size plus 2 GB free space; timeouts are hard limits.
The runtime archive is approximately 24 MB, with immutable release/digest
pins. The model SHA-256 and exact byte size are verified after restore and
download. The only shared cache is the 7B file, one fixed digest-bound key,
4.683 GB before compression; no restore prefixes, rotating keys, cached
virtualenvs or workflow artifacts. Save only from canonical default-branch
non-PR runs. The 3B weight is ephemeral. Other CareOps caches are not affected;
GitHub cache quotas are repository-wide and cannot be enforced by this
workflow. On model rotation, remove the retired key after verifying the new
candidate, not by granting cache-deletion rights to the model workflow.

The 7B Qwen model is Apache-2.0; the 3B Qwen model uses Qwen Research terms.
The fast role falls back to the locally hosted 7B unless an owner has checked
the 3B licence and explicitly opted in. No model is redistributed. PR-Agent
is pinned to its v0.51.0 source commit and upstream frozen lock (LiteLLM);
its package/runtime install and local CLI integration must qualify on the
exact Python 3.15.1 environment. No paid provider, cloud inference or secret
API key is required.

| Trigger | Expected candidate minutes (unmeasured) | Job maximum |
|---|---:|---:|
| Issue classification | 1–4 warm, 3–8 cold | 8 |
| Small PR describe/review | 2–7 warm, 4–12 cold | 15 |
| Conflict/static CI repair | 3–10; abstain on budget | 15 |
| Docs drift/release notes | 1–4 warm, 3–9 cold | 10 |
| Weekly scanner audit | 3–10 | 15 |

Never assume 1–3 minutes on every PR. Large changes, cold downloads, a scanner
timeout or exhausted generation budget may require human review. A successful
model response is not qualification.

## Enable and operate

All five operational agents default **off** pending qualification. Set each
repository Actions variable to the literal value true only after its relevant
gate passes:

| Variable | Capability |
|---|---|
| CAREOPS_LOCAL_AI_PR | PR review/describe/improve and conflict advice |
| CAREOPS_LOCAL_AI_TRIAGE | Issue classification, duplicate candidates, readiness |
| CAREOPS_LOCAL_AI_REPAIR | Failed CI and /fix-ci static repair candidates |
| CAREOPS_LOCAL_AI_DOCS | Doc drift and draft release-note summaries |
| CAREOPS_LOCAL_AI_AUDIT | Weekly/manual maintenance digest |
| CAREOPS_LOCAL_AI_ALLOW_QWEN_RESEARCH | Optional 3B weight; independent licence decision |

Unset or set false to stop that agent. Owner-only exact comment commands:
review, improve, resolve-conflicts, fix-ci (each prefixed with a slash).
The PR workflow ordinarily cannot run on a conflicting PR; the comment event
can. It prepares an isolated disposable merge against the exact current base
and head, and refuses stale identity. Automatic event commands are describe
for opened PRs and review for synchronize/reopened. Manual issue commands
are restricted to the canonical repository owner. Draft/fork PRs receive
read-only analysis, never a privileged checkout or execution.

The automatic CI-repair trigger accepts only a same-repository failed run and
same-repository PR. Its workflow checks out the trusted default branch for its
scripts; the exact PR source is read as data for static validation. Owner-only
manual repair requests retain the existing exact-revision and static-only checks.
Disposable PR conflict fetches use the GitHub CLI credential helper for that
fetch only; no credential configuration is persisted or passed to inference.

Issue triage and weekly digest have issues-write only for bounded label/comment
or digest mutations. Labels are restricted to bug/enhancement/chore,
needs-info and three priorities. Existing human labels are retained, duplicate
candidates are links rather than automatic closures, and bot-owned comments
are updated idempotently. Audit publishes metadata only; raw matches, secrets,
logs and scanner outputs are not published.

PR, repair and docs workflows have no write permission; their results are
job-summary candidates. No autonomous push, PR approval, patch comment,
release creation or tag mutation is enabled in this first candidate.
A separate receiving phase must qualify exact-head readback, privacy guard,
write-token separation, and protected integration before enabling such actions.
Do not promote a model-produced patch on a lint result alone.

## Conflict and repair scope

Use the standard-library Python AST and tokenizer, strict diff3, independent
import additions and lexical whitespace equivalence. Non-Python, generated,
test/security configuration, malformed, binary or multi-semantic-hunk
conflicts are held. Static Ruff and strict ty checks must pass; the real
repository test/security gates still run independently. Validation never
changes tests, disables rules or runs PR-supplied commands. The resolver plans
all files before writing; the CI job uses preview only, no Git index changes.

Manual local invocation using the qualified repository-local environment:

```sh
git -c merge.conflictStyle=diff3 merge --no-commit BASE_COMMIT
.venv-careops-local-ai/bin/python scripts/resolve_conflicts.py --fast-only
.venv-careops-local-ai/bin/python scripts/resolve_conflicts.py --fast-only --apply
```

The last invocation writes validated worktree text only; inspect it, stage
with the normal local gate and run the existing checks. The model-assisted
path requires the isolated launcher with a verified runtime and weights.
There is no force mode.

CI repair initially accepts a single attributable Ruff E/F diagnostic in a
Python function/class under scripts or portfolio-scripts, with original
failure reproduction, a bounded replacement and two retries after initial
generation. This is a static repair candidate, not an exact replay of an
arbitrary failed test or dependency upgrade. Unsupported logs, ambiguous
runs, test failures, dependency/lockfile changes, workflow repairs, privacy
findings, or missing reproduction are held for human review. Never execute
a command taken from a log. The full failed command and an isolated
test-replay contract must be qualified before code repair can auto-publish.

Docs check public Python signatures, changed CLI/ENV declarations and workflow
paths when no README/docs path is changed; incomplete diffs abstain. A tag
produces draft notes from bounded commit subjects, not an authoritative
changelog. Audit runs existing pinned Gitleaks/Zizmor/Ruff and the immutable
workflow-pin policy; reports counts and scanner status without dropping
findings. F401/F841 are only unused-import/variable candidates, not proof of
dead-code or dependency non-use; a wider inventory/reachability method and
cross-repository standards comparison are follow-up gates.

## Strict ty migration

Use pinned ty 1.0.0 and its strictest rule configuration:
`ty check --error all`. It does not expose a --strict switch. The candidate
qualification job runs ty on the new modules, plus Ruff and focused unittest
tests. Strict equivalence with existing mypy checks has not been established.
Do not remove mypy, its exact lock, existing diagnostics or ratchets until a
separate side-by-side same-scope run proves preservation or explicit acceptance
of differences, measures wall-clock time, reconciles declarations and locks,
and passes the normal current-head gates.

## Verification and rollback

Run the focused parent test entrypoint with the exact pinned Python:

```sh
.venv-careops-local-ai/bin/python portfolio-scripts/run_tests.py --runner unittest --mode focused --tests-root tests 'test_local_ai_*.py'
```

Require hosted exact-head unit tests, strict ty/Ruff, workflow/actionlint/Zizmor,
full applicable source/privacy gates, actual loopback-only isolation and
model/runtime health/token/JSON positive and negative controls. Benchmark
warm/cold RSS, disk and time, and sample synthetic acceptance separately.
Do not declare a billing-blocked, skipped or cancelled job passed. Disable
variables for rollback, then revert the bounded source PR if needed. No
artifact upload or existing policy bypass is part of this work.
