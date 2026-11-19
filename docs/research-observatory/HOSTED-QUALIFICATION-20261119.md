# CareOps integration and hosted qualification — 19 November 2026

**Source branch:** `feature/chhhs-research-observatory-tiered-20261119`  
**Draft PR:** https://github.com/edithatogo/careops/pull/354  
**First published source commit:** `c366aacc81a9147bfe35e49697e608f85c650e59`  
**Parent base at branch creation:** `4392fd9c87d363b42e01491124bbcf6e0cb1ec0a`  
**Existing bibliometrics PR #319:** unchanged; upstream conflicts remain in that separate PR.

## Hosted checks at first commit

Thirteen triggered GitHub Actions workflows returned `conclusion=failure`, including the new `External research observatory (source only)` run #44535352050 and the Public source boundary run #44535351654. The examined jobs reported **zero steps**, `runner_id=0` and no runner name. The job-log API returned a 404. This is **not evidence that any tests ran and failed**; the reason the jobs failed to start has not been independently established.

Do not change a test, bypass a gate, or weaken privacy/security to remove these statuses. Confirm runner provisioning/account/workflow entitlement on the authorised GitHub host; then rerun exact-HEAD source, privacy, public-source, security and harness gates on the final commit. A newer code commit requires a new exact-HEAD check. The source-only PR remains draft.

## Local, non-substituting checks

- Source-only suite: **150 / 150 tests passed** on available Python **3.13.5** (after eight new public-snapshot concordance tests). CareOps pins Python **3.15.1**; exact-runtime execution is still **not verified**.
- Python source compiled successfully on 3.13.5; six JSON Schema files parse under Draft 2020-12.
- The `public_snapshot_audit.py` entrypoint is deterministic and accepts the two external public CSV snapshots by path; no private publication register is used. Full empirical rerun on the separate legacy public snapshot files is required on the approved host.
- Author review and synthetic tests are **not independent scientific, security, cohort or operational acceptance**.

**Conductor disposition:** six tracks retain `status=in_progress` and `archive_eligible=false`. Deployment, publication of approved institutional conclusions, merge to main, or archival needs the exact outstanding evidence.
