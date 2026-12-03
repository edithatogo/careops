# Review Report: AC-08 PMAQ portability

This is a dated 28 October technical review; later owner-track evidence may supersede its state and no current operational acceptance is inferred.

## Summary

Repeatable capture-integrity preparation is implemented and reviewed; PMAQ normative fixtures and native portability remain unqualified.

## Verification Checks

- [x] **Plan Compliance**: Partial — source-role/byte integrity checked; AC-19 acceptance, source authority and sourced hierarchy/vocabulary remain incomplete.
- [x] **Style Compliance**: Pass — existing Python 3.15.1, safe capture-path and private create-only output helpers reused; no dependency/service/premium feature.
- [x] **New Tests**: Yes — five focused PMAQ preflight tests with refusal subcases.
- [x] **Test Coverage**: Partial — byte accounting, source-role boundary, conflicts and unsafe inputs; no native workflow or publisher approval proof.
- [x] **Test Results**: Passed — 24 tests across PMAQ and reused indicator preflight; actual 22-capture CLI execution passed.

## Findings and fixes

### Medium — capture success could be mistaken for normative eligibility (addressed)

Added `scripts/ppg_accreditation_pmaq_preflight.py` to verify every manifest capture's safe regular-file path, source role, exact bytes/hash and successful receipt. It accounts separately for framework standards/requirements/training, external PGY1 registration, local policy, guidance/forms/processes and the conflicted local standard. Every record remains `normativeUseQualified=false`; output also keeps approval/currentness, source completeness, normative fixture and native population qualification false. Relabelled/unknown roles, changed/missing bytes, duplicate file identities, traversal/symlinks and malformed local manifests are refused.

The conflicted PMAQ standard must retain the current-index status, embedded approval assertion and conflict disposition together. Neither QH hosting nor an embedded approval block resolves the later index conflict. This preflight checks recorded assertions and bytes, not a fresh publisher currentness decision; it makes no source-eligibility selection by itself.

### Low — stale capture denominator (fixed)

The source inventory checklist said 21 files while its retained manifest contains 22. The checklist now uses 22; the byte-verified preflight accounts for all 22 records across 17 distinct roles. This is the captured cohort denominator, not proof that every required PMAQ artifact has been acquired.

## Reproduce and evidence

Run `.venv/bin/python -m scripts.ppg_accreditation_pmaq_preflight --manifest <retained-manifest.json> --capture-root <capture-directory> --output <new-private-output.json>`. Output is create-only with mode 0600. No network or native calls are made.

Private output: `.local/ac08-pmaq-preflight-review-20261028.json`. Private receipt: `.local/ac08-pmaq-review-20261028-r1/verification-receipt.json`, SHA-256 `a2d9f12f6f3c700e518d38e7bbe0d1788a6d9827886256a4c8b7a2b91f4d7452`. Existing source bytes, editions, approval assertions and history were not replaced. No native writes, external messages or permission changes occurred.

## Remaining gates and onboarding checklist

1. Complete AC-19 acceptance; its local fictional second example is not native portability acceptance.
2. Reconcile each retained source's edition/approval/currentness, remaining application/term/change/conditions artifacts, and the PMAQ standard's conflicting status through authoritative evidence.
3. Independently enumerate the sourced PGY1 program/term hierarchy and original ratings/conditions vocabulary. Keep AMC publisher, MBA approving/registration authority and PMAQ accreditor distinct; do not turn process guides into criteria or infer provider accreditation from PMAQ authority status.
4. Then build the bounded non-personal fixture with provider/program, term/site and training-year identities; PGY2 stays deferred. Reuse fictional evidence across distinct NSQHS/PMAQ mappings and independent judgements, without transferred acceptance.
5. Prove export/reimport, evidence-version change, access and recovery under the existing contracts, then qualify assigned native targets/writer and read back exact records/replay. Preserve current permissions, human edits and earlier versions.

The full fixture remains sequenced after AC-19 and source qualification. No real trainee, provider, assessor, program approval, accreditation decision, rating or condition was invented. AC-08 stays partial; live PMAQ rollout is not authorized by this preparation.
