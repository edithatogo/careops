# Tier 2 implementation plan

- [x] Read prior scope and state; preserve earlier PR/track ownership and external-source independence.
- [x] Implement the documented bounded source capability in the modules listed in metadata.
- [x] Write failing tests first and run focused RED → GREEN diagnostics on available Python 3.13.5.
- [x] Apply author-review fixes and rerun the combined package suite.
- [x] Document contract limitations, source prerequisites, incomplete outputs and exact runtime distinction.
- [ ] Execute on CareOps Python 3.15.1 and run current-head parent source/privacy/security/harness gates.
- [ ] Complete this tier's operational prerequisites: Qualify reference populations, public source drift, model-selection bias and indexing-lag effects; retrieve actual iCite and remaining complete reference neighbourhoods; validate forecast intervals prospectively.
- [ ] Obtain independent scientific/engineering review and exact-scope acceptance receipts.
- [ ] Archive only after all declared Must acceptance evidence is complete; do not archive based on this package alone.

Focused commands (from CareOps root with its qualified local Python):
`python -m unittest discover -s portfolio-scripts/checks -p test_observatory_tier2.py -v`



## 19 November 2026 continued implementation

- [x] Implement: Paired DOI/PMID source concordance and registered-use-gated Dimensions Metrics indicators.
- [x] Verify focused tests: `test_observatory_concordance.py, test_observatory_dimensions_metrics.py`.
- [ ] Dimensions organisational registration, prospective scientific reference normalisation and citation-source concordance on a verified cohort remain.
- [ ] Archive only after every Must criterion, including independent approval, has a verifiable receipt.
