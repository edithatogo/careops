# Review Report: SharePoint connected case workspace and schema assurance

## Summary
The connected workspace implementation meets its current-account browser and schema scope, with one builder-input guard fixed; non-admin access is excluded from acceptance by user direction, while native restore/reapply remains outstanding, so full-track acceptance remains false.

## Verification Checks
- [x] **Plan Compliance**: Partial - current-account page, form, history, preservation and schema checks are evidenced; non-admin access is excluded from the acceptance scope, and native restore/reapply was not run.
- [x] **Style Compliance**: Pass - project conventions, Apache-2.0 source headers and scoped native-operation boundaries are followed.
- [x] **New Tests**: Yes - added missing-native-root refusal to the builder regression test.
- [x] **Test Coverage**: Partial - focused builder/schema tests cover the changed logic; native restore/reapply remains outside the evidence.
- [x] **Test Results**: Passed - six Python unittest cases and five Node tests passed; all four saved native contracts passed (72 fields, eight views, zero drift).

## Findings

### Medium — Require the native list root in every build snapshot — Fixed
- **File**: `tools/case-workspace/build.mjs` (line 16)
- **Context**: The builder previously compared the derived list path with `folder.ServerRelativeUrl` only when `folder` existed. A partial snapshot could therefore bypass the root check and reintroduce the encoded-path rendering defect.
- **Suggestion**:
```diff
- if(s.folder&&s.folder.ServerRelativeUrl!==listUrl)throw Error('NATIVE_LIST_ROOT_MISMATCH');
+ if(!s.folder?.ServerRelativeUrl||s.folder.ServerRelativeUrl!==listUrl)throw Error('NATIVE_LIST_ROOT_MISMATCH');
```
