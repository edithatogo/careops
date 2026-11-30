# Grants.gov committed opportunity metadata — 7 November 2026

The declared public query `clinical research`, restricted to posted/forecasted
opportunities, returned 1,192 unique IDs across12 complete pages.
Every returned ID has a complete exact-ID detail response retained. This is the
API's lexical discovery slice, not an exhaustive health-research catalogue or a
claim of relevance/eligibility for every result.

The accepted PA-25-301 detail is reused with its original23October source date
and verified original manifest hash. Its later revision/freshness is not inferred
from search membership. The other1,191 detail responses were acquired;
no field selection or pre-retention subject filtering was applied. Search totals,
contiguous paging, unique IDs and exact opportunity numbers reconcile. Unknown
fields, eligibility text, original descriptions, document links and full response
objects remain available for source-specific silver work. Linked attachments and
application-package binary content are outside this metadata generation.

The existing create-only SharePoint raw archive route stored four objects with
exact native byte readback. Isolated full restoration verifies all
2415 original files. Existing last-good archives are preserved.
No application, eligibility decision, canonical admission, model/report change,
email or schedule followed from this source capture.

Private resume: `private/ops/grantsgov-bronze-20261107/final-acceptance.json`.
The source/native packet is in the standard Git execution worktree
`<workspace>/GitHub/RIMS/grantsgov-bronze-execution-20261107`, under that
private resume path. Existing authentication bindings remain with the original
coordinator. It retains search-request.json, retained-input.json, generation-resume/manifest.json
and every raw search/detail, local-restore.json, exact archive binding/plan and
archive-native-01/acceptance.json. Reuse these committed records and original dates;
do not recrawl them to reconstruct typed fields. Raw service-returned tokens and
native identifiers remain private. No new login/client or permission was needed. Local ENOSPC interrupted the first
capture. The prior process was confirmed terminal, all retained raw files were
validated, and only missing IDs were acquired in a new generation. Original
response headers for recovered files were unavailable; this is explicit in the
recovery provenance, not reconstructed. Durable per-response metadata receipts
now preserve the new capture path against that failure. Existing archives and
other chats were not cleaned or modified.

## Implementation and remaining scope

[grantsgov_source.py](../scripts/grantsgov_source.py) uses only the documented
public search2/fetchOpportunity read operations. Four bounded read workers acquire
missing details without retries. The interrupted capture and gap-only recovery
are documented in recovery-audit.json and capture.log. Metadata receipts bind each
new response before the collector advances; interrupted raw files stay preserved. Any error retains partial evidence and prevents
a complete marker; count drift, duplicate paging and wrong detail identity fail.
The first complete search probe is reused. Four focused fictional tests cover
query completeness, exact identity, failure handling and actual reuse/unknown-field
preservation.446 project checks, Conductor and web-first validation pass. Full
unittest discovery ran2,640 tests with22 capability skips and one existing missing
python-docx import error; no full-suite pass or environment repair is claimed.

The [official API guide](https://www.grants.gov/api/api-guide) was checked through
the internal browser. These two public operations need no API key. Opportunity
metadata and the NIH RePORTER award/project metadata are different source grains.
Foreign-organisation eligibility, active status and applicability require the
actual current announcement and remain explicit uncertainty; no CHHHS entitlement
or award is inferred.

G02/G04's selected NIH RePORTER and Grants.gov expansion now have B1/B2 raw
receipts. Silver integration, wider opportunity queries, full original attachments,
remaining OpenAIRE coverage and conditional sources remain separate roadmap work.
The original B2 goal still has the held Semantic Scholar generation outstanding;
its worker/cache/environment is not monitored or changed. Unattended MRFF and
GrantConnect acquisition remains separately unqualified. All email, notification
and scheduled verification stays in the final track, last.
