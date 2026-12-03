# Review Report: AC-17–18 Stroke Clinical Care Standard

> **AC-17 scope correction, 29 October:** item-level lineage and the API route are not prerequisites for the bounded retained-source comparison. Record unresolved lineage as a limitation and verify remaining comparison work before completion. AC-18 native gates and the source-completeness limitation remain separate. See the [current plan](../conductor/tracks/ppg_accreditation_evidence_20261024/plan.md).

> Historical technical evidence: observations, test results, permissions and task-state language below refer to their dated checkpoints. Later owner-only technical results supersede earlier partial-status statements; current delivery status is recorded in the [accreditation plan](../conductor/tracks/ppg_accreditation_evidence_20261024/plan.md). Other-person testing belongs to the roadmap. These records do not establish current clinical authority or production acceptance. Exact original text and operational bindings are preserved in owner-local evidence.

## Summary

Pinned-source preflight is strengthened and passes the retained captures; AC-17/18 remain partial and native population remains ineligible.

## Verification Checks

- [x] **Plan Compliance**: Partial — eight prepared quality statements and 25 current indicator captures verified; item lineage, assigned catalogue bindings and acceptance prerequisites remain unresolved.
- [x] **Style Compliance**: Pass — existing Python 3.15.1 route, source fields and private captures reused; no new runtime, service or premium dependency.
- [x] **New Tests**: Yes — wrong embedded item identity/type with matching receipt hash, strict source-order types, wrong statement codes and malformed rows/receipts.
- [x] **Test Coverage**: Partial — exact affected preflight; no claim of native save/replay, complete normative source audit or representation equivalence.
- [x] **Test Results**: Passed — 19 focused tests; actual retained-source preflight and scoped diff checks passed.

## Findings

### Medium — URL and checksum did not bind the embedded METEOR item identity (fixed)

The preflight previously checked the receipt URL, byte hash and concise publisher assertions but did not compare the captured item's own identifier/type. It now requires exactly one `content-itemId-value` equal to the selected METEOR ID and `content-itemType-value=Indicator`. Handoff assertion evidence retains those field locators and normalized hashes. A matching receipt hash cannot substitute for the wrong embedded item identity. Definition prose remains hash-only and is not copied.

### Medium — permissive source-order and statement-code checks (fixed)

Boolean/float values could compare equal to integer source order, and quality-statement publisher codes only needed to be strings. Orders now require actual integers and the eight statement codes must match their source-ordered identities. Malformed source rows/receipts fail as contract errors. Existing keys, edition assertions, capture identities and earlier versions remain unchanged.

## Source execution

Re-ran the maintained CLI against `config/accreditation-stroke-source-ledger-v1.json` and the retained `OWNER_LOCAL_EVIDENCE` bytes. It verified 25 indicator byte captures, each embedded item ID/type and publisher assertions, exact current-set membership, and eight quality-statement locators bound to separate PDF and DOCX captures. It did not rereview every normative source segment or claim full representation equivalence. Both source representations remain distinct; historical 2015/2019 editions and prior indicator identities are retained.

Private output: `OWNER_LOCAL_EVIDENCE`. Private verification: `OWNER_LOCAL_EVIDENCE`, SHA-256 `78fe40e10391d8173b57f97727c83b6d179500baf812f5fe7c9e942c4d8b73e1`. Tests and byte checks are local, with zero native writes, messages or permission changes.

## Remaining gates

- METEOR set-level supersession and recurring publisher codes do not establish item succession. The current/prior item crosswalk and revision sequence remain unresolved; source completeness stays false. The retained API/advanced-export route investigation remains applicable; no account registration, credential acquisition or external request was initiated by this increment.
- Catalogue-owned publication/edition/capture keys and exact destination assignment are not supplied. All prepared rows retain null native bindings, zero eligible records and no inferred quality-statement relationships. Do not reuse the May 2021 NSQHS capture as Stroke evidence or mint replacement native keys.
- AC-16 is partial. AC-17 remains candidate preparation and AC-18 native schema/population, pagination/navigation, replay, human-edit conflict and isolated recovery checks remain gated. Site-owner access does not settle the existing producer's catalogue ownership.
- Local practice/judgement and AC-19 portability acceptance remain separate. No service readiness, compliance, accreditation outcome or source completeness is inferred from these 33 prepared records.
