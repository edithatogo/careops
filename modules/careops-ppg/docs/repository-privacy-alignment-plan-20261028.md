# Repository delivery and privacy alignment plan — 28 October 2026

Status: complete for repository privacy controls, reviewed lifecycle source reconciliation and the source-qualified parent handoff. PR63, PR64 and PR65 are merged and main-qualified. Parent adoption and native deployment are outside this scope and remain unperformed.

## Initial repository discovery (before PR63/64 delivery)

| Repository | Observed state | Delivery position |
|---|---|---|
| edithatogo/ppg-workbench | Private, archived (visibility changed and read back28October); main e4a9b4059088e9444a0a9c6c05e7b2f9dc5b71b5, unprotected | Duplicate source publication; description points to careops-ppg. Preserve archive and histories. |
| edithatogo/careops-ppg | Public, active, protected main 2e02816ef4a62245c1b7bc135c19eb90532e721f | Canonical portable source. Current-main check runs all report success. Some open PR branches have separate failures; main success does not qualify them. |
| edithatogo/careops | Private, active | Parent SECURITY.md prohibits confidential information even in this private repository. modules/careops-ppg pins 6a98821538696f1a47d96b1ed91fff789eefbdda, behind canonical PPG main. Parent update belongs to its existing owner. |

PPG consolidation PR29 merged as d4e4db62ed02e3393a05e81974b7d8b4651780af; PR30 as fca58a36cb80b55e792107fcf7d86f1ea6c2ed23; PR31 as f5cd9c9ebf0bced0973687b0204a22ce17a1b7a9. Required portable-content, security, package and Python/Node checks passed for PR29/30. The canonical disposition manifest accounts for1559 original paths, including469 reconciled reusable paths; operational documentation/data were explicitly retained separately.

Thus source has already been sent to careops-ppg, and the private CareOps parent references it. This is not evidence that private operational records were uploaded. No exhaustive historical privacy audit is claimed here.

Recent local lifecycle delivery remains different: tools/lifecycle/bind_publication_admission.py is absent from canonical main; build_selected_ownership_response.py differs (canonical blob299e0e3c876e2fb0c2caafb322908e090f056a8d; local6e33c8b0366571960ca4bf4641e2f89f107ee227). These bounded comparisons establish an unported delta, not a complete inventory or permission to copy private history.

## Policy and actual control comparison

Read CareOps SECURITY.md, its public-source allowlist/workflow, security workflow, reusable security workflow and suite CI delivery plan. Read canonical PPG README, security workflow, Gitleaks configuration, consolidation guide and manifest. Compare current APIs separately from declared policies.

| Control | CareOps parent | Canonical PPG | Proposed alignment |
|---|---|---|---|
| Visibility | Private | Public | Preserve current state during preparation. Literal privacy mirroring would make PPG private; this is a separate visibility decision, not a scanner change. Former public clones/forks remain outside recall. |
| Confidential-content boundary | Explicit SECURITY.md; source-file allowlist | Portable-content validator, source-only README; no root SECURITY.md observed | Add PPG SECURITY.md and explicit source allowlist using existing validator; exclude all deployment evidence and private history. |
| Secret scanning / push protection | security_and_analysis unavailable/null via current API; not evidence enabled or disabled | Both enabled | Preserve PPG's verified enabled controls. Check eligibility/readback after any future privacy change; never pay, downgrade or assume private-host equivalence. |
| PR/check freshness | Strict required checks, admin enforcement | Strict five required app-bound checks, admin enforcement | Retain PPG check names and add only applicable passing checks; do not copy nonexistent parent job names. |
| Force push / branch deletion | Both blocked | Both blocked | Preserve. |
| Linear history / conversation resolution | Enabled / enabled | Disabled / disabled | Propose enabling after confirming canonical merge strategy and existing branch compatibility; preserve history, no rebase/force push of owner branches. |
| PR reviews | No required_pull_request_reviews block returned | PR-review block; zero mandatory approving reviewers, stale dismissal | Preserve PR delivery and single-owner operability; do not invent an external reviewer requirement. |
| Actions defaults | Read-only token; Actions cannot approve PR reviews | Same | Already aligned. Both allow all actions and do not enforce host SHA pinning; maintain immutable workflow references and tests rather than claim stronger host restrictions. |
| CI security | Full-history secrets, source boundary, fuzz/audit, workflow analysis, dependency review, CodeQL | Pinned shared security, portable-content checks and tests/package checks | Reuse pinned qualified policy and add applicable gaps in a source PR. Verify feature availability before requiring CodeQL/dependency review on a private target. |

A private repository still must contain only allowed source. Gitleaks detects secrets; the content/allowlist checks separately address tenant URLs/IDs, operational narratives and restricted documents. Neither scan alone proves confidentiality or authorises distribution.

## Sequenced implementation and acceptance

1. **P1 — Freeze evidence and scope.** Retain exact remote heads, protection/settings API snapshots and consolidation manifest privately. Inventory local lifecycle source/test deltas against current canonical main. Classify each path: portable code, fictional fixture, deployment-only or historical evidence. Keep shared working checkout and every original history untouched.
2. **P1 — Resolve privacy target before hosted mutation.** Recommended architecture retains public careops-ppg for reviewed portable code and private local/authorised evidence storage for deployment records, consistent with existing consolidation. If literal CareOps visibility parity is selected, first assess private Actions/shared-workflow access, forks, public packages/artifacts, Pages and existing collaborators; then separately authorise/perform the exact visibility change and verify resulting feature availability. Do not infer confidential-data storage permission.
3. **P1 — Implement source-policy parity.** In a clean isolated clone of canonical PPG, add SECURITY.md, a bounded portable-source manifest and regression tests for real bindings, sensitive paths and export formats. Reuse its existing Gitleaks configuration and portable-content validator, preserving precise fictional allowlists. No global URL ban that breaks public documentation. Do not port native receipts, policy text, organisation bindings or private commit history.
4. **P1 — Deliver only the lifecycle source delta.** Port reviewed generators and fictional regressions with a path/hash disposition report. Review new code against current canonical equivalents, avoiding blind cherry-picks from private mixed commits. Run targeted Python3.15.1 checks, coherent package/clean-extraction gates, full proposed-branch history Gitleaks and content/allowlist validation. Scan proposed package, logs and artifacts as well as the Git tree. No native qualification claim is inherited by copying code.
5. **P1 — PR and exact-head verification.** Open scoped canonical PR(s), inspect all required and relevant actual checks for the final head and resolve failures without bypass. Merge through protected main; verify merged-main security/package/recovery checks and source hashes. Only then remove the delivery branch and its isolated worktree. Preserve the primary working checkout and archived duplicate.
6. **P2 — Align eligible settings.** After source controls pass, apply only reviewed settings gaps, preserving admin enforcement, strict/app-bound required checks, no force/delete and enabled secret/push protection. Consider linear history and conversation resolution. Read back every changed setting. Unknown private-plan support is a held feature, not authority to purchase or disable stronger controls.
7. **P2 — Parent handoff and audit.** Record canonical source commit and checks locally. Prepare an exact parent submodule candidate for its owner, without changing it here. Retain private native evidence separately and assess whether old pending lifecycle text is historical or genuinely actionable. No notification, email, public evidence issue, schedule or native write is needed.

No full privacy parity or new lifecycle source delivery is claimed until these steps execute. Existing repository admin access was observed for these exact repositories; it does not establish Microsoft tenant administration or authority for unrelated effects.

## Sources

- [CareOps security policy](https://github.com/edithatogo/careops/blob/main/SECURITY.md)
- [CareOps source allowlist](https://github.com/edithatogo/careops/blob/main/PUBLIC_SOURCE_FILES.json)
- [CareOps CI delivery plan](https://github.com/edithatogo/careops/blob/main/conductor/tracks/suite_ci_delivery_20261018/plan.md)
- [PPG consolidation and recorded delivery](https://github.com/edithatogo/careops-ppg/blob/main/docs/consolidation.md)
- [PPG source disposition manifest](https://github.com/edithatogo/careops-ppg/blob/main/config/consolidation-source.json)
- [PPG security workflow](https://github.com/edithatogo/careops-ppg/blob/main/.github/workflows/security.yml)

Settings observations came from current repository, branch-protection, Actions-permissions and check-runs API reads on28October2026; they are dated observations, not a monitor.


## Implementation checkpoint — 28 October 2026

- [x] Verify the duplicate is private and archived with original main preserved. The initial archived/read-only rejection was resolved by temporary unarchive, one visibility change and rearchive; exact repository ID retained.
- [x] Preserve the canonical public-source/private-evidence architecture. No instruction has made careops-ppg private; the user specifically selected ppg-workbench for the visibility change.
- [x] Capture remote inventories, settings and source differences privately. All469 previously ported paths remain present. A preliminary disposition classifies1564 absent/different local paths without approving publication;33 are lifecycle source/test candidates, with other lanes explicitly separated.
- [x] Implement and locally review a separate explicit SECURITY.md, source-security alignment guide and README links in an isolated canonical clone. Commit e8738a4627f219f4c8af996b2ec58363c659dd09; staged content checks and full-history Gitleaks pass (142 commits). PR64 is attached to this chat and subsequently merged as recorded below.
- [x] Independently exercise PR63's privacy checker and pre-push hook regression suite:10 tests pass on repo-local Python3.15.1. The initial isolated test-copy lacked the hook fixture; copied that exact fixture from the same reviewed commit and reran the complete set successfully. This does not qualify hosted CI or legacy content.
- [x] Privacy-gate PR63 qualified and merged as279f7b31c37cddb98baf70bab776d12910bce8c3. Its owner supplied the portable test, private-helper portability, linter compatibility, private-directory refusal and Windows LF fixes. Independent review and all applicable checks passed at8ceb7e8b8af27cdf947a54b77b1e8d282b957d8e before the normal protected merge.
- [x] Reconcile PR64 against merged main, update its source inventory, fix source-package security-file omission and pass final-head checks at efd2779e65cd01437e328208234665ac1d540b5c. PR64 merged as34027f54656105ae4f423b77e9a87cb1f1c32f4c. The merged tree matches the reviewed tree; all eight merged-main project checks pass, including package attestation. The two temporary child worktrees, local delivery branches and remote PR64 branch are removed after retaining a verified bundle and evidence. The parallel owner's PR63 branch and primary checkouts are preserved.
- [x] Account for all33 original lifecycle candidates:32 portable candidates reconciled and the source-workspace setup test retained outside the public toolkit. Eight supporting regression paths and two canonical integration-fix paths produce42 recorded source/test paths. PR65 merged as6ffadeb27a4d9c1fd121ded70b705b0ff10d1155 after final-head checks; all eight main project checks and downloaded package hash verification pass. Private native proof and working history remain excluded.
- [x] Enable linear history and conversation resolution through the supported narrow GraphQL update. Native readback confirms both true and every other protection field unchanged, including strict/admin enforcement, exact existing checks/app bindings and no-force/no-delete protections. Canonical public visibility and enabled secret scanning/push protection remain; the duplicate stays private/archived.
- [x] Record the source-qualified parent candidate6ffadeb27a4d9c1fd121ded70b705b0ff10d1155 for modules/careops-ppg, with expected current pin6a98821538696f1a47d96b1ed91fff789eefbdda. Source checks/package provenance are qualified. The parent gitlink is unchanged; parent consumer/native adoption are explicitly unqualified and require fresh owner-side checks before application.

[Implementation review](repository-privacy-alignment-review-20261028.md).
[Merged policy/package PR64](https://github.com/edithatogo/careops-ppg/pull/64).
[Merged privacy-gate PR63](https://github.com/edithatogo/careops-ppg/pull/63).

The earlier in-progress checkpoint is superseded for PR63/64 by the qualified
delivery above. This closes those two PRs, not the broader source-port/settings
backlog, native qualification or full privacy acceptance of legacy content.

[Delivery receipt and review](repository-privacy-delivery-20261028.md).


## Final implementation and review — 28 October 2026

[PR65](https://github.com/edithatogo/careops-ppg/pull/65) completes the selected
source reconciliation. Its final twelve applicable checks passed at a684665;
normal protected squash merge produced6ffadeb. All eight merged-main project
checks passed, including package attestation. The downloaded exact package
matches its receipt and all42 source-increment hashes. Its independent consumer
reported1270Python tests OK with two existing capability skips and104Node passes.
No new skip was added to obtain this result.

Review fixes include the legacy/top5000 verification compatibility guard,
case-insensitive native GUID identity, all-five continuation refusal, supporting
regression closure and a path/rule/exact-SHA control-regex false-positive
exception. The failed initial package and failed first history audit remain
retained privately. An initial shell sequence pushed the authorised source
branch despite that audit failure; it was corrected before PR creation/merge,
and the complete outgoing-history audit subsequently passed. No operational
material or original working history was imported, and no broad exception,
history rewrite or protection bypass was used.

[Current review and final handoff](repository-privacy-alignment-review-20261028.md).
[Source-qualified parent candidate](../.local/repository-comparison-20261028/alignment-completion/parent-submodule-candidate.json).
Private evidence and a verified branch bundle are retained under
`.local/repository-comparison-20261028/alignment-completion/`. The completed
source-delivery branch is removed locally/remotely after main verification; the
isolated clone remains clean at detached main. Other owners' objects, branches,
working edits, auth selection and native services are preserved.

No implementation task remains in this bounded alignment plan. Applying the
parent candidate, other lanes' source ports, real policy authority and native
adoption are separate work, not implied completion or new gates in this plan.
