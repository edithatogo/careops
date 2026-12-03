# Pending retrieval lead reconciliation against current native state — 27 October 2026

The frozen lead ledger was replayed against the exact 13:22 UTC current native
catalogue, relationship and assessment lists. This refresh changes no native
rows and adds no substantive lead decisions. It updates the older 12:29 UTC
input used by the 12:29 reconciliation report, which preceded the existing
915 and 923 no-finding assessment completions.

All 2,164 frozen lead identities reconcile:

| Current state | Count |
|---|---:|
| Consistent linked-finding dispositions retained natively | 4 |
| Consistent not-a-relationship dispositions retained natively | 14 |
| Historical/native conflict preserved without choosing a side | 1 |
| Still pending substantive disposition | 2,145 |
| Total | 2,164 |

Fifteen entries that were pending in the older overlay now match dispositions
already present in native assessment evidence. The current pending population
is 2,047 with retained reviewable coverage, 73 with a target evidence hold, and
25 ambiguous target sets. Fifty pending leads have exact local review evidence;
58 packet references matched exact source/text/locator/quote, while 15 packet
entries remain held. These measures overlap and must not be added together.

The refresh found 17 native disposition entries, preserved the one historical
conflict, verified 24 distinct source hashes and performed zero native requests,
writes, assessment completions or authority changes. The full 2,164-row ledger,
held packet list, input pins and adapted replay script are in
`.local/cr03-retrieval-leads-20261027-r23/`. Summary SHA-256
`ba28953803971f8909c1634efe8b982feaae60f3ac2baf1e04f4ade04519590f`; current
native list wrapper SHA-256
`d26c80e5233833a04e03d073467c71d78656e9cb54f52413d3eb99952f4a4597`.

This is accounting and replay evidence, not completion of the 2,145 pending
substantive decisions. The assessment-list production write hold remains in
place; no clinical acceptance is asserted.

## 13:30 UTC exact-list confirmation

A further retained-CLI read saved exact list metadata, rows, versioning and last
modified dates. Catalogue, assessment and relationship row hashes and counts
match the 13:22 UTC read exactly; the assessment list's last modification remains
`2026-10-27T12:51:31Z`. Replaying the same 2,164-key ledger against this R24
snapshot reproduced the same 4 linked, 14 not-a-relationship, one conflicting
and 2,145 pending states, with zero writes. The current evidence is under
`.local/relationship-current-native-reconciliation-20261027-r24/` and
`.local/cr03-retrieval-leads-20261027-r24/`; the R24 summary SHA-256 is
`fb46b3a2ecdd2de937b8c3a5e91add398e955c6dcd719cefd3a98715d622402c` and the
exact native metadata/rows wrapper SHA-256 is
`cc01f15f12c43a03ec5dd84b10ebe5f13b213fccd03a7d7cd0ed2ddd2e584e44`.
