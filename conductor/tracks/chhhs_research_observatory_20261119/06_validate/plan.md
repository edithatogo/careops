# Tier 6 implementation plan

- [x] Read prior scope and state; preserve earlier PR/track ownership and external-source independence.
- [x] Implement the documented bounded source capability in the modules listed in metadata.
- [x] Write failing tests first and run focused RED → GREEN diagnostics on available Python 3.13.5.
- [x] Apply author-review fixes and rerun the combined package suite.
- [x] Document contract limitations, source prerequisites, incomplete outputs and exact runtime distinction.
- [ ] Execute on CareOps Python 3.15.1 and run current-head parent source/privacy/security/harness gates.
- [ ] Complete this tier's operational prerequisites: Run parent Python 3.15.1, exact-head CI, privacy/security and inventory gates, independent science review, source rights, cohort validation and native execution. Resolve PR #319 conflicts on its owner branch; do not auto-merge.
- [ ] Obtain independent scientific/engineering review and exact-scope acceptance receipts.
- [ ] Archive only after all declared Must acceptance evidence is complete; do not archive based on this package alone.

Focused commands (from CareOps root with its qualified local Python):
`python -m unittest discover -s portfolio-scripts/checks -p test_observatory_tier6.py -v`

`python -m unittest discover -s portfolio-scripts/checks -p test_observatory_integration.py -v`

`python -m unittest discover -s portfolio-scripts/checks -p test_observatory_review.py -v`



## 19 November 2026 continued implementation

- [x] Implement: Archive gating separated from source checks: verified receipts alone cannot authenticate acceptance.
- [x] Verify focused tests: `test_observatory_tier6.py`.
- [ ] Independent sign-off and exact-parent-runtime/hosted CI still block archival; structural evidence alone is not acceptance.
- [ ] Archive only after every Must criterion, including independent approval, has a verifiable receipt.


## OpenAlex / PubMed public-snapshot verification — 19 November 2026

- [x] Implement exact-PMID overlap audit as an aggregate-only, public-source module (`research_observatory/public_snapshot_audit.py`).
- [x] Add eight synthetic TDD checks for duplicate identifiers, non-overwrite, DOI conflicts, date ambiguity, provisional years and private-title exclusion.
- [x] Record the November snapshot external-data overlap and the 14 conflicting DOI assertions (see pinned provenance).
- [ ] Replay audited source files on the qualified host; obtain independent conflict resolution, source rights and publication-cohort acceptance.
