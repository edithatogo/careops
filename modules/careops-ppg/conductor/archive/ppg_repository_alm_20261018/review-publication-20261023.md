# Review Report: ALM-04 — sanitised source publication

## Summary

ALM-04 is complete: user-authorised public source, actual agent content review,
protected non-force push, exact remote/tree parity and successful hosted CI on
b7158b6. Original work is preserved; ALM-06/overall full acceptance stay separate.

## Verification Checks

- [x] **Plan Compliance**: Partial — independent clean-history copy from `18365b7293a5b0361b25604cafd4ddc562003e3c`; original history and dirty work excluded and preserved.
- [x] **Style Compliance**: Pass — existing source/templates and narrowly scoped documentation changes; no native writes.
- [x] **New Tests**: No — no publication-gate implementation changed; existing negative/positive tests apply.
- [x] **Test Coverage**: Yes for publication controls and inventory/recovery; not a claim of clinical or production acceptance.
- [x] **Test Results**: Passed — 35 publication-control tests, 11 inventory/recovery tests, 3059 repository contract checks; zero failures. Generated reading aids and upstream checkout remain explicitly pending local materialisation.

## Findings

### High — operational handles outside scanner coverage

- **File**: Seven retained documentation/example files; exact private change manifest retained outside Git.
- **Context**: Native run handles, a local coordination identifier and an operator-generated revision token were present despite a passing staged scanner. They are not required functional source.
- **Resolution**: Replaced with clearly documented private references or a fictional revision. No detector exemptions added; original evidence retained locally.

### Medium — committed documentation linked an excluded uncommitted profile

- **File**: `conductor/suite-delivery.md`
- **Context**: The selected commit referenced `.careops/module.json`, which exists only as uncommitted work and must not enter this publication.
- **Resolution**: Point to the existing inline queue and state the exclusion. Repository link checks pass.

All identified preparation findings are fixed. The retained human-review gate remains open. Content review uses tracked-file/type inventory,
complete URL/UUID/address/operational-handle inventories and contextual inspection
of the resulting content classes, including policy-source summaries, configuration,
synthetic examples and historical qualification documentation. It is an agent review,
not a human sign-off or an assertion that scanners establish confidentiality.
Detailed review evidence and exact-commit attestation stay in ignored `.local/`.
Public protocol/client identifiers and synthetic fixtures retain their documented
purpose; raw policy documents, operational exports and private receipts are excluded.
The original detector policy and narrow synthetic exceptions are unchanged.

No branch protection is claimed. Workflow configuration is present; hosted run
results and repository enforcement will be recorded after publication. ALM-06 and
other tracks retain their separate unresolved requirements.

### High — human requirement cannot be replaced by agent receipt — held

- **File**: `review-closeout-20261023.md`, Gitleaks/managed-restore follow-up.
- **Context**: It expressly states that human review remains required. The generic
  gate schema does not encode reviewer type; a syntactically valid agent receipt
  would not fulfil this requirement.
- **Resolution**: Stopped the publisher before any push, verified no remote refs,
  invalidated the agent-only receipt and removed the default receipt file. Retained
  unsigned exact-scope human review request privately. No gate code or policy weakened.
- **Remaining**: Actual human confidential-content review and genuine attestation;
  then gated push, parity and hosted CI. ALM-04 stays in progress. This is an
  outstanding release requirement, not a failed test or ALM-06 acceptance claim.

## Subsequent review disposition

Direct user instruction waived the additional human review for this private
publication, retaining the completed agent content review. Verified user-message
evidence remains private. The preceding human hold was respected until this waiver;
no human attestation is claimed. Reviewed the authored documentation delta since the
initial content inspection: it records the hold, candidate status and the waiver;
no confidential bindings or operational records were added. Renew the exact-scope
agent receipt and use the unchanged publisher/gates. Hosted results remain pending.

## Hosted verification and unresolved acceptance

Published0a3d908 with unchanged protection gates, agent receipt and verified user
waiver. Private main/commit parity and complete hosted tree/modes/blob/gitlink
comparison pass. Final46 focused tests and3063 repository checks pass locally.
GitHub run39934220926 failed before any step: account payments/spending restriction.
No test execution or hosted success is inferred. Main is unprotected; rulesets
empty; no enforcement claim. This external billing restriction is not fixable
within the authorised no-billing-change scope. ALM-04 stays in progress pending
an actual successful hosted run; ALM-06 remains separate.

Reviewed this documentation-only final delta against observed API evidence; no
native bindings, private receipts or new source data are added. Renew the agent
receipt for the final documentation commit before pushing without force.

## Final policy delta review

Reviewed the user-required email restriction added to the authoritative workflow:
per-message human approval, Off/fail-closed default, no real test sends, private
evidence and native-owner readback boundaries. Source sender scan found no static
email-send implementation; publication owns no native senders and does not claim
native audit. Inspected the independent Renovate onboarding PR1 (only shared-config
extension); preserved its branch and left it unmerged. No public/native data added.

Final publication documentation commit: `99188f1318826ea4ee6af1194d0723d218f86e80`. [Current original-checkout handoff](../../../docs/alm04-publication-20261023.md) supersedes preparation-only dispositions above. Original dirty content is preserved, including the concurrent native-owner email-policy additions.

Final acceptance readback: published99188f1/tree9794a97 matches complete private
hosted tree (1500 entries), local main and reviewed receipt. Final run39935231016
also rejected before steps by account billing/spending restriction. No source CI
failure, hosted success or enforcement inferred. ALM-04 remains in progress.

## Public visibility review

Direct user request authorised public visibility; reviewed existing sanitised
source/history and the independent Renovate configuration branch before exposure.
Public readback verified. Reviewed explicit visibility binding, legacy private
default, receipt mismatch rejection and hook propagation;38 publication tests pass.
Hosted rerun queued; ALM-04 remains in progress until actual successful execution.

## Final public publication acceptance

Direct user instruction authorised public visibility. Protected public push and
actual hosted run39936760160 pass at7011951;38 publication-control tests and
11 inventory/recovery tests pass. Visibility-bound review and private default
retain fail-closed controls. ALM-04 is complete; ALM-06 remains incomplete.
No branch-protection enforcement, human attestation, native acceptance or email
send claimed. Final documentation push/readback remains bound in current handoff.

Final acceptance: run39937452644 passes every executed step onb7158b6.
Complete hosted/tree parity and public visibility verified; no branch enforcement
claim. Final readback is bound in the original self-contained handoff.
