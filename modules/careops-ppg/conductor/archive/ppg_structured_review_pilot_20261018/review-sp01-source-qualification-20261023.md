# Review Report: SP-01/SP-01b — Source qualification

## Summary

The bounded source investigation, retained-integrity checks and archive review are complete; current-source qualification remains partial because the exact template-candidate lookup returned403 and controlled provenance is missing.

## Verification Checks

- [x] **Plan Compliance**: Partial — source bytes/recovery verified and observed identity lookup performed; current authority and intended template remain unqualified.
- [x] **Style Compliance**: Pass — existing CLI/read-only route, private source/evidence, repo-local Python3.15.1 and precise source-versus-acceptance distinctions.
- [x] **New Tests**: No production-code change; existing guard regressions and direct evidence checks used.
- [x] **Test Coverage**: Yes for this bounded increment — retention, source bytes/comments, interim/consolidated review, complete coverage, passage, simplification and change-impact guards.
- [x] **Test Results**: Passed — all31 focused tests; five PDFs match retained acquisition hashes, four metadata brackets agree and five source files recover byte-exactly from a new create-only ZIP plus manifest. All113 prior evidence files and initial dirty file hashes unchanged.

## Findings

### Medium — Stale renewal guidance no longer describes the observed target result — fixed

- **File**: `metadata.json`, `docs/sp01b-source-authority-20261023.md`.
- **Context**: Earlier resource-renewal/timeout notes could cause repeated acquisition attempts. The fresh lookup used the observed sourcedoc file identity and received403 without retaining the failing phase or a readable template artifact. The specific denial cause was not retained; it is not a broad permission or source-absence finding.
- **Applied fix**:
```diff
- Renew the existing resource session and retry the observed template identity.
+ Preserve exact-target HTTP403; stop that denied path. Resume only after relevant access conditions change or an independently supplied accessible controlled source becomes available.
```

### Medium — Integrity and recovery must not become current-authority acceptance — fixed

- **File**: `plan.md`, `task-audit-20261023.json`, `docs/sp01b-source-authority-20261023.md`.
- **Context**: Matching edition, future review date, identical bytes, a stable metadata bracket or a successful archive reconstruction cannot establish a controlled current source or the intended blank template. Both acquisition receipts must be read; the additional receipt contains the two control PDFs and the failed template candidate. The third procedure copy lacks closing metadata and must not be counted as stable.
- **Applied fix**: Revalidated all five byte hashes and exactly four successful brackets; retained the unsuccessful candidate and unmatched closing read. Explicitly kept SP-01/SP-01b open/partial, currentAuthorityVerified false and full acceptance false. No source baseline or proposed content was repinned.

### Low — Archive and completion scopes need distinct dispositions — fixed

- **File**: `index.md`, `metadata.json`, `conductor/remaining-tracks-20261021.md`.
- **Context**: The track was already archived and absent from the active registry. Recreating/moving it or marking every source task complete would hide real unmet requirements.
- **Applied fix**: Reaffirmed the existing user-requested archive, added this review and self-contained handoff, and retained partial/blocked source qualification. SP-07b and deferred OA-02/OA-07 are unchanged; historical reviews and dated evidence retain their scope.

### Medium — Reused reader discarded the failing phase — fixed in reporting

- **File**: `docs/sp01b-source-authority-20261023.md`, private current diagnostic.
- **Context**: The reused reader saves status/error after failure but does not retain before/content/after phase progress. No output file alone cannot establish which request failed or exclude an unretained intermediate response.
- **Applied fix**: Report only the actual403 and absence of a successfully retained readable template; mark the failing phase unknown. Do not invent retrospective traces or repeat a denied request. Any future run after relevant conditions change needs fresh exclusive evidence and phase recording before transport.

## Disposition

All review findings above are fixed. No further safe acquisition of the denied target is available in this scope. Remaining evidence is an accessible current controlled-source provenance chain and the readable intended current template/version; this is a source input/access gate, not a new approval ceremony. No native write, notification, clinical decision, third-party message, permission change, new login/consent, template regeneration or public push was performed. The historical manual/Word/web pilot remains archived and usable within its existing limits. Full track acceptance is false.
