# Relationship corpus review — 24 October 2026

The requested cohort remains **incomplete**: 788 available-text cases still require completed assessments; 1,944 of the 1,948
frozen literal leads remain undisposed. Queue preparation
is not substantive review. No real completed assessment is claimed.

## Verified increment

- A lossless private workset accounts for every available-text case and frozen
  lead, retaining exact lead hashes, passages and both endpoint evidence manifests.
- Candidate target occurrences comprise 1,704 with retained text, 219 without
  text, and 50 with edition/extraction holds. These sum to 1,973 target occurrences
  because a lead can have multiple candidate identities. They are not unique PPG
  counts, and available text does not prove the cited edition matches.
- Four short sources received an initial full-text reading; two shared endpoint
  texts were compared. Four additional connections were saved/read back in the
  existing relationship list: three Proposed dependencies and one Proposed
  reference. The 12 earlier links remain exact, giving 16 Proposed links at that checkpoint; see the subsequent paired review below.
- Shortened titles produced real connections absent from the literal baseline.
  The additional findings supplement the baseline; they do not dispose any of
  its 1,948 leads or establish absence in other zero-match documents.
- Four attributable partial-review notes, source/text pins, inspected ranges,
  unresolved target/edition questions and finding keys are retained privately.
  No assessment was promoted, and no clinical acceptance/currency was inferred.

## Native assessment write hold

The current assessment list has one webhook subscription, unlike the previously
qualified empty-effects baseline. The native guard stopped before assessment
updates. Its endpoint is a Microsoft push-service host; that observation alone
has not qualified its downstream effects. Preserve the subscription and reconcile
its purpose/effects before using the guarded assessment writer. Do not disable it
or infer that it sends email. Relationship-list effects checks were empty; the
independent relationship saves proceeded. All 987 assessment rows remain exact.

## Reproduce review preparation

Use the explicitly selected repository interpreter (verified Python 3.15.1):

```sh
.venv/bin/python -m scripts.ppg_relationship_workset \
  --input .local/catalogue-relationships-20261024/inputs.json \
  --coverage .local/catalogue-relationships-20261024/coverage.json \
  --leads .local/catalogue-relationships-20261024/literal-leads.json \
  --output .local/NEW-PRIVATE-WORKSET.json
.venv/bin/python -m unittest tests.test_relationship_workset tests.test_catalogue_relationships -q
```

Output creation is exclusive. Text hashes, source/lead pins, passage offsets,
identities and duplicate leads are checked before output. Every matching operative
cue line retains its original offsets; there is no top-N truncation. This bounded
cue lexicon is a reading aid, not an implicit-dependency detector or a substitute
for reading the whole document. A cited edition starts explicitly unreviewed.
Original PDF bytes must additionally be verified during substantive review and
completion, as required by the existing completed-assessment validator.

## Continue the actual assessment

1. Reconcile the assessment subscription without changing it or other writers.
2. Resolve the four initial cases' named but unbound documents, missing endpoint
   text, version inconsistencies and remaining comparison scope. Keep them open
   until the full contract passes; preserve the new saved Proposed links.
3. Review every remaining source's full text, including shortened citations,
   prerequisite actions, handoffs, governance and contradictions. Examine both
   endpoint editions for each substantive finding; retain explicit unresolved
   cases rather than substituting a similar title or newer edition.
4. Dispose every frozen lead, add independently found implicit connections, and
   compile/save each genuinely completed packet through the existing conditional
   completion workflow. Reconcile fresh native snapshots and preserve edits.

Private receipts: `.local/catalogue-assessment-corpus-20261024/`, including
`workset.json`, `initial-reviews.json`, `relationships-final.json` and
`final-proof.json`. Source text, identities, tenant bindings and operational
citations remain outside Git. No source writes, email or flow activation occurred.

## Subsequent paired review

Two paediatric/adult document pairs were read and compared in full. The operative
preparation branches defer to their named adult documents for a specific weight
category. Two additional branch-limited dependencies were saved/read back, bringing
the current total to **18 Proposed links** (six added during this corpus increment:
five dependencies and one reference). Different paediatric/adult rates and profiles
remain distinct; these proposals do not establish interchangeable instructions.

Four frozen leads now have attributable private dispositions: two references linked
to the saved findings, and two false-positive matches in the sources' own endorsement
headings. Exact lead hashes, endpoint editions, source bytes, target identities and
saved finding keys reconcile. **1,944 frozen leads and all 788 completed case
assessments remain outstanding.** These local dispositions have not been written
to the held assessment list. The original workset retains its unreviewed baseline;
`paired-lead-dispositions.json` and `dex-lead-dispositions.json` are the immutable
review overlays, reconciled in `lead-reconciliation.json`. Native link readback is
`relationships-dex-final.json`; all earlier 17 links were preserved when the last
link was added.
