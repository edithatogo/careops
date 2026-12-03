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
