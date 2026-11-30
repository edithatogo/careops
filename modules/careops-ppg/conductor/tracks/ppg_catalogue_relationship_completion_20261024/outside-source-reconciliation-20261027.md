# CR-03 outside-source identities — 27 October 2026

Both retained outside-source identities were reconciled locally against the985-row
active source snapshot and the retained QH snapshot observed27October2026 at
11:58:59.866UTC. Neither catalogue item is mapped to an active source row and
neither exact source identifier occurs in that snapshot. Neither has a retained
qualified original or explicit replacement linkage. Absence is not retirement,
duplication, a clinical decision or permission to delete/merge.

The retained QH snapshot records both identities as SourceMembership=Retained
outside source snapshot, SourceCount=0, AssessmentState=Needs evidence,
AssessmentComplete=false and CurrentAuthorityVerified=false. Their catalogue
identities and assessment memberships agree. These are dated retained observations,
not fresh native readback.

A fresh exact-list read through the pinned same-client CLI failed during cache
persistence verification before any HTTP request: CachePersistenceError. No
cache reset/copy, alternate client, interaction, native request, mutation or retry
was performed. The preceding edition lane's capture-library401 was not retried.
The cache failure is distinct from a target authorisation denial. No fresh native
state or current effects qualification is claimed.

## Recommendation and decisions

The correct system behaviour is to retain both stable identities and their
outside-source evidence state. Close the software investigation; keep the factual
source-membership gaps explicit. No software defect or supported identity
correction was established. An operational deferral is a scope decision, not a
false complete assessment, deletion, retirement or verified-current assertion.

| Option | Rationale / tradeoff | Contingency |
| --- | --- | --- |
| Retain outside-source identities and defer operational membership resolution — recommended | Preserves history and accurately separates987 tracked identities from985 active source rows; these two remain excluded from active-source review and included in unresolved-gap accounting | Reopen individually when a corrected authoritative source snapshot or explicit membership decision becomes available |
| Restore active membership from authoritative source evidence | Appropriate if omission is confirmed; retains original identity but requires an evidenced source-row mapping and native effects/readback qualification | Do not create a new source/native record without the user's separate approval; leave held if the evidence, access or safe writer is unavailable |
| Retire or merge with a replacement | Only appropriate with explicit evidence identifying retirement or the replacement; may simplify operational scope but changes meaning and lineage | Preserve original identities/history and require the exact case decision; absence/title similarity alone cannot justify this option |

Private `.local/cr03-outside-source-resolution-20261027/decision-pack.md` names
both cases; adjacent JSON retains exact identities, source identifiers, dated
native states and evidence pins. Local assertions passed on Python3.15.1 for both
cases. No new runtime tests were needed because no executable implementation
changed. No blanket retirement or source-register correction is proposed.

## Closeout boundaries

Software investigation complete; factual source-membership resolution remains
open for two identities. No case was marked assessment-complete, deferred or
retired natively. CR-03's substantive resolution checkbox remains open and other
reviewer counts/checkpoints/global metadata are unchanged. UpdatingQH remains
unqualified until supported same-client startup and exact preimages/effects checks
succeed; no mutation is justified simply to restate the retained evidence hold.

Existing files, stable identities and bindings preserved. No native/cloud objects,
communications, acquisition, real meetings, Premium, Copilot, flow operations or
denied retries. F06/F08 untouched; their Stopped state was not re-read here.
