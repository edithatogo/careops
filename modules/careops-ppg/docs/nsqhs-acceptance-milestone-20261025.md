# NSQHS bounded workflow and acceptance gate — 25 October 2026

> Historical technical evidence: observations, test results, permissions and task-state language below refer to their dated checkpoints. Later owner-only technical results supersede earlier partial-status statements; current delivery status is recorded in the [accreditation plan](../conductor/tracks/ppg_accreditation_evidence_20261024/plan.md). Other-person testing belongs to the roadmap. These records do not establish current clinical authority or production acceptance. Exact original text and operational bindings are preserved in owner-local evidence.

## Result

The original local technical evidence/assessment contract is exercised against the pinned NSQHS second-edition identity and action `1.01`. Subsequent source and native milestones supersede several of the early findings below. The NSQHS reference acceptance milestone **is not accepted**: a bounded synthetic native case, selected-case change/freeze behavior and requirement-corpus recovery are proven, but a usable scoped operational workflow, restricted-user access, wider-library source-history recovery and human acceptance remain unqualified.

## Bounded technical case

Private run material is under `OWNER_LOCAL_EVIDENCE`:

- One edition (`nsqhs-2-2021`) pinned to `edition:nsqhs-2-2021`, publication `acsqhc:nsqhs`, and the retained May 2021 capture hash.
- One source-addressable requirement (`nsqhs-2-2021-1.01`), with no copied candidate text; source locator is PDF page 10 / printed page 6.
- One fictional technical scope/review context, two fictional evidence versions, two proposed mappings to the same action, and one assessment with applicability and outcome both `unknown`.
- Neither mapping establishes compliance; no cycle, readiness score, actor authority or accreditation decision is asserted.

Two independent CLI runs produced byte-equivalent snapshot JSON and the same graph hash (`fc07dc769a102e1215fcb3c4be40a4a63d7217d5dc7323c67a88e8560e3790f4`). Snapshot restore returned the exact frozen graph. The contract's focused unit test verifies that snapshotting preserves the captured narrative text, and the assessment/mapping tests refuse automatic acceptance. All 18 focused contract, register and hierarchy tests pass on repo-local Python 3.15.1. This is local validator/snapshot/replay evidence only; `nativeWrites=0` and `nativeRecoveryQualified=false` are explicit.

## Acceptance gate status

| AC-16 gate | Evidence | Result |
|---|---|---|
| Complete required source cohort | AC-03 collection reconciliation accounts for the selected capture cohort and all frozen unresolved rows with explicit dispositions; two filtered-search routes remain held nonpublication routes | **Complete for reconciled cohort; not a claim that all publisher web content is required** |
| Complete granular source ledger | AC-04 reconciles eight standards, 29 criteria, 151 actions, 336 lettered clauses, 9 nested items and all 92 page hashes; all 281 prior leads inspected and omissions/boundaries resolved | **Complete for the pinned May 2021 capture** |
| Native source-bound requirement register | AC-05 readback reconciles 533 source-verified nodes, exact edition/capture/hash/locators, zero-duplicate replay, bidirectional navigation and paginated indexed queries | **Complete for the selected edition/register gate** |
| Scoped evidence-to-assessment workflow | The synthetic native pilot stores one context, one evidence version, two proposed mappings and two explicit Unknown assessments; no substantive PPG/service review, finding/action chain or human applicability judgement is present | **Bounded technical pilot complete; AC-06 remains open** |
| Exact versions, replay and human edits | Native assessment v1.0/v2.0 history, sentinel edit, Unknown states, unchanged key replay and stale `If-Match` 412 are read back. AC-07 subsequently froze the exact requirement/evidence/mapping/assessment versions, verified changed-evidence impact without rewriting old mappings or assessments, and restored the selected source v1.0 bytes by exact version endpoint into the isolated library with matching size/hash. A byte-identical copy of the frozen manifest is now SharePoint file version 1.0 in the versioned recovery library. An initial conditional link attempt made no change. Superseding 28 October save/readback and browser receipts establish that the same frozen file was linked from the draft at version 0.18; later freshness-only saves retain the link. See the current AC-16 review below. The copy remains a file artifact, not a typed manifest list row | **Selected-case change, freeze, source-version recovery, native artifact copy and draft page link complete; broader workflow acceptance remains open** |
| Restricted access and navigation | Forward/reverse navigation and indexed paginated register queries are proven. Anonymous recovery-file probes returned 403 without reading bodies; no authenticated restricted-user probe was available | **Partial; restricted-principal access remains open** |
| Isolated recovery | The selected case's exact source v1.0/v2.0 bytes and hashes, evidence versions, mappings, assessments, list bindings and the full 533-node requirement corpus were reconciled in the versioned recovery target; replay and preservation checks passed. The target inherits the site's access boundary, and recovery does not cover the wider source library's full file history | **Selected case and requirement corpus recovered; restricted-access and wider-library recovery remain open** |
| Compatible core contract | Schema v3 and native register/review-context/evidence-version/mapping/assessment bindings support the selected workflow without a mandatory cycle. AC-01/02/10 refinements and second-example proof remain open | **Partial** |

## Required next work

AC-16 cannot be marked complete while the remaining AC-01/02/06/10–13 requirements, authenticated restricted-user access, wider-library source-history recovery, and human review boundaries remain open. AC-07's selected-case change, freeze and recovery checks are complete as described above; they do not qualify a general native manifest object. AC-03/04/05 are complete for the scoped source and register evidence cited above; earlier statements in this document about those gates are superseded. The two synthetic mappings do not establish PPG/service evidence relevance or sufficiency.

Human applicability, evidence sufficiency, readiness and accreditation acceptance remain unmeasured and require authorised people. No clinical or accreditation decision is made by this technical proof.

## 26 October follow-on evidence

The local AC-11/12/13 contracts now exercise more of the planned workflow, but
they do not change the gate result above:

| Area | New local evidence | Remaining native or human proof |
|---|---|---|
| AC-11 narrative and requests | Fictional versioned narrative, exact mapping/evidence-version/locator citations, request reassignment, exact-version response states, overdue work view and unchanged replay; 50 tests and 2 subtests passed in commit `bddc152` | Native owner/role assignment, save-refresh, response handling, direct/indirect alert inspection and real evidence-version readback |
| AC-12 improvement traceability | Fictional observation, finding, existing-action reference, baseline/follow-up measures, inconclusive human judgement, explicit second-scope mapping, reverse keys and restricted-view contract; 61 tests and 2 subtests passed in commit `4cee487` | Native action reference/navigation, authorized restricted-principal readback, source-backed evidence and recovery |
| AC-13 decisions and changes | Fictional retained decision history, outstanding condition after action completion, reviewed change, notification determination, and no-submission behavior; 71 tests and 2 subtests passed in commit `8edf576` | Native source/authority links, conflict-preserving save/readback, actual condition and change-record bindings, PMAQ reuse |

All three new contracts are fixture-only and report zero native writes. Fresh
CLI reads confirm that the five bound lists inherit site permissions and retain
versioning. The SharePoint Owners group contains the site's Microsoft 365 Owners
principal, and a filtered membership check confirms the current account as both
Member and Owner of that group; this qualifies the M365 CLI writer route. The
current CLI `spo user get` read reports `IsSiteAdmin=true`, while an earlier
saved read reported `false`; a guarded silent-only SDK `web/currentuser` read
returned HTTP 403. That SDK denial remains route-specific and does not invalidate
the qualified CLI path. No permission or list was changed. Exact identities,
schema payloads and sanitized receipts remain private under
`OWNER_LOCAL_EVIDENCE`.

Therefore AC-16 remains **not accepted**. Existing AC-03/04/05 scoped source and
register results stand; the additional local contracts do not establish an
authorized service workflow, native save/recovery, restricted-user access or
human acceptance.

## 28 October authenticated internal-browser readback

The existing Codex internal-browser session rendered the exact SharePoint
`NSQHS Technical Pilot - Assessments` view under the signed-in account, without
a sign-in prompt. Its two selected assessment rows remain `Unknown` for both
Applicability and Outcome. The first row still shows the human-edit preservation
sentinel and labels it as a workflow test marker; the second explicitly states
that the evidence is synthetic and that evidence presence or a mapping does not
mark a requirement met. The view makes no readiness score or accreditation
decision. This confirms current authenticated rendering for this target only;
it does not test a restricted principal or establish substantive human review.
No native data, permission, file or version history changed. Private mode-0600
observation: `OWNER_LOCAL_EVIDENCE`.

This was an existing authenticated session, not a new login attempt. The
SharePoint browser session and METEOR's separate credential-gated API are
different resources; this readback required neither METEOR API credentials nor
a SharePoint reauthentication.

## 28 October current AC-16 acceptance reconciliation

The [current AC-16 review and nine-gate matrix](accreditation-ac16-acceptance-review-20261028.md)
supersedes dated pending findings where later native evidence exists. The source
and selected reconstruction gates pass for their stated scope. The synthetic
request is still open, the mapping Proposed and assessment Unknown; substantive
review, authorized owner/expectation binding, decisions/conditions scope,
restricted-user/missing-artifact behavior and compatible-core handoff remain
partial. Human acceptance is unrecorded. AC-16 is not accepted.

The earlier missing snapshot page-link statement is resolved by the retained
28 October conditional save/readback and browser receipts in the
[structured recovery record](accreditation-ac15-structured-recovery-20261027.md).
This removes that link blocker only; no typed-manifest or general recovery
qualification is inferred. Exact current source/record and receipt hashes are
in `OWNER_LOCAL_EVIDENCE`.
