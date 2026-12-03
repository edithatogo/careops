# Central review batch 03 at R52 — 28 October 2026

This addendum advances the R52 central review count and corrects the pending
lead denominator using the exact R52 native snapshot. It records evidence
review only; it does not authorize clinical acceptance or native writes.

## Items 881–885

The five partition-03 packets passed central validation against the exact R52
assessment, catalogue, and relationship snapshot. Packet and receipt SHA-256
bindings matched. Each subject assessment and its relationship membership
matched the receipt preimage. Source bytes and extracted text matched the
retained manifest, and exact native capture reads matched byte length, PDF
hash, text hash, and stable file metadata. Candidate target identities and
their incident relationship history matched where candidates were supplied.

| Item | Literal leads | Manual cues | Central disposition |
|---:|---:|---:|---|
| 881 | 2 | 12 | Sensitive sexual-safety content remains held for qualified review. |
| 882 | 25 | 17 | Eleven target candidates remain incomplete; an existing Proposed incoming row is preserved. |
| 883 | 0 | 9 | Operational back-transfer references have no qualified endpoint. |
| 884 | 0 | 9 | Source identifier differs by one character; edition identity remains unresolved. |
| 885 | 0 | 13 | Source month variant and high-risk pulmonary-embolism content remain unvalidated. |

All five assessments remain `Needs relationship review` and incomplete. No
assessment transition or relationship publication was prepared. The central
evidence-packet count advances from 626 to **631 unique cases**. Validation
evidence is retained privately at
`.local/relationship-central-review-r52-batch03/validation.json` (SHA-256
`3f9bb139a7294bf4ef30ac0aaf4da4d195d40ac5a460f522fe33a77db1e504e6b`).

## R52 retrieval-lead reconciliation

The frozen lead ledger contains 2,164 occurrences. The R52-derived ledger
reports 29 native disposition entries and 12 entries newly reconciled from the
prior pending baseline. Its row-state projection records 15 linked findings,
15 not-a-relationship dispositions, one historical conflict that must retain
both sides, and 2,133 unreviewed occurrences. The current native pending
application population is **2,134** (2,133 unreviewed plus the preserved
conflict). The original 2,160 baseline is superseded.

Nine additional item-857 occurrence-only negative dispositions passed central
validation against its current R52 capture and text. They have not been applied
natively because assessment 857 remains incomplete. These occurrence-level
results do not complete the assessment or establish that no other relationship
exists. Therefore 2,125 pending leads do not have this type of local central
validation; the 2,134 native pending-application count remains unchanged.

The corrected derived reconciliation and central validation remain private at
`.local/cr03-central-validation-r52/summary-r52-r2.json` and
`.local/cr03-central-validation-r52/validation-r2.json`. The earlier `r1`
reconciliation and validation used a stale baseline and must not be used.

## Limits and next work

The retained VS Code PAC profile is authenticated again and the exact
Queensland Health organization read succeeds. The R52 webhook-effects check
expired at 12:41:06 UTC, so it must be refreshed for the exact list immediately
before any approved assessment mutation. The R52 baseline still has 809
incomplete reviewable assessments, 100 evidence gaps, and 22 source/extraction
holds. Native coverage, replay, recovery, current authority, and clinical
acceptance remain distinct and open gates.
