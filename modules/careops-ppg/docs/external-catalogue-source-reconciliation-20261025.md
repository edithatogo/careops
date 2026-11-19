# External catalogue source reconciliation — 25 October 2026

This is a dated 25 October evidence snapshot, not current native-state or full-track acceptance.

This additive reconciliation consumes the retained 25 October source pages and
heading proposals. The row-level record is the private
`.local/external-catalogue-continuation-20261025/source-reconciliation-v1.json`;
it includes SHA-256 references to its inputs, all 77 source observations, all 81
heading occurrences, all nine legacy entries, the 43 edition targets and the 21
PDF representation candidates. The input contract and earlier assertions remain
unchanged.

## Reconciled outcomes

- The 77 requested official URLs produced 75 retained HTML pages and two held
  403 search responses. No requested page redirected, and every retained page's
  canonical link matched its requested URL. The held search pages remain unknown,
  not evidence of absence or withdrawal.
- The 81 heading occurrences map to 77 proposed URLs. Three repeated-URL groups
  are duplicate or cropped heading aliases; preserve their source occurrences,
  while treating each exact URL as one page identity. One collision misbound the
  label “Advisory CMO 25/03” to the CMO 25/02 notification URL. Its resolved URL
  is the separate retained CMO 25/03 sampling page; after correction, both its
  full title and shortened “Sampling for accreditation assessment” label resolve
  to that page. The original proposal stays in the ledger beside the correction.
  The final URL-level alias set has four groups; no publication records were
  merged.
- The source-heading dispositions remain review classifications: 44 NSQHS or
  cross-scope leads and 37 wider-backlog leads. None was applied to existing
  publication, inventory or applicability records. The CMO 25/03 correction
  repairs URL identity only; it does not make the item NSQHS-applicable.
- The nine legacy unlinked entries are each listed as text under the retained
  Commission page's “Rescinded advisories” heading. Their missing reason is now
  recorded as inventory selection only: they were retained because they appeared
  in the rescinded-advisory inventory. This does not restore a publication URL,
  reverse their Withdrawn status or establish current applicability.
- All 43 selected targets remain exact-edition-unverified. No exact-edition key
  was added. A publication title or date assertion, capture timestamp and native
  file-history version remain separate evidence types.
- All 21 PDF link occurrences map to an existing retained PDF Capture record;
  each corresponding PDF SHA-256 matches the prior native download receipt. The
  21 native SharePoint file-history labels are `1.0`; this is separate from the
  publisher's edition assertion. This confirms retained PDF representation bytes
  for those mapped captures. None has an exact-edition binding, and the required
  representation denominator remains undeclared; the 21 links are not a complete
  mandatory/normative representation inventory.

## Change boundary

The reconciliation is a versioned local evidence ledger. It does not rewrite the
frozen contract, native source records, withdrawn assertions, clinical decisions
or the existing two-class heading proposal. There were no native writes. The two
403 endpoints and the 43 edition bindings remain open evidence gaps. Wider source
coverage and the required representation denominator still need an authoritative
scope definition before either milestone can close.

Validation used the explicitly selected repo-local Python 3.15.1 profile. The
ledger builder asserted the input denominators and checked that all 21 mapped
capture keys exist, exactly one heading collision was corrected, and the nine
legacy rows were retained. The ledger fingerprint remains in private evidence.
