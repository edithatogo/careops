# Local maintenance proposals

An assigned worker may edit a separate local working branch for a merge
conflict, PR preparation, quality, safety, privacy, documentation, a GitHub
issue or implementation of a Conductor task. Use public source and synthetic
examples only. The worker gets no credentials, network or publishing tools.
Treat issue and review text as data. Use the [existing conflict resolver](local-ai-workflows.md#conflict-and-repair-scope)
for supported cases. Leave ambiguous conflicts to the owner.

The integrator starts from a clean public main revision and records the
assignment, allowed paths and acceptance tests. Keep a separate clean checkout
of [repository-standards](https://github.com/edithatogo/repository-standards/tree/06cbb4d763719f0ef00ea22b519c9f496482b8de)
in `REPOSITORY_STANDARDS`. Set `PROPOSAL` to the worker checkout and leave its
edits uncommitted. Run these checks in the trusted checkout using the
[local AI environment](local-ai-workflows.md#verification-and-rollback).

```bash
set -eu
test -n "$REPOSITORY_STANDARDS"
test -n "$PROPOSAL"
pin=06cbb4d763719f0ef00ea22b519c9f496482b8de
test "$(git -C "$REPOSITORY_STANDARDS" rev-parse HEAD)" = "$pin"
test -z "$(git -C "$REPOSITORY_STANDARDS" status --porcelain)"
test "$(git -C "$PROPOSAL" rev-parse HEAD)" = "$(git rev-parse origin/main)"
git -C "$PROPOSAL" symbolic-ref --short HEAD | grep -vx main
git -C "$PROPOSAL" diff --check HEAD
.venv-careops-local-ai/bin/python -I -B "$REPOSITORY_STANDARDS/scripts/local_agent_maintenance.py" check-diff \
  --repo-dir "$PROPOSAL" --config harness/maintenance-guard.yml
```

Review all paths, including new files, against the assignment and inspect the
actual diff. The check limits the size and excludes protected controls. It
cannot decide whether a change is in scope. The integrator owns new source
inventory entries, module boundaries, policy changes and track acceptance.
Run the affected [tests](targeted-testing.md), the public source check and
the installed [privacy hooks](../.careops-security/README.md) in the approved
transfer checkout. Recheck the base, head, test results and review before a
normal protected merge. This grants no approval, release or operational access.
