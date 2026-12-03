# Relationship evidence-gap reconciliation — 24 October 2026

This increment resolves retained-evidence associations and clarifies edition
assertions. It does not complete relationship assessments, amend source documents,
establish current authority, or apply the source importer's identity ledger.

## Reconciled outcome

| Measure | Earlier relationship baseline | Reconciled evidence |
|---|---:|---:|
| Catalogue identities | 987 | 987 |
| Text usable for retained-edition relationship review | 788 | 865 |
| Missing qualified text/identity | 155 | 100 |
| Source/edition holds | 44 | 22 |
| Unbound source rows in relationship coverage | 1 | 0 |
| Completed relationship assessments | 0 | 0 |

The 199 original gap cases are individually accounted: 77 are now usable for
retained-edition review and 122 remain open. The unbound source row corresponds
to an existing missing-text catalogue case; it is not an additional identity.

### Missing text

Text was located and qualified for 55 formerly missing cases. Fifty-three become
reviewable; two remain held for contradictory source edition labels. The work
reuses the later source-search reconciliation and retained originals rather than
assuming the older relationship snapshot was the latest acquisition result.

A single native `PPGDocumentUID` field did not represent every qualified
association: some captures were unassigned or shared by multiple catalogue
entries. Explicit association evidence now links the existing native capture and
persistent catalogue identity without rewriting that field or merging identities.

63 existing native originals/capsules were downloaded and independently hashed
between stable metadata reads, yielding 64 source associations. ZIP-held Office
originals were verified against the actual member bytes and original hashes;
container hash, original hash, source edition and native file revision remain
separate. Full PDF text, Word text, and DOCX body/header/footer/note text were
extracted with the existing CLI/standard-library routes. Text extraction is not
visual fidelity or substantive review, especially for legacy Word images/layout.

The remaining 100 missing cases comprise 81 without a qualified original located,
17 with explicit identity conflicts, and two retained identities outside the
current active-source snapshot. Every case retains its candidate/rejection
reasons and next action in the private ledger. Prior targeted SharePoint, local,
mailbox and public search evidence is reused with its actual limitations; selected
archive/OCR searches did not find further identity-qualified originals. Absence
from these searches is not proof that a document does not exist.

### Edition assertions

All 44 original holds were examined against the source's own version labels:

- 24 have a consistent retained body edition. Different numeric formats, stale
  identifier editions and an external document's version are kept distinct.
  These cases are usable only within the pinned retained edition.
- 20 retain contradictory or insufficient body-edition assertions. No majority
  footer vote or apparent-typo correction establishes their edition.

Checking the newly associated sources exposed six additional holds. Four have
consistent retained body editions; two retain contradictions. Hence the current
22 holds are 20 original cases plus two newly exposed cases. All original files,
old qualifiers, encoded identifiers and conflicting passages remain preserved.
A body-edition clarification does not establish the requested/current edition,
authorisation, approval or clinical applicability.

### Source membership

The unbound edition-bearing source code has one existing catalogue identity with
the same identifier family, complete title and custodian. A snapshot-bound alias
assertion resolves its membership for relationship coverage, retaining both old
and new codes. No UUID was minted and no native source field was changed.

The authoritative importer alias ledger remains unchanged. Apply any importer
amendment through the existing identity-application mechanism and its assigned
writer; this analytical binding does not replace that mechanism or its recorded
decision/application/readback requirements.

## Native state and access limits

All 987 catalogue rows, 987 assessment rows and 18 Proposed links were read back
unchanged. Source workbook metadata remains version 1795.0 and matches the retained
reconciliation pin. There were zero native writes, source-register changes, email
sends, flow activations, premium connectors or Copilot operations.

Native assessment states still reflect the earlier 788/155/44 baseline. One
assessment-list webhook remains present, so the existing effects guard continues
to hold assessment updates. Reconcile that subscription before applying changed
assessment evidence; do not disable it or infer that it sends email. Neither this
hold nor the pending importer step is concealed by the local coverage counts.

A direct CLI request and the normal in-app browser both returned HTTP403 / Access
Denied for one known QHEPS source asset. No authentication/session change or bypass
was attempted. This qualifies that exact failed acquisition route, not every
possible source URL or permission. The remaining gaps require actual originals,
clarified identifiers/editions, or an accessible existing acquisition route.

## Verification and continuation

32 focused Python tests pass, including eight new source-binding, capsule,
ambiguity, version-normalisation and contradictory-label checks. Nine unchanged
Node persistence/completion tests also pass. All 50 real edition classifications,
987 catalogue identities and 985 coverage source bindings were independently
recomputed. Python3.15.1 was verified; a transient disappearance of the shared
interpreter was isolated using a new private repo-local3.15.1 runtime. The shared
runtime subsequently returned and passed its focused checks; it was not modified.

The coverage function accepts explicit `membership_bindings` and
`capture_bindings`; without them its previous refusal behavior is retained. It
requires pinned identity/capture evidence, actual verification attestations and
capsule-member identity where applicable. These are evidence contracts, not an
automatic source-acquisition or identity-approval system.

Recompute the private qualified report without overwriting earlier evidence:

```sh
.venv/bin/python -m scripts.ppg_catalogue_relationships \
  --input .local/relationship-evidence-gaps-20261024/inputs-qualified.json \
  --output .local/NEW-QUALIFIED-RELATIONSHIP-COVERAGE.json
.venv/bin/python -m unittest tests.test_relationship_evidence_gaps -q
```

Private evidence root: `.local/relationship-evidence-gaps-20261024/`.
Use `coverage-qualified.json`, `inputs-qualified.json`,
`version-reviews-qualified.json`, `gap-ledger.json`, `resolution-summary.json`,
`membership-bindings.json`, `new-source-bindings.json`, `capture-*.json`,
`preservation-proof.json` and `qheps-access-check.json`.
The qualified inputs/report supersede intermediate preparation reports. Continue
full relationship/endpoint assessment for reviewable texts, and retain the 100/22
outstanding gaps until the required original or identity/edition evidence exists.


## Metadata-only refresh — 27 October 2026

The [CR-03 retained-metadata pass](../conductor/tracks/ppg_catalogue_relationship_completion_20261024/metadata-reconciliation-20261027.md)
is complete at its explicitly dated retained snapshots. All987 identities and
985 active-source memberships reconcile, with zero unbound rows. The100 missing
text/identity cases (81 unlocated,17 identity conflicts,two outside-source) and
22 edition holds remain unresolved; no new metadata-backed resolution or binding
was established. All2,164 leads are accounted: four prior dispositions and2,160
pending, including25 ambiguous targets. The separate retained assessment snapshot
marks35 complete and830 awaiting review; this pass performs no policy review or
new assessment and does not overwrite another owner's progress counters. Earlier
evidence and all native/source files remain unchanged; CR-03 remains open.
