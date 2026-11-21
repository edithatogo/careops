## Implementation closeout — 21 November 2026

P18–P21 are the bounded ingestion qualification for the already accepted
enrichment generation. Their controlled run, output reconciliation and
restoration are implementation work. Natural source runs and future
generations belong to [source operations](../source_operations_20261121/index.md).

The corrected 21 November run verified 4,032 unique source/publication pairs
over 1,344 frozen publications, with 1,311 Semantic Scholar matches and zero
deferred. It wrote the verified registry CSV and source receipt. All 1,361
registry source keys were unique. The key, PMID and item ETag readbacks matched
the pre-run list.

The first run exposed a second guard, which assumed that the current model and
frozen history had equal PubMed row counts. The 11 model records beyond the
frozen history already exist in the registry. The corrected flow verifies
existing rows and exports the evidence when no admission is needed. Any new
admission requires exact committed-history key parity. The final flow has its
original recurrence and connection references and is Stopped.

## Semantic Scholar silver adoption — 7 November 2026

The [accepted B2 generation](../../../docs/B2_COMMITTED_GENERATIONS_20261107.md)
closes the lookup gap. Its 44 batch records and one retained single response
replace the 45 deferred dispositions in the earlier model snapshot. Ten
immutable replacement pages reuse the other 71 pages. The saved definition
changes only the four existing publication source readers. The model, report
binding and frozen 1,344-publication enrichment scope are retained.

The transactional refresh completed for all four tables. Live readback verified
4,032 source/publication pairs, all ten replacement page hashes, and the record
payloads and field paths of all 45 changed rows. Semantic Scholar has 1,311
matches, 19 no matches, 12 missing identifiers and two ambiguous identifiers.
The live canonical table retains all 1,351 rows and values.
The private `semantic-silver-20261107` packet holds the exact handles and
receipts. P18–P21 cover the separate ingestion path. Emails, notifications and
scheduled verification stay in the final track. Earlier collection status
below is historical.

## Background completion — user direction, 7 November 2026

The user explicitly selected background paced collection and independent downstream
implementation. A single worker now runs in this chat's isolated cache copy,
private/ops/semantic-background-20261107/cache; the original accepted cache and
native owner/journals are unchanged. It reuses all retained responses and requests
only missing exact identifiers:10-second successful-request spacing; HTTP429
backoff15,30,60,60minutes with at most four retries per lookup; longer Retry-After
honoured. First request returned429; verified live process is cooling down.
PID/session/next-request timestamp are in the ignored launch-receipt.json.
This supersedes the earlier no-retry hold for this specifically authorised worker.

Three collector tests and four staging tests pass. Existing typed-source/native
partial generation remains accepted; no need to reacquire or republish its records.
Complete-generation staging, field/key reconciliation and actual native promotion
still require new lookup results and current target preimages. Existing stager
rejects unexplained deferred records by default; no complete generation is claimed.
No native continuation or automatic model import/refresh is running. Email,
notification and scheduled verification work stays in the final track.
Resume by inspecting this same process/session, progress and terminal marker;
never launch a second worker or treat a saved lock/cooldown as liveness proof.
The worker is finite: once the retry budget is exhausted it writes final coverage
and exits. No recurring polling job or external message was created.

## Current layer assignment — 7 November 2026

Bronze → silver/gold. The45 exact Semantic Scholar lookups are again a prioritised bronze gap. Resume only on relevant access/input change; final native model promotion follows the committed raw generation.
Follow the [current medallion dispatch](../../../docs/MEDALLION_DELIVERY.md).
This overrides earlier scope/ordering prose only; receipts, native ownership and
unperformed task status are preserved. No duplicate approval/evidence framework.

# Executable plan

## Current selected scope — 6 November 2026

The 45 Semantic Scholar lookups and their later native generation are optional deferred enrichment. Existing accepted source/checkpoint/documentation stays accepted; collection_complete remains false. No collector/continuation restart or quota probe is selected. Resume only after a concrete enrichment need and relevant access/input change, retaining original owners and journals.

Follow the [minimal completion decision](../../../docs/REMAINING_WORK_RESOURCE_ALIGNMENT_20261106.md#minimal-completion-scope--user-direction-6-november-2026). Earlier unchecked
tasks outside this selection are deferred, not failed release gates or completed
work. Retain their evidence/history; do not execute them automatically.

Owner: current publication-source-coverage chat. Source worktree: `<workspace>/GitHub/RIMS/publication-source-coverage`, branch `codex/publication-source-coverage`. Private native bindings/journals remain in the original checkout. This scoped track/register delta is a source packet for the repository integrator; it does not alter another checkout or claim a main merge.

Legend: `[x]` accepted evidence, `[~]` active implementation/wait with a live process, `[ ]` outstanding. Every native task needs its own receipt; do not infer completion from a prepared script.

## A. Freeze and reconcile accepted work

- [x] **P01 — Verify worktree, source ownership and Python3.15.1.** `git worktree list`, scoped status, `.venv/bin/python --version`; retain original dirty checkout and other lanes.
- [x] **P02 — Bind the frozen denominator and native preimages.** Reuse canonical1,344, monthly14, export18, existing model79-part definition and flow preimages. Evidence: accepted checkpoint; revalidate drift at P12/P14 before writing.
- [x] **P03 — Reconcile accepted Europe PMC/OpenAlex delivery.** Europe PMC1,286 matches/58 missing identifiers; OpenAlex1,284 matches/57 missing/3 no-match. Preserve closed Crossref and accepted OpenCitations scope.
- [x] **P04 — Reconcile saved Semantic Scholar native delivery.** 1,266 matches,19 no-match,12 missing,2 ambiguous,45 deferred;45 populated field paths,20 requested parent fields. Native81-page byte proof,4,032 unique source/publication pairs and successful ingestion run accepted; quota-limited only.
- [x] **P05 — Record and verify baseline invariants.** All1,344 canonical keys and18 export values exact; monthly14 exact;1,348 registry source keys unique; zero admission candidates; original recurrence and Stopped state restored.

## B. Recover collection and finish retained-evidence review

- [x] **P06 — Reconcile own stale locks.** Verify recorded collector/continuation PIDs absent; preserve both lock directories and owners before clearing. Evidence: `private/ops/2026-11-03-semantic-scholar-recovery/lock-recovery-receipt.json` in original checkout. No authentication/native locks touched.
- [x] **P07 — Execute one cache-resuming collection attempt.** Existing collector command below; one provider request returned429 on3November. Retain complete response/header/stop receipt and all previously completed cache responses.
- [x] **P08 — Review the14 identifier exceptions without API calls.** Compare frozen rows with retained Europe PMC/OpenAlex and Semantic Scholar evidence. Preserve12 missing/invalid identifier records (including one title in the DOI cell) and2 DOI/PMID conflicts; no safe automatic correction is supported. Evidence: private `identifier-review.json`. Do not treat these as45 deferred lookups.
- [x] **P09 — Resume collection after backoff.** The final authenticated batch ran
  after ten minutes and returned HTTP 200.
- [x] **P10 — Finish deferred exact-identifier lookups.** All 44 remaining
  identifiers matched. The frozen scope has zero deferred and is archived.
  [B2 acceptance](../../../docs/B2_COMMITTED_GENERATIONS_20261107.md).
- [x] **P11 — Dispose of the original waiting continuation.** The accepted B2 adoption and P12–P17 supersede the old waiting process. The original driver remains part of the historical evidence. P18–P21 qualify the separate ingestion flow.

## C. Promote the changed generation once

These commands run automatically in order through P11; use them manually only after proving no live owner and inspecting any existing intent/receipt. `OPS` means the original checkout's ignored `private/ops/2026-11-03-semantic-scholar-complete`; use the lane's `.venv/bin/python`.

- [x] **P12 — Freeze changed coverage and qualify exact-target drift.** Verified B2 receipts, 45 exact disposition changes and the 4,032-row live baseline. Guarded the save against the current 89-part preimage.
- [x] **P13 — Archive changed pages.** Create-only SharePoint archive with native hash readback and isolated restoration. The four readers select the ten replacement pages directly.
- [x] **P14 — Update only four source-reader parts.** One native definition save succeeded. Exact saved definition matched the candidate with the other 85 parts preserved.
- [x] **P15 — Complete transactional refresh.** All four source tables completed in one transactional refresh attempt.
- [x] **P16 — Reconcile changed native source bytes and fields.** All ten loaded replacement page hashes, 45 record payloads and field-path sets, and 4,032 live evidence rows reconciled. Reuse the accepted receipt for the other 71 pages.
- [x] **P17 — Reconcile the canonical contract for this adoption.** All 1,351 live canonical rows and values compare exactly before and after. The monthly/export definitions were outside the four-table refresh. Reuse their earlier accepted evidence.
- [x] **P18 — Run the bounded native ingestion flow.** Used the saved original
  flow and the qualified management route with a temporary manual trigger. The
  first attempt failed before any registry or file writes. The corrected run
  succeeded.
- [x] **P19 — Verify admissions and deduplication.** Runtime evidence confirmed
  zero admissions and 1,361 unique registry keys. Independent SharePoint reads
  before and after agreed on all keyed rows and item ETags.
- [x] **P20 — Restore and independently read native state.** Disabled the flow,
  restored the original recurrence and retained its connection reference map.
  Exact stored definition and management readback confirmed Stopped.
- [x] **P21 — Accept the complete generation.** Reused accepted B2 archive and
  model bytes. The successful native evidence and storage receipt confirmed
  complete collection and zero deferred. Routine execution is owned by source
  operations.

## D. Close out without repeating accepted checks

- [x] **P22 — Write the selected-delivery consolidated coverage/report.** Include source dispositions, all20 requested-field counts, field paths, identifier decisions, provider receipts and exact remaining dependencies. Update the dated source handoff; preserve old bootstrap/quota reports as history.
- [x] **P23 — Reconcile this plan, metadata and register for the accepted checkpoint and selected closeout.** Close only evidence-backed tasks. Keep native documentation publication explicit as pending unless versioned SharePoint/Loop save/readback actually occurs; no login or wider publication is implied. Preserve existing broader T11/E01 acceptance limits.
- [x] **P24 — Run relevant structural checks and commit this owned source packet.** Conductor links/metadata/status checks for documentation; reuse accepted source unit/project/web-first receipts because no collector/source behavior changed. If source code changes later, run its focused test before native use. This packet passed the24-task/link/metadata check and446 project checks; unchanged source/unit/web-first receipts were reused. Required broad integration checks remain at their actual release milestone. Final generation edits need their own affected checks.

## Exact collection command

From the source worktree, the existing controller invokes:

```sh
.venv/bin/python scripts/collect_semantic_scholar_publications.py \
  --transport single --interval 3 --max-throttle-retries 0 \
  --bootstrap private/no-login-sources/semantic-scholar-probe.json \
  --canonical ../chhhs-research-publications/private/ops/2026-10-29-essential-registry-capture/canonical-export-envelope.json \
  --output private/no-login-sources/semantic-scholar-single
```

Do not run a second copy while P09 owns the cache. The controller state records the next allowedUTC request time; ignored files are not shipped with source commits. First inspect current handles/locks/receipts after an interruption, then resume the uncompleted operation only.

## E. Selected free-only closeout — later user direction,3November

- [x] **P25 — Remove non-free implementation options and correct source status.** Active plans contain only the five selected free API sources. Historical exclusion records are retained. Crossref's dated1,286-DOI incremental acceptance and OpenCitations'48-DOI/344-OCI consumer scopes are documented distinctly from the three newer model evidence sources.
- [x] **P26 — Publish and verify consolidated native documentation.** Two versioned files, exact byte readback/history, existing field guide22.0/catalogue35.0 with all prior controls preserved, Loop113 reopened and rendered. [Native documentation acceptance](../../../docs/PUBLICATION_FREE_API_NATIVE_DOCUMENTATION_20261103.md). No new login, schedule or sharing change.
- [x] **P27 — Integrate the source packet through existing GitHub main.** Merge latest origin/main into the owned lane, run the required integration checks once, perform the exact packet preflight, push with normal hooks, create the bounded PR, consume required checks, merge and verify main contains the exact accepted source. Preserve the original dirty checkout and other worktrees. Do not declare this complete from a local commit or PR creation.

The earlier collection hold is superseded by accepted B2 and the silver model
adoption. The 21 November controlled ingestion closeout above fulfils P18–P21.

P27 terminal evidence: [PR132](https://github.com/edithatogo/research-publications/pull/132) merged as `cbbb31afdd6f12e6e4f6f7046358f58f224ca140`; all23 accepted packet paths match main exactly. Source-only validation, Python3.15.1 locked artifact dependencies, source security and the existing automated review all passed. Original dirty checkout and other worktrees were preserved.

## Current bounded review — 3 November 2026

- [x] Verify live collector/continuation handles, retained coverage and cooldown;
  execute selected single-lookup/native-stage tests. See
  [review](review-current-20261103.md).
P10–P21 were incomplete at this review. Attempt 13 returned 429 at 14:46
Brisbane, with the next permitted request at 15:46 and 45 deferred. The
existing controller and continuation retained execution ownership for that attempt.

## Later 3 November status reconciliation — no restart

The [selected flow reconciliation](../../flow-backlog-reconciliation-20261103.md) consumes the later cache and local process read. Coverage still has45deferred and the saved attempt returned429. Recorded collector/continuation owner PIDs are absent and no matching live script was found. P09/P11 are therefore pending rather than live/in-progress. Their locks, logs, saved cooldown and journals are preserved; prior live receipts are historical, not current liveness. No lock was cleared, provider request sent, worker restarted or native effect performed. P10–P21 remain incomplete. Inspect the exact preserved owners/intents before resumption; a saved cooldown alone is not an active worker.
