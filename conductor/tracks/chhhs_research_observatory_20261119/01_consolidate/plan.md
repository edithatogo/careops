# Tier 1 implementation plan

- [x] Read prior scope and state; preserve earlier PR/track ownership and external-source independence.
- [x] Implement the documented bounded source capability in the modules listed in metadata.
- [x] Write failing tests first and run focused RED → GREEN diagnostics on available Python 3.13.5.
- [x] Apply author-review fixes and rerun the combined package suite.
- [x] Document contract limitations, source prerequisites, incomplete outputs and exact runtime distinction.
- [ ] Execute on CareOps Python 3.15.1 and run current-head parent source/privacy/security/harness gates.
- [ ] Complete this tier's operational prerequisites: Qualify actual provider credentials/rates/rights, run complete paginated cohort discovery, independently assess affiliation and historical naming, and implement incremental restart/ETag state.
- [ ] Obtain independent scientific/engineering review and exact-scope acceptance receipts.
- [ ] Archive only after all declared Must acceptance evidence is complete; do not archive based on this package alone.

Focused commands (from CareOps root with its qualified local Python):
`python -m unittest discover -s portfolio-scripts/checks -p test_observatory_tier1.py -v`

`python -m unittest discover -s portfolio-scripts/checks -p test_observatory_harvest.py -v`



## 19 November 2026 continued implementation

- [x] Implement: Durable hashed paginated checkpoints and explicit `--resume` support.
- [x] Verify focused tests: `test_observatory_resume.py`.
- [ ] Conditional ETag/304 refresh acceptance and full live cohort licence/coverage qualification remain.
- [ ] Archive only after every Must criterion, including independent approval, has a verifiable receipt.
