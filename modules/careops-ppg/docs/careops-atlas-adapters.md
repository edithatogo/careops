# CareOps / Atlas adapters

The selected Atlas adapter supplies supporting attachments in one fictional PPG
review package. It uses the existing Atlas application and submission assembler.
CareOps simulation integration remains a separate candidate.

## Usable local qualification

Use an explicitly selected repo-local Python 3.15.1 profile. Verify the base
interpreter, create the isolated profile, install the hash lock, then run against
the exact clean Atlas source checkout:

```sh
.venv/bin/python -V
uv venv --python .venv/bin/python .venv-atlas
.venv-atlas/bin/python -VV
uv pip install --python .venv-atlas/bin/python --require-hashes --only-binary=:all: -r requirements-atlas.lock
.venv-atlas/bin/python scripts/qualify_atlas_adapter.py --atlas-root /path/to/atlas --atlas-profile
```

The helper refuses runtime, source/fixture or contract drift before executing
Atlas. Both local profiles require Python 3.15.1; it never selects Atlas's external
environment implicitly. Existing native bindings and working outputs are unchanged.

The actual FastAPI TestClient invokes two existing GET-only routes on the qualified
in-process origin. `/api/v1/evidence` supplies status-bearing assertions for an
explicit concept/assertion and clocks. `/api/v1/comparisons` supplies conclusions
for an explicit concept, jurisdictions, dimensions and clocks. Actual unknown and
not-covered conclusions retain null statuses; missing coverage cells remain absent.
Do not relabel a positive/negative assertion as unknown or weaken the upstream schema.
Redirects, denials, private/extra query fields and unqualified origins are refused.
No CaseUID, local narrative or private source export is sent to Atlas.

The real strict response models validate both responses, with byte hashes,
clocks, query identity/filter membership, pagination, duplicates and contradictory
provenance checked. Four supporting files preserve the separate raw responses and
receipts unchanged inside the existing package. Full terminology, uncertainty,
availability explanations and comparison validity remain retained, without local
policy judgement. Source hashes/versions stay unverified until original source
bytes are independently retrieved; missing pins are never invented.

The maintained fictional database proves actual assertion and absence responses,
no inferred missing cells, ZIP CRC/member hashes, same-job replay, edited-output
refusal, a new revision preserving the edit and an unchanged database. Earlier
failed evidence-row probes remain historical evidence; they did not establish
that the comparison API was unavailable. No source/case write or delivery occurs.

## Exact consumer qualification and remaining boundaries

Atlas source: `21f7721a8971ca6c9e704924503eebdd75356dce`.
Contract: `contracts/openapi-readonly-v1.json`, SHA256
`b73e35c727fdedce6b8da729a0d9c3939368c2bfb47cbc52012ca004af80d141`.
The sparse schema is not substituted for the rich contract. Changed pins require
qualification. The source was integrated through canonical toolkit PR #47.

This qualifies only the in-process fictional client. Hosted transport, governed
real data, rights, original-source integrity, medicine/policy identity mapping and
clinical/native acceptance remain separate. No receiving endpoint, new credentials,
policy approval, source-register edit or native deployment is supplied.

## Earlier CareOps candidate boundary — not refreshed here

CareOps's saved original checkout is absent and its previously inspected worktree Git
pointer is broken. Conductor has no qualified current consumer checkout/service to
supply. A future scenario-assumption evidence adapter needs a valid current checkout,
a selected scenario and assumption ID, exchange direction and accepted receiving
contract. Do not reconstruct Git pointers, invent IDs or change model parameters to
remove this prerequisite. This separate candidate is pending; it is not a dependency
of the selected Atlas-to-PPG fictional adapter.

The portable `careops-ppg` toolkit is not a deployed CareOps receiving service. No real
records/history are copied into it. Native PPG hub integration retains its existing
owner; no SharePoint field, case status, policy, role or permission is changed here.

## 27 October review

[Dated adapter archive](../conductor/archive/ppg_adapters_20261016/review-20261027.md). Eight local guard tests and three retained ZIP CRCs pass; current supported preflight refuses consumer_commit_drift before execution. Preserve active Atlas owner; no automatic pin advance, hosted/real-data or CareOps claim.
