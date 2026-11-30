# Review Report: T1 NSQHS selected-index and metadata follow-up

## Summary

The additive observation delivery passes its scoped technical checks; complete NSQHS corpus coverage and whole-track archive eligibility remain unproven. This is the implementing agent's Conductor review, not an independent reviewer or clinical acceptance.

## Verification Checks

- [x] **Plan Compliance**: Partial at track level; the bounded EC-01/03 observation-accounting, metadata provenance and isolated metadata save/recovery follow-up is implemented. No expansion of the accepted acquisition cohort.
- [x] **Style Compliance**: Pass against the minimal general guide. Small offline parser, established schema/transport, explicit evidence distinctions; real observations and native identities remain private.
- [x] **New Tests**: Yes; 16 fictional inventory/metadata tests, with no network or native mutations.
- [x] **Test Coverage**: Focused. Missing/duplicate/truncated/changed pages, interstitial/error headings, paging holds, every-anchor accounting, linked/unlinked separation, protected routes, AX heading formats, timezone and unknown edition/body-hash preservation. Whole publisher-universe coverage and tenant-wide notification absence are not asserted.
- [x] **Test Results**: Passed on qualified repo-local Python 3.15.1: 16 new tests plus 31 unchanged catalogue/coverage/reconciliation tests; 13 Node catalogue checks passed. The final two fixes reran the new module only, reusing unchanged checks.
- [x] **Native verification**: Existing qualified writer created 21 Collection observations per target; exact readback/replay, 879/884 prior-row preservation and 900-business-record graph comparison pass. Current totals 900 source/905 recovery. Same-operator native rendering/provenance-panel proof retained separately.
- [x] **Recovery boundary**: 55-member support package reconstructed locally with deterministic replay and overwrite refusal. Native metadata recovery is verified; supporting files were not uploaded to a native library. Prior N15 original-file recovery remains its dated separate proof.

## Findings and applied fixes

### Medium — a linked rescinded item could also be counted as unlinked

- **File**: `scripts/ppg_nsqhs_source_inventory.py`, lines 100–102.
- **Context**: A later publisher change adding a link to a rescinded list item would otherwise produce an anchor plus a falsely labelled unlinked observation.
- **Fix**: Skip linked list items in the unlinked-label pass; preserve their anchor observation. The linked-advisory regression passes. Reprocessing the actual retained indexes still yields exactly 315 anchors and nine genuinely unlinked labels; saved payloads are unaffected.

### Medium — accessibility headings/errors and timestamps need explicit treatment

- **File**: `scripts/ppg_nsqhs_source_inventory.py`, lines 122–166.
- **Context**: The retained browser evidence uses two H1 renderings. A generic HTTP-200 error/challenge is not resource metadata; an unzoned timestamp is insufficient field provenance.
- **Fix**: Recognise both observed H1 renderings, reject known error/challenge headings and require timezone-bearing snapshot times. Preserve null original HTTP/body fields. Both real 29-page reprocessing and focused fixtures pass; no inferred edition or counterfeit response hash is introduced.

### Medium — earlier reporting could imply nine missing Publication identities

- **Files**: Current delivery report and EC-10 subsequent-update section.
- **Context**: Fresh source assertions demonstrate that all nine unlinked labels already have metadata-only native Publications, with no required-capture flag or membership in the accepted 69-target cohort.
- **Fix**: Record the exact existing-identity reconciliation and prohibit duplicate creation or invented capture obligations. Preserve dated prior reports and unknown original/edition evidence.

### Open scope — do not archive from a complete selected-index snapshot

- **File**: `conductor/tracks/ppg_external_publication_catalogue_20261024/metadata.json`, `t1_index_observation_followup` and existing whole-track fields.
- **Context**: Three completely enumerated indexes do not prove every required NSQHS source or representation. The original track also commissions QH and Ahpra/Board delivery.
- **Disposition**: Full source-universe/archive flags remain false and the track remains registered/in progress. All 81 no-retrieval decisions, frozen manifests, 69 accepted representations, unsupported editions and reference decisions remain unchanged. No human/clinical participation is invented as a software gate.

No unresolved demonstrated code defect was found in this slice after the fixes. Remaining source-scope evidence and other-family delivery are explicitly open; they are not treated as passing acceptance. No premium connectors, Copilot, new authentication client, subscription, schedule, policy-content review or clinical decision was introduced.

[Delivery and private receipt inventory](../../../docs/external-catalogue-t1-index-closure-20261028.md).
