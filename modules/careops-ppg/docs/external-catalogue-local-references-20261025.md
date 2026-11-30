# T1 local-reference continuation — 25 October 2026

This is a dated 25 October evidence snapshot, not current native-state or full-track acceptance.

This is the dated EC-04/EC-05 continuation receipt for the bounded local
NSQHS citation set. It does not close T1 or establish policy applicability.

## Native result

The External Publications list now has 548 rows: 134 pre-existing rows, 311
hash-bound Reference rows and 103 Resolution rows. The 115 new rows were created
one at a time with exact readback; a fresh export matched the prepared record
payloads, and all 433 pre-existing rows were preserved. Every row remains
`Proposed`. No human resolution or clinical-applicability decision was accepted.

The 103 exact candidate resolutions are kept distinct by evidence level:

| Resolution level | Count | Treatment |
|---|---:|---|
| Publication | 92 | Exact title/advisory identity candidate; edition not inferred |
| Edition | 6 | Exact title plus recorded edition phrase; Proposed only |
| Action | 5 | Local action-register key candidate; publication and edition fields remain empty |

The exact-candidate ledger contains 103 occurrences. 87 match an initial
hash-bound Reference occurrence. 16 citation spans fall outside that occurrence
set; these produce 12 distinct Reference rows because four repeated spans are
coalesced by their source identity and offsets. Original/text SHA-256, retained
source version, line, exact citation text and context are preserved. Page is
explicitly unresolved where the exact-candidate ledger did not record it.

The existing PPG `DocumentUID` formatter retains its prior children and exposes
the External standards references link. Native readback confirms a
`Reference resolutions` view and the row link formatters. Live filtered reads
verified one PPG and its corresponding Proposed resolution for each of the
publication, edition and action examples; their reverse links resolve to the
exact `DocumentUID`-filtered PPG view.

## Remaining EC-04/EC-05 work

- N07 / EC-04 remains partial. The direct occurrence set still has 25 unlinked
  rows. A separate broad lexical screen has 308 additional candidates outside
  that set; those candidates remain unreviewed and were not promoted. 155
  catalogue identities have no retained source text in the inspected corpus.
- N09 / EC-05 remains partial pending visual/browser-level link acceptance. The
  native filtered target reads and configured views are verified, but they do
  not prove every user-facing rendering or access path.
- N10 / EC-06 and the tranche closeout remain open for full-scope replay,
  conflict/recovery and denominator reconciliation. This increment does not
  complete the wider mandatory/normative corpus, source acquisition, maintenance,
  or applicability decisions.

## Evidence and validation

Detailed source spans and tenant receipts are private under
`.local/ec04-reference-navigation-20261025-v3/`; the final native export and
mutation journal are under `.local/ec04-reference-navigation-20261025-v2/`.
The prepared bundle and payload fingerprints are retained in private evidence.

Focused tests passed on the repo-local Python 3.15.1 profile (19 Python tests;
11 Node tests). Exact-target live reads and the fresh native export/readback
matched the proposed snapshot. Broader suite, visual/browser acceptance and
complete T1 acceptance remain separate.
