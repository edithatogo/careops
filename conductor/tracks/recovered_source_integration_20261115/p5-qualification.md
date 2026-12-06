# P5: owner-preserving source, gate and gold-layer qualification

**Status:** bounded, standalone P5 assurance *implementation* with synthetic tests; recovered P5 source/admissions and live operations **remain held**. No recovery application import, upstream plugin installation, source activation, native provider, notification send, consumer record or external API call is included. PR334 (`6af804a0-2e6c-83ec-b207-9e72c38da276`) retains sole suite integration authority.

## Immutable source context

- Receiving main was re-read as `11f5b224fdd0263cc9ec7f27441231eb72674a24`; repository visibility was **private** on 19 November 2026. Do not infer rights from repository visibility or a publication inventory.
- Producing P1 base is existing recovery PR338 `22cadce09e4a768cf3a228c65e4cd05c52e9962e`; this P5 candidate is independently stacked on PR340 `0ba782777767e95bb9ff58d932d8497a50b02f8d`, which itself is stacked on PR338/337. P2 PR341, P3 PR342 and P4 PR344 are **separate siblings** and their review/acceptance does not flow through this P5 branch.
- P1 source record `p1-reconciliation.json` SHA-256 `2c82e01fe45a9d020e0d42e8cc447e4a35ee423f0f7ac802e50c0e0fb8ae0a66` is historical, with unadmitted P5-TOOLING (7 paths, PR314), P5-GATE-REPORTING (2 paths, PR313) and P5-VERTICALS (9 paths, receiving owner unassigned). All **18** are still held; they are part of the full set of **191** held recovered-source exceptions.
- Original user-supplied v0.7.1 ZIP SHA-256 `3768e7845f3fbfd749e5e66fd70f79742c3b0c84741708b66e5e9792ba564dd6` was inspected read-only, privately. All 18 expected P1 SHA-256 source identities match the ZIP bytes, including the seven optional tool/settings files. This verifies byte parity *with the supplied archive*, not creator rights, upstream matching, safe host execution, or admission.
- [P5 metadata-only 18-path ledger](p5-source-metadata.json) binds the original path and source SHA-256, proposed PR route, original held status and all acceptance flags. Raw bytes, retained source bundles, tenant identities, private records, credentials and third-party source are absent.

## Implemented independent acceptance probes

| Scope | File | Qualified locally as independent reference | Not qualified |
| --- | --- | --- | --- |
| P5-TOOLING | `tools/p5_assurance.py` | Exact seven-file read-only digest comparison against pinned P1; cross-packet uniqueness, explicit held-status, source paths, ownership and 18-path completeness; no ambiguous approval flags | Upstream licence and full-file parity, third-party notices admission, tool host installation, plugin execution, authentication |
| P5-GATE-REPORTING | same | Read-only worked-hours status that never treats arbitrary non-`unassigned` text as activation; nested notification action detection with zero-action `UNKNOWN`, hidden-state and enabled-send rejection; empty-field-matrix Trove/Graph collectors remain HELD | Owner/natively authenticated policy, actual email-send prevention, native workflow enforcement, collector permissions |
| P5-VERTICALS | `tools/p5_gold_assurance.py` | Strict month, coded field, finite nonnegative Decimal, duplicate-grain and ratio checks; null unknown/zero equipment denominator; consumer minimum-cell floor 5, exact suppressed-null and unknown-field rejection; no release authority | Trusted available-hours provenance, native deployment, actual privacy re-identification/differencing test, release or accreditation assertion |

Neither reference module enforces real-world decisions or grants a positive admission outcome. All successful source checks return `HELD` (or `UNKNOWN` on empty coverage); unsafe data, forged approval, partial evidence, disclosive counts or activation claims are rejected. P5 source rights and owner sign-off are separate prerequisites.

### Fresh negative findings in the archived source (not imported)

1. **P5-S01: unsafe status inference.** Historical `portfolio-scripts/gate_status.py` treats an `ownerPolicyStatus` string *not beginning* with `unassigned` as `ACTIVE`. A missing or otherwise malformed status must not qualify. Existing PR313 owns any corrective change; this producer does **not** edit its reporter or create an enforcement layer.
2. **P5-S02: notification-source reporting is not native protection.** A declared `disabled-until-approved` action is a source state. It is not permission proof or proof the deployed connector cannot send. Recursive steps and the no-notification case require negative tests; no email send occurs here.
3. **P5-S03: suppressed-count schema contradiction.** The archived `consumer_engagement_gold.v1.json` requires `complaintCount` with type `integer`, but the archived synthetic fixtures and stated rules require **null** when `suppressed=true`. This is a genuine schema/fixture contradiction requiring a receiving schema-owner decision, not a licence to treat null or small counts as published. The new `detect_consumer_schema_conflicts` raises an explicit warning on this pairing.
4. **P5-S04: no available-hours source qualification.** Equipment fixture ratios are mathematically consistent, including rounded 389/550 = 0.707, but no authenticated denominator source is admitted. Unknown/zero denominator gives `utilisationRatio=null`, never zero. This is not validated actual utilisation.
5. **P5-S05: longitudinal privacy remains unresolved.** The archived four synthetic consumer rows pass shape/within-row checks but combined-period differencing is not qualified. No user-level, narrative, exact-date or free-text input is accepted, and `audit_consumer_gold` never grants publication.
6. **P5-S06: Trove and MS Graph are design-only.** Original admissions describe empty-by-design field-utilisation matrices and no collector. Their optionality and privacy/rights controls cannot be activated from the design manifest alone.

### Executed evidence and limitations

Test-first RED: both P5 modules were initially absent, causing test discovery/import failure before implementation. After source implementation, a second RED pass found a **colluding duplicate path across two P5 packets** and an unfinished optional-collector status check, while the synthetic vertical reference found additional malformed fields. These are now rejected by maintained negative tests. Full P5 suite: **71 passed, zero skipped**. Local combined P2/P3/P4/P5 test tree: **167 passed, zero skipped**, after copying the already published self-authored sources into an isolated temporary workspace. Both runs use **Python 3.13.5** and pass `compileall`; this does **not** satisfy the CareOps pinned **3.15.1**, source-security, entire repository or native execution gates.

On the private supplied ZIP, the standalone P5 functions observed seven of seven tooling source SHA-256 values matching the P1 pins; two optional providers held; equipment fixture 3 rows HELD; consumer fixture 4 rows HELD; suppressed-count conflict detected; worked-hours HELD; and the archived Catalogue/Metrics notification actions each HELD without sending. These are **private, read-only local inspection results**, not source admission or current public/hosted CI. No original source bodies are included in the PR.

At the last P2–P4 hosted check snapshots, GitHub reports failed checks with **zero job steps executed**. A fresh P5 exact-head check is separately required; do not transfer those statuses or PR334's earlier passes. The host's runner refusal/cause has not been established. Never weaken, waive or skip the six required contexts to compensate for unavailable jobs.

## Specific receiving-owner decisions and next bounded work

**PR314 — optional tooling.** Decide which of the seven P5 files and separately labelled 20 P0 tooling matches are needed. Independently verify upstream copyright/MIT notices, exact file parity and supported host/marketplace behaviour. No automatic installation, code execution or external marketplace trust is authorised. Keep original rights evidence and safe optional defaults.

**PR313 — gate reporting.** Decide whether to incorporate the fail-closed *reporting* semantics and synthetic negative tests into its existing `engineering_frontier.py`/harness route. Specifically replace the false `ownerPolicyStatus != unassigned => ACTIVE` inference, reject zero-action `all([])` success and verify every notification path without claiming native enforcement. Source status cannot authorise a send; user approval is needed for the actual recipients/message/attachments and native controls require a separate test.

**N09 vertical owner — nomination required.** Suite coordinator must nominate business/product and data-governance owners for equipment assets and consumer engagement, with RIMS, Incidents, Costing and PPG consultation limited to their existing source authority. Resolve integer-or-null suppressed-count schema, authoritative denominator/provenance, bronze/silver collection rights and adjudication, minimum-cell/differencing prevention and controlled access. Require current source tests and independent review before any gold-layer admission or optional provider.

**P2–P4 remain incomplete:** PR304/305 must adopt an authoritative versioned `DatasetKind` contract; P3 Metrics owner/denominators and eight consumers are unresolved in issue #343; P4 fatigue/worked-hours source/policy/privacy nomination is open in issue #345; legacy MJP 96-path reviews and MJP-002/MJP-005 rights remain with existing owner. This P5 increment is **not** their completion. The accepted P1 comparison and all 191 original import holds are preserved.

### Integration requirements

This PR changes only files under the existing recovery track, plus explicit source inventory and ignore entries. No maintained Catalogue, Metrics, Fatigue, MJP, PPG, RIMS, Costing, Clinical Hub or shared security file is modified. Review exact head and new file blobs independently, execute full P5 tests and required compiler checks under repository-local Python 3.15.1, verify the six required hosted checks, obtain named owner acceptances and current receiving-main readback before any integration claim. No native deployment, procurement, research, employee monitoring, accreditation or operational release is inferred.
