# Review Report: Clinical registries — Phase 1 confirm bindings

## Summary

The read-only binding decision is supported by live metadata, with fixes applied; Phase 1 remains partial because catalogue write qualification and source admission are unresolved.

## Verification Checks

- [x] **Plan Compliance**: Partial — seven live list schemas, inventory fit, ownership and write-hold diagnosis completed; no claim that remaining native write or integrator tasks passed.
- [x] **Style Compliance**: Pass — facts/proposals/unknowns and dated versus current evidence remain distinct; private native IDs stay outside committed source.
- [x] **New Tests**: No application tests; no application code changed. A bounded existing CLI guard check was executed without native access.
- [x] **Test Coverage**: Appropriate to metadata/document scope — 76 non-audit field bindings across seven lists, selected constraints, 193 inventory indices and exact private/local references. No full permissions or native mutation test claimed.
- [x] **Test Results**: Passed — binding uniqueness/references, documented field assumptions, guard refusal before auth/journal, local links/status checks and normal commit hook. Unqualified writes remain blocked, not passed.

## Findings and applied fixes

### High — Installation copies can be mistaken for operational originals

- **File**: `phase1-bindings.md`, target selection.
- **Context**: Both original and Product install resources exist at the same site. Selecting by an approximate title/site would risk writing to the wrong dataset.
- **Fix applied**: Exact original list IDs and URLs are pinned privately, with explicit exclusion of suffixed installation/recovery targets. No target was changed.

### Medium — Retained proposed schema understated current native capability

- **File**: `phase1-bindings.md`, requirement/evidence bindings.
- **Context**: Source-only historical gaps could prompt needless schema additions or wrong internal field names.
- **Fix applied**: Bind actual RequirementNodeKind/PublisherCode/source fields, optional RequirementCode, scoped mapping/context fields and encoded evidence hash internal name. Preserve older source as history; no schema migration performed.

### High — Read success must not be reported as a qualified write route

- **File**: `plan.md`, `metadata.json`, `phase1-bindings.md`.
- **Context**: Native UI read access does not clear the explicit catalogue mutation hold or transfer the active integrator's scope.
- **Fix applied**: Keep Phase 1 partial, the write-qualification task unchecked and source admission pending. Record the exact pre-auth CLI guard result, with no bypass or synthetic native mutation.

## Disposition

No remaining blocking defect in this read-only report. Actual execution blockers remain explicitly open. This is self-review by the implementing agent, not independent human/native acceptance. No application suite was run because only documentation and private metadata receipts changed; project workflow requires proportional document/guard/readback checks instead. No archive/cleanup of the unfinished parent track is appropriate.

## Follow-up review — canonical source packet

Reviewed the exact four-file canonical packet `684d6b2` against merged CareOps base `88d44daa`. Existing inventory entries are preserved with one new source path; three portable Conductor files contain no tenant/account/list bindings, source-derived requirement records or private workbench history. Indexed portable-content checks, changed-file links, scoped diff checks and normal commit guards passed. No application code changed; unchanged local test evidence is reused.

Fix applied: replaced premature admission wording with proposed admission. The integrator's clarification removes PR 276 as a preparation dependency; its actual merge supplies the final CI base. The PPG owner's recorded retention of catalogue/auth ownership closes the ownership question but leaves native execution with that owner. A local source commit, incomplete scanner environment and sent handoff are not protected source admission or catalogue write proof. Parent Phase 1 remains partial until those results exist.

## CI repair review and fixes

PR 278 exposed an actual artifact-storage quota failure after its package and extraction checks passed. The integrator delegated a bounded workflow repair, frozen at `1b64c45`. Parsed comparison preserves the existing build/test/inventory programs, unaffected jobs and exact formal signer/source checks. New main-only permissions are explained; PR jobs retain contents-read. Formal signing is explicitly requested, main-only and default Off; private candidate byte verification cannot satisfy it.

Actionlint, pedantic offline zizmor, nine actual-program positive/corruption scenarios, three inventory tests, two real packaging tests and normal commit guards passed. Fixes applied: documented write/signing permission purposes; checked all four original candidate asset IDs/digests and the assembler sidecar versus the archive/manifest; restricted formal retention to signature files to avoid a duplicate byte-evidence upload. Existing signature oracles remain intact, and no quota deletion or bypass was introduced. New hosted-head and main candidate outcomes remain distinct from these local checks and from native catalogue qualification.

Hosted follow-up caught an implementing-agent indentation mistake in the two summary blocks, outside the initially exercised verifier programs. Fixed in `6c3b9f0`; added execution of the actual summary and compilation of all 14 embedded Python blocks. Ten scenarios now pass, together with both workflow linters. The initial hosted failure is retained, and corrected-head hosted acceptance remains pending. This closes the local review gap without misreporting catalogue or main-runtime qualification.

Privacy follow-up: normal publication was refused on 49 findings bound to the new workflow object. Read-only current-scanner diagnosis mapped all 49 to exact unchanged prior-approved technical spans; the packet was returned to the existing guard owner without changing policy, reviews or the scanner. The refusal remains effective until that owner reviews/readmits the exact new object. A diagnostic packet is not a successful push or source admission.

## Corrective source admission review

The PPG owner's independent review found two real defects in the first private-candidate implementation: missing trusted original-build hash binding and failed partial-evidence reconciliation. Both were fixed in `b1847ee`, including a final runtime-path correction. Thirteen candidate tests and the trusted-output wiring regression pass. Focused Bandit had no medium/high findings; all 251 pinned OpenGrep rules on three affected files passed without parser errors or findings. The integrator independently reviewed all 83 exact technical source detections, preserved 6,530 prior entries and unchanged scanner/policy/model/registrations, then published normally as `08c0ad12`.

GitHub freshly confirms PR 278 protected-merged at `bab06fb68ddba82231e31a702db957ad49b26a4a`. The integrator reports all required checked-head hosted checks passed and no open review conversations. Canonical source admission is now complete. Main-only package delivery is still under integrator verification and is not inferred from PR checks. Catalogue qualification, source registration and registry implementation remain separate and incomplete.

The human reports successful Microsoft sign-in followed by browser close/redirect. The PPG owner's existing callback had not returned; that owner is reconciling its exact listener/session instead of starting a replacement login. No native mutation or permission proof is inferred from the human completion signal.

## Guard-parity review fix after storage recovery

Confirmed storage recovery and reused prior terminal admission/main receipts. Actual canonical/private source comparison found a material safety discrepancy: canonical `native.mjs` permitted POST/PATCH and mutation CLI modes even though the private adapter retained GET-only and pre-authentication mutation holds. Copying the complete private file would discard independent canonical official-host behavior and import unrelated private evolution.

Applied only the CLI and transport holds, with current operator documentation, in isolated source commit `fafae9d`. Thirteen affected catalogue tests pass, including a real spawned CLI test for all four mutation modes, zero outputs/journals, and a request boundary test proving rejected methods never reach the SDK. Existing fixture persistence/recovery/official-host cases still pass. Ordinary commit guards and diff checks passed. Independent source review/admission is requested from the integrator; this local fix does not qualify any native write.

Corrected stale index wording that still called PR 278 admission pending. Removed obsolete current ENOSPC status from metadata while preserving historical failure evidence. Native execution remains under the original owner's scope; an ambiguity in the owner's latest wording was explicitly queried rather than treated as a lease transfer. Phase 1 is still partial.

## Independent qualification-design review

The integrator reviewed the bounded design against the actual private records/native contracts. Applied its concrete correction: Publication requires ReferringDocumentUID=null and equality of every identity/display/source-status/role endpoint projection with exact retained RecordJSON bytes. The design now explicitly preserves the owner projection instead of substituting canonical or historical fixture fields. Final design SHA-256: `0ae46336099ff11c4a6064d3370f9c51afb7ed3ff1e39ec47cf125187ac957ed`. User decision remains Keep qualification with the PPG owner. This lane performed zero native calls.

Guard-parity source fix `fafae9d` independently passed review and all 13 affected tests. Normal guarded publication, with 35 exact technical detections reviewed and scanner/policy/model/registrations preserved, produced PR 280 at `3285c45`; hosted checks and protected admission are pending under the integrator. These statuses do not close native qualification.

## Guard-parity protected admission

The integrator reports PR 280 protected-merged at `292997500b9a0533ff9e08c3266fa41b81eb6f92` after all checked-head gates passed on `3c8af378`. The admitted change includes frozen `fafae9d`, 35 exact technical privacy reviews, two reviewed unchanged static XML SAST bindings and 76 exact unchanged review-file privacy span renewals. Scanner/policy/model/registrations and normal guards were preserved. Thirteen focused catalogue tests and hosted suites passed. Main readback remains with the integrator.

The final qualification design SHA-256 `0ae46336099ff11c4a6064d3370f9c51afb7ed3ff1e39ec47cf125187ac957ed` was independently reviewed and handed to the retained native owner. No catalogue execution or operation-refusal receipt has been supplied. Source guard admission is complete; native qualification and Phase 1 completion remain unperformed. No additional owner request or native call was made by this lane.

## Terminal main reconciliation

The integrator terminal receipt verifies all six required and all applicable main checks at `29299750`; PPG package run [42168998049](https://github.com/edithatogo/careops/actions/runs/42168998049) succeeded. Independent download verified native asset digests and all 808 archive files. Source writer scope is released. Retained private receipt: `.local/clinical-registries-20261106/bindings/guard-admission-terminal.json`, SHA-256 `3ec6d181a7430d04b07ce98915aeaf3b0fd80ccdd32e64b14faa8bf37b3af79d`.

Source correction and main delivery are complete. The receipt explicitly leaves native permission/effects/capability/journal/readback/replay unaccepted and records zero reviewer native/authentication operations. The user-retained native owner has not returned an execution or refusal receipt. Phase 1 remains partial; no further owner request or native call was made for this reconciliation.
