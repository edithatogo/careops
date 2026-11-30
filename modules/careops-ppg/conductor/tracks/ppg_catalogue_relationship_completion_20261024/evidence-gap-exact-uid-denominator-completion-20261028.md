# R52 exact-UID evidence-gap denominator reconciliation — 28 October 2026

## Coverage proof

The exact R52 assessment list contains 987 rows with 987 unique DocumentUIDs and exactly 100 `Needs evidence` rows. The IDs below are the union of the exact-UID query receipts and the selected retained-library reads, and reconcile one-for-one to that native R52 denominator: 100 checked, 100 matched to the denominator, zero missing IDs, and zero unexpected IDs. Every exact `PPGDocumentUID` equality query returned zero capture rows. The final five cases (953, 954, 975, 982, 987) were rechecked after refreshing library metadata; the final readback reported PPG Review Evidence item count 4,926, versioning enabled, last modified 2026-10-28 13:12:30 UTC.

Checked assessment item IDs: `6, 9, 19, 41, 54, 55, 56, 61, 85, 89, 95, 96, 146, 147, 160, 172, 173, 174, 178, 179, 182, 202, 231, 233, 243, 253, 259, 265, 266, 274, 282, 287, 324, 334, 335, 336, 337, 345, 354, 360, 367, 381, 386, 393, 397, 412, 420, 436, 450, 451, 452, 453, 454, 455, 458, 459, 460, 461, 462, 490, 505, 510, 551, 595, 596, 609, 614, 626, 632, 633, 634, 636, 639, 640, 641, 642, 643, 651, 673, 749, 759, 761, 762, 792, 812, 837, 862, 869, 877, 928, 930, 935, 939, 951, 952, 953, 954, 975, 982, 987`.

## Resolution status and limits

All 100 exact-UID checks returned no current capture match; no source or edition was resolved by these checks. Retained candidate material remains unqualified or rejected when identity/edition evidence conflicts. The check is limited to the exact current library route and retained local indices; it does not establish global absence. No content was fetched, no external search was performed, and no native rows, states, manifests, or histories were changed. The 100 cases remain `Needs evidence`; this closes the exact-UID screening denominator only, not source recovery, assessment completion, clinical acceptance, or full-lane acceptance.

Private run receipts are under `.local/relationship-evidence-gap-exact-uid-r4/` through `r15/`, plus the earlier retained-library check and R52 case packets. Denominator audit: `.local/relationship-evidence-gap-exact-uid-r15/denominator-audit.json`.

This denominator reconciliation supersedes intermediate cumulative checked/unchecked captions in the dated follow-up notes; the individual batch query outcomes and case-specific holds remain unchanged.
