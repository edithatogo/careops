# AC-14 retained-receipt reconciliation — 29 October 2026

Completed the bounded local reconciliation using the existing helper on Python
3.15.1. The input observation is 29 October 2026 at 00:38:14.942 UTC
(10:38:14.942 Australia/Brisbane); generation occurred locally on 29 October.
No authentication, native read/write or static native page refresh occurred.

| Measure | Reconciled result |
|---|---|
| Missing evidence candidates | 0/0; no explicitly applicable requirements |
| Stale evidence mappings | 2/2 evaluable mappings; three have unknown currency |
| Pending mapped requirements | 4/4 distinct requirements |
| Unknown applicability | 4/4 selected requirements |
| Overdue actions | Unavailable: complete action universe not qualified |
| Outstanding external conditions | Unavailable: complete source-backed condition universe not qualified |

Five mapping rows are retained, including the extra improvement fixture. Counts
use distinct requirement keys, so five rows do not imply five requirements.
The fixture remains excluded from the currency denominator as unknown; it was
not removed to reproduce the older four-row result. The two unavailable measures
must not inherit historical 0/0 values from a different receipt scope.

Private output: `.local/ac14-single-agent-20261029/snapshot.json` and `snapshot.md`.
Input: the retained currency-terminal refresh r2 receipt in the existing private
AC14/AC15 review directory. Input SHA-256: `069e0ca076553c5d3ebfd9264fba3a0b23d683acbf978ba77b8ccce18ac00783`.
Snapshot JSON SHA-256: `fcbc1c2a57da685037348b7757b760e525f7eb64e1e1961eaa7762cd04d3f164`.

Verification: existing helper accepted identity, scope, exact source keys,
terminal query pages and mapping/version joins; ten focused reconciliation tests
passed. Sequential retained reads are not an atomic or current native snapshot.
No readiness, clinical acceptance or source currency beyond retained assertions
is inferred. The enclosing track remains archived unfinished. This completes
only the requested local reconciliation; native presentation remains separate.
