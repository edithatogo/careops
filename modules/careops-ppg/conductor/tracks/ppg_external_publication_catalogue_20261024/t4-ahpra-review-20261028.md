# Review Report: T4-A Ahpra and Medical Board metadata

## Summary

The bounded source-origin, directory and Medical Board index-observation delivery is qualified; complete T4 publication/issuer/adoption/reference and acquisition acceptance remain open. This is the implementing agent's Conductor review, not independent or clinical acceptance.

## Verification Checks

- [x] **Plan Compliance**: Partial for T4/full track. Both Ahpra Board lists and all 71 Medical index rows are accounted, with 77 native metadata Collections. Other Board/profession selections remain held; no scope reduction or whole-family completion inferred.
- [x] **Style Compliance**: Pass against the minimal general guide: exact origins, existing source helpers/native owner, small offline module, explicit provenance/unknowns and private operational evidence. No new generic framework, client or licence dependency.
- [x] **New Tests**: Seventeen fictional parser/refresh checks plus source-origin/query-preservation regressions. No real source, native write or email from tests.
- [x] **Test Coverage**: Visible source/list boundaries; known current/retired sections; source hashes/headings/timezones; header spans; multiple offers/query preservation; shared exception text; Board-host versus issuer/adoption separation; failed/older/missing/malformed polls; duplicate multiplicity and no accepted-state changes.
- [x] **Test Results**: 40 focused Python/15 Node checks pass. Isolated selected tracked source/tests also pass (21 Python/two Node) without untracked catalogue callers. Actual repo-local Python 3.15.1 and the existing dependency profile are verified. No full-suite/CI/release claim.
- [x] **Native Verification**: 77 real Collections per target; all prior 1156/1162 rows preserved; zero-create replay; source 1233 business/recovery 1239 total, with five prior fictional fixtures and one prior control separate. Full 1233-business-record graph matches.
- [x] **Presentation and Recovery**: Four source-only browser cases pass, including actual Ahpra/Medical source hosts and Unknown/Proposed/no-capture states. Thirty support payload files plus a manifest reconstruct locally and replay deterministically. No original/supporting native file upload or new T4 conditional mutation claimed.

## Findings and applied fixes

### Medium — duplicate content IDs could select a hidden help widget

- **Files**: Qualified private source captures and `scripts/ppg_ahpra_board_metadata.py`, `snapshot`.
- **Context**: Initial first-ID lookup captured a hidden help widget instead of the visible article. Adoption footnotes were missing even though table extraction found the visible rows. A separate broad anchor lookup also included an unrelated help link.
- **Fix**: Select the unique visible source body and the one visible Board list, not the first duplicate ID. Recapture corrected inputs and save only prepared-v2. Retain incomplete drafts without treating them as qualified inputs. Parser fixtures reject missing/duplicate source-boundary proof; all 71 rows and three adoption footnotes are now retained. No native record was saved from the drafts.

### Medium — wrapper-based heading lookup lost table section provenance

- **Files**: Private DOM collector and `medical_table_inventory`.
- **Context**: Looking only at a table's previous siblings produced null section labels through layout wrappers, risking lost historical/current context.
- **Fix**: Traverse visible headings and tables in document order and require every known table section, including Retired versions. All seven sections from each Medical index reconcile. Dates and retired headings remain publisher literals, not accepted edition/withdrawal lineage.

### Medium — path-only matching would collapse distinct document offers

- **Files**: `scripts/ppg_external_source_urls.py`, `tools/external-catalogue/source-urls.mjs`, `medical_table_inventory`, and focused tests.
- **Context**: Eighty-eight endpoint offers use 86 distinct full URLs, many sharing the default.aspx path. Stripping opaque queries or treating each row as one publication would merge unrelated offers or miscount required captures.
- **Fix**: Preserve exact full queries/raw hrefs and all duplicate/blank offer observations. No query identifier is promoted into a Publication/Edition key. Distinguish row count, link count, full-URL count and unknown document/acquisition denominators. Query-only changes produce review leads, not canonical rewrites.

### Medium — issuer/adoption and date/edition semantics must stay separate

- **Files**: Frozen corrected cohort, native Collection data and current delivery report.
- **Context**: Shared-standard text contains exceptions; Medical index footnotes describe adoption by other Boards. Hosting, Board context and literal approval/effect/document dates do not establish every item issuer, exact edition or version-specific adoption relationship.
- **Fix**: Retain exact publisher claim evidence, exceptions, header spans and raw date text, with no accepted adoption edges or duplicate canonical publications. Use null issuer/publication/edition identities and metadata-only Proposed/Unknown rows; explain the specific edition uncertainty in the report. No original inspected or clinical applicability inferred.

### Low — malformed observation times need an explicit held path

- **File**: `snapshot` and `reconcile_medical_tables`.
- **Context**: A non-string time could escape as an attribute error rather than the intended invalid-observation result.
- **Fix**: Require a timestamp string before ISO/timezone validation. The regression proves a null timestamp holds the baseline and emits no native change.

### Open scope — do not archive from a completed source-observation example

- **Files**: Plan/checklist, metadata `t4_ahpra_board_metadata`, current delivery gate matrix.
- **Context**: Other relevant Board/profession collection membership, qualified publication/issuer identity, local occurrence denominator, version-specific adoption and acquisition rights/representations are not complete.
- **Disposition**: Full T4 metadata/acquisition and archive flags remain false. Preserve the 81 no-retrieval decisions and all earlier T1/T2/T3 data. No expert panel, other-user access test or invented permission gate is introduced. Unknown editions alone are supported states; other acquisition requirements still need evidence.

No unresolved demonstrated implementation defect remains in this bounded slice after fixes. Remaining scope/evidence gates are not tests declared passed. [Delivery and exact next executable work](../../../docs/external-catalogue-t4-ahpra-boards-20261028.md).
