# MJP source-only storage preflight receiving receipt — 1 December 2026

**Status:** independently reviewable synthetic acceptance candidate; current-head CI pending. **No native or operational qualification.**

## Receiving reconciliation

- Receiving CareOps `main` was `54cd401a9605547490982a5e3c220cd44f137349` (1 December 2026). Source PRs #321/#323/#324/#325 were already merged; none is replayed.
- The maintained module source is `modules/careops-medical-job-planning/`. Its `storage-contract.json` remains a **20-List/one-Library, unprovisioned logical inventory** with all three physical ACL cohorts unverified. This PR does not alter that contract or the existing Power BI workforce source/feeds.
- Existing PR #314 is the separate **CareOps Workforce native Power Platform** authoring lane, with three read-only Standard SharePoint WDL candidates and privileged writers disabled. Its native JP-NF04–08 and G2–G6 criteria are **not completed**. PR #310 owns PPG diagrams; PR #330 owns independent cross-module tests; PR #344/#351 retain historical recovery/receiving ownership. No files are taken from those branches.
- Earlier unmerged `feat/mjp-storage-preflight-20261113` at `4e46359f246a61859fd6d44b1ca745b090d2eadb` was **33 commits behind** the inspected `main`. This slice carries forward only its independently useful *read-only comparator idea*. Its speculative field additions and its unverified pre-existing source qualification claims are **not imported**.

## Smallest unclaimed increment

- `storage_preflight.py`: pure offline fictional SharePoint structural comparator. Requires the maintained unprovisioned source contract and an explicitly labelled, bounded synthetic readback. Detects missing/extra Lists and Library, missing `Key` fields, unverified uniqueness, logical boundary mismatches, permission-scope review threshold (5,000) and duplicate/malformed inventories. An incomplete listing yields **unverified**, not zero/missing. Output always has `native_authenticated=false`, `permissions_qualified=false`, `provisioning_authorised=false`, `mail_enabled=false` and `write_operations=[]`.
- `tests/test_mjp_storage_preflight.py`: nine focused synthetic contract cases, including an exact 20-List/one-Library fixture, incomplete enumeration, drift, uniqueness/permission failures, spoofed or non-fictional input, and no-write/no-send boundaries.
- The existing module-owned Python **3.15.1** CI workflow is extended to compile the helper and execute the focused test without modifying required security, privacy or parent gates.

## Qualification and blockers

A passing fictional structural comparison is **not** SharePoint list creation, real internal-field readback, permissions, access denial, identity/delegation, durable CAS, native import, records retention, or industrial-policy adoption. It cannot be used as approval to connect to a tenant. The real SharePoint-vs-Dataverse security decision (MJP-P03), physical layout and scale qualification (MJP-103), actual native capability/owner assessment (MJP-201), and G2–G5 remain open.

Retain PR-head and merged-main evidence separately. Do not merge without the applicable checks and independent review, and do not initiate site writes, deployment, communication, email, permission grants, release or external publication.
