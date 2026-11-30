# Relationship citation and population audit — 25 October 2026

The catalogue-wide track remains in progress. This increment adds supplemental
retrieval, three fully read subject reviews that remain incomplete, and a fresh
full-population audit. It does not turn missing literal matches into no-finding
assessments, replace the existing writer or accept clinical/current authority.

## Verified population and scope

| Measure | Observed result |
| --- | ---: |
| Catalogue / assessment rows | 987 / 987 |
| Relationships | 19 Proposed; zero Accepted |
| Completed assessments | 4: two with candidates and two scoped no-finding |
| Reviewable denominator / still awaiting review | 865 / 861 |
| Evidence-held / source or edition-held | 100 / 22 |
| Current-authority verified rows | 0 |
| Qualified retained source associations / identities | 898 / 887 |
| Reviewable identities without a qualified source | 0 |
| Source pins absent from native manifests | 0 |
| Source-count / outgoing-count mismatches | 0 / 0 |
| Incoming-count/context mismatch | 1; handed to the existing writer |
| Existing frozen leads / pending leads | 2,164 / 2,160 |
| Supplemental document-name cues | 1,451 across 539 source identities |
| Supplemental cues with title candidates | 346 |
| Supplemental cue spans overlapping frozen lead spans | 252 |

All 987 catalogue/assessment identities reconcile without duplicate subjects or
orphan relationship endpoints. All 898 source tuples bind to their native
original-hash/text-hash/version manifests. The 100 evidence-held identities remain
81 unlocated originals, 17 identity conflicts and two outside-snapshot identities;
22 other identities retain edition/source holds. Earlier figures based on the
834-association extraction snapshot are retained as historical evidence and are
superseded for this audit by the existing qualified 898-association input.

The cue set and frozen lead set have different methods and overlapping spans.
Do not add their counts, treat a title candidate as a resolved identity, or claim
1,451 new relationships. Neither set establishes complete implicit-dependency
retrieval. The two already completed subjects with supplemental cues are existing
positive-finding cases; this audit does not automatically reopen, clear or alter
any completed human/technical assessment.

## Retrieval improvement and examined cases

`scripts/ppg_relationship_citation_cues.py` complements the unchanged literal
matcher. It retains explicit local quoted/named references and operative
“as per/refer to/see also” document-name cues, including wrapped quotations.
Every cue retains exact text offsets, original/text hash assertions, source
version and its retrieval rule. All catalogue titles are compared; there is no
top-N truncation. Simple terminal-s folding and a disclosed token-overlap threshold
produce candidates only. Ambiguity and unmatched names remain unreviewed.
No source, identity, relationship, assessment or native field is written.
The companion `inspection_warnings` function flags signature-overlay-dominated
text for visual inspection; it does not itself decide source completeness.

Three short retained subject texts were inspected in full, with page ranges and
reference, operative, governance and contradiction notes:

- The EP-infusion case has two explicit procedure citations missed by the full-
  title literal matcher. Both are already represented by existing Proposed
  dependencies. Two initially prepared reference suggestions are marked
  **covered by existing records — do not publish**. A broader same-drug citation
  still lacks qualified endpoint text/edition; no completion is asserted.
- The antibody-injection case names a plausible local handling procedure, but
  requires full endpoint/edition review. Its endorsement heading names another
  medicine. That inconsistency remains a source-owner issue, not an identity fix.
- The standing-order case explicitly cites a local protocol absent from the
  current catalogue. Both printed identifier orderings and the unresolved
  protocol/edition are preserved; no new identity or retirement is inferred.

Five subject/known-endpoint original/text associations passed independent byte
hash checks. All three review packets explicitly say incomplete and retain their
specific gaps. The schema-v2 checkpoint has zero prepared, three blocked and
984 unselected identities. Those are batch-selection states, not a replacement
for the native population counts above. Resume with the same pinned inputs
produced a byte-identical checkpoint. No completed assessment was manufactured.

The broader same-drug and uncatalogued-protocol searches returned no qualified
new endpoint. The first keyword search was limited and included other sites;
its files were not treated as local endpoint evidence. The subsequent site-scoped
queries returned zero hits. These are bounded search results, not proof that an
original is unavailable, absent, withdrawn or safe to replace.

## Visually confirmed extraction gap and candidate recovery

The newer qualified input binds original identity and bytes; it does not prove
that extraction contains the visible document body. One of its 898 associations
has only1,030 characters of signature overlays across a seven-page PDF. Direct
inspection of original page5 shows substantial operative content and named links
absent from that extraction. The current native case is incomplete; no prior
completed assessment is invalidated or rewritten by this observation.

All seven pages were rendered locally at180DPI and processed with the existing
Tesseract5.5.3 English/PSM3 route. A separate10,206-character text representation
now has original, per-image, per-page-text and aggregate hash bindings. The old
original and extraction remain unchanged. OCR accuracy, table alignment and full
visible-page coverage still require inspection before native source promotion or
assessment completion; the text is not clinical advice or an accepted edition.
The advisory corpus check flags exactly this one association. It does not certify
all unflagged extractions. This candidate and the quality hold were handed to the
existing source/native writer rather than changing their source manifest here.
Private receipt: `aspirin-inspection/ocr-proof.json`; text: `ocr-derived.txt`.

## Webhook hold and single-writer handoff

The subscription was not disabled, deleted or changed. Two SDK effects reads hit
a shared cache-lock error; no cache, profile or lock was changed. The supported
existing M365 CLI route then read exact List metadata, subscriptions, receivers,
rules, service socket and alert targets. The eight read operations include the
read-only GetAllRules POST; no native mutation was sent.

The native effects passed the existing exact-target validator: one subscription,
eleven first-party receivers, zero rules and alerts on other libraries. The
previous qualification's accessible Default-flow inspection remains its recorded
scope, not tenant-wide/all-environment coverage. Its original expiry is
**25 October 2026, 04:10:15.900 UTC**. This read did not renew or extend that time.
A subsequent writer must revalidate freshness, actual effects and the current
preimage/ETag; an expired receipt cannot clear the write hold.

The full-population audit found one derived incoming counter and cached incoming
key list still reflecting the pre-existing relationship population. An exact
preimage and two-field correction were handed to the assigned native writer.
The row remains incomplete and its source membership, source count, outgoing
count, authority and decisions must remain unchanged. Application requires one
conditional save, exact after-image readback, zero-write replay and separate
preservation evidence. The correction's terminal result must be recorded before
claiming the cached-context mismatch resolved. No second writer was introduced.

## Commands, tests and private receipts

Use the existing repo-local Python 3.15.1 and existing batch command:

```sh
.venv/bin/python -m unittest tests.test_relationship_citation_cues tests.test_catalogue_relationships -q
node --test tests/test_assessment_effects.cjs
.venv/bin/python -m scripts.ppg_relationship_assessment_batch --catalogue /absolute/private/catalogue.json --relationships /absolute/private/relationships.json --cases /absolute/private/cases.json --output /absolute/private/new-checkpoint.json
```

Eighteen Python and seven Node checks passed. Tests cover wrapped names,
reordering/short names, exact spans, candidate ambiguity, no-candidate holds,
all-candidate retention, duplicate/hash refusal and the unchanged effects gates.
The corpus run is read-only developer analysis, not a deployed completion guard.
A reviewer must still inspect the full subject and relevant endpoints and dispose
all findings, unknowns and existing relationships before preparing completion.

Private evidence is under `.local/relationship-disjoint-batch-20261025/`:
`population-audit-v3.json`, `cue-audit-qualified.json`, `source-pin-verification.json`,
`cases-v2.json`, `checkpoint-v2.json`, `checkpoint-v2-replay.json`,
`reference-proposal-dispositions.json`, `counter-correction-handoff.json` and
`effects-cli-v2/verified.json`, `inspection-warnings.json` and
`aspirin-inspection/ocr-proof.json`. Earlier audit reports and failed read receipts
remain retained; v3 is the current population report. Citation text, native IDs,
webhook locators and detailed packets remain private.

Next: the existing writer reconciles the exact counter correction; source owners
resolve the three reviewed cases' endpoint/edition/inconsistency gaps; continue
reviewed resumable batches using both retrieval methods. The remaining861
reviewable cases and122 held identities prevent full catalogue completion. The
new overlay-only extraction hold is additional quality evidence within that
reviewable set; do not subtract it or silently revise native totals before the
assigned writer performs its qualified source reconciliation.
No schedule, flow change, email, new permission or clinical acceptance is enabled.

The21-member private handoff ZIP passed CRC and every member SHA-256 check. Its
manifest excludes raw webhook/service-token captures; checkpoint replay is exact.
This is local evidence recovery, not another full native-history restore.
