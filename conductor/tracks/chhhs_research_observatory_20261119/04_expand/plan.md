# Tier 4 implementation plan

- [x] Read prior scope and state; preserve earlier PR/track ownership and external-source independence.
- [x] Implement the documented bounded source capability in the modules listed in metadata.
- [x] Write failing tests first and run focused RED → GREEN diagnostics on available Python 3.13.5.
- [x] Apply author-review fixes and rerun the combined package suite.
- [x] Document contract limitations, source prerequisites, incomplete outputs and exact runtime distinction.
- [ ] Execute on CareOps Python 3.15.1 and run current-head parent source/privacy/security/harness gates.
- [ ] Complete this tier's operational prerequisites: Complete ANZCTR and funder-source imports, source-specific provenance, and authorised Dimensions/Overton/patent integrations. No licensed access or procurement is assumed.
- [ ] Obtain independent scientific/engineering review and exact-scope acceptance receipts.
- [ ] Archive only after all declared Must acceptance evidence is complete; do not archive based on this package alone.

Focused commands (from CareOps root with its qualified local Python):
`python -m unittest discover -s portfolio-scripts/checks -p test_observatory_tier4.py -v`



## 19 November 2026 continued implementation

- [x] Implement: Controlled ANZCTR ACTRN/provisional identifier import with no site or effect inference.
- [x] Verify focused tests: `test_observatory_anzctr.py`.
- [ ] Import qualified ANZCTR data and actual Australian grant exports; licensed provider relationships and internal site verification remain.
- [ ] Archive only after every Must criterion, including independent approval, has a verifiable receipt.
