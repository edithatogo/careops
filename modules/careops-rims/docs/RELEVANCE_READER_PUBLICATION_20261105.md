# Relevance reader publication — 5 November 2026

The user explicitly authorized resolving validation errors, publishing and
overwriting the existing report, and verifying refresh, exclusions and confirmed
totals. This supersedes the earlier local-only publication hold. The existing
report identity, semantic-model binding, isolated development model and exact
inverse definitions are retained. No report/model copy, rebind, sharing change,
flow activation, message send or schedule change was selected.

## Validation and publication

The unchanged native report and prior candidate each failed validation with82
errors and11 warnings. The bounded repair adds80 missing nativeQueryRef labels,
corrects the registered theme's internal name and maps table total.show to the
qualified total.totals property while preserving its false value. It retains
query fields, calculations, filters, source dates and theme colours.

The unavailable report3.4.0 and visualContainer2.14.0 schema declarations are
replaced by the latest published compatible3.3.0 and2.13.0 declarations. These
were checked against Microsoft's actual version directories and downloaded from
the official endpoint. The complete payload validates against those schemas;
no schema suppression or property removal is used. The intermediate3.2.0/2.9.0
attempt failed on retained newer properties and was never published. References:
[report versions](https://github.com/microsoft/json-schemas/tree/main/fabric/item/report/definition/report),
[visual-container versions](https://github.com/microsoft/json-schemas/tree/main/fabric/item/report/definition/visualContainer).

Nine textbox warnings were resolved by removing unnecessary vertical padding and
increasing height only where needed. Text and fonts are retained. Source/status/
title dropdowns make the new selectors accessible; discovery tables retain
automatic grow-to-fit sizing. Final validation:zero errors andzero warnings,
including remote schema validation. The maintained repair function reproduces
the publication payload and rejects conflicting total visibility properties.

Two bounded report saves were submitted once each: the first complete repair/
reader candidate, followed by the verified selector/sizing refinement. Both
completed and matched all127 definition parts on independent readback. All13
original pages, including the existing hidden page, remain; two discovery/audit
pages are added. The13 original page identities, report binding and visibility
choices are preserved.228 model field/measure bindings reconcile to the deployed
TMDL inventory without a missing reference.

## Model and initial refresh

Fresh complete report/model captures matched the prepared preimages. The model
adds only DiscoveryRecords, its dedicated relevance expression and table ref.
All existing tables, relationships and measures are preserved. A later one-part
buffering change materializes the small combined record set for repeated identity
checks without changing source selection or field semantics; the other80 model
parts are unchanged. Targeted transactional refresh uses zero retries and a
retained operation Location. An accepted202 is not treated as completion.

The initial targeted refresh completed. Native queries reconcile:

| Native result | Count |
|---|---:|
| Discovery records retained/included at baseline | 2,160 |
| Existing publications | 1,344 |
| Existing DoRA activities | 442 |
| Existing Grants Registry records | 121 |
| Source Assertions, including retained candidate evidence | 217 |
| QGIP grant-category catalogue records | 36 |
| QGIP source-marked Open / Closed | 6 / 30 |
| Confirmed reviewed project links | 0 |

The existing single candidate project-link fixture remains separate and does not
increase the confirmed measure. No genuine reviewed relationship was fabricated.
QGIP entries remain NeedsReview; observed date and unverified current availability
are visible. Model refresh is targeted at discovery; it does not claim that older
publication observation clocks or business-delivery evidence became current.

## Exclusion, undo and final acceptance

The QH SharePoint credential expired before the first exclusion write. Its guard
stopped without a mutation intent; the failed receipt remains. One same-client,
same-resource form_post renewal completed through the internal browser, with
normal identity validation/persistence. No password, MFA, new consent, profile
switch or credential transfer was used. A fresh exact paired-store read then
succeeded and a temporary exclusion of real QGIP key64004 was accepted.

One refresh was started before that write completed and correctly retained the
earlier policy snapshot. That completed run is retained as such, not reported as
exclusion proof. The subsequent post-write refresh completed and reconciled2,160
retained records:2,159 Included,one Excluded. QGIP retains36 source records, with
35 included during that case. The actual excluded record appears in the audit
page with its source status, NeedsReview, dated evidence and qualification reason;
it disappears from the included QGIP view. No source record was deleted.

Undo was saved and read back, then a separate post-undo refresh completed. Final
queries verify2,160 Included,zero Excluded,all36 QGIP records included and key64004
present exactly once. The record visibly returns to discovery and the audit page
is empty. Both events remain in the native history. A fresh undo-plan replay sends
zero writes, and all17 original stored item fields remain equal, including the
project journal/projection. Response-only navigation and annotations are excluded
explicitly from that stored-field comparison. Temporary qualification exclusions
are fully restored; default filters are restored to All.

Publication count remains1,344; confirmed reviewed project links remainzero and
the existing candidate fixture remains separate. All122 selected DataCite lineage
keys appear in discovery. There are125 DataCite source assertions in total because
three earlier assertions were already present in the preserved95-row baseline.
The all-provider and lineage-prefix counts include earlier rows; the122 selected
keys are verified by exact frozen key membership rather than either prefix/count
assumption. The original diagnostics remain retained.217 source assertions
and442 DoRA activities reconcile to the protected captures. This does not qualify
unreviewed relationships as confirmed or infer identity across changed source keys.

The existing Power BI refresh schedule is exactly equal before/after publication
and refresh. The existing report identity and model binding also match. No flow
definition, trigger or schedule was written. All operation handles reached known
terminal completion; no native mutation or authentication renewal remains active.

The CLI preview would launch a separate browser. Under the user's explicit
internal-browser direction, rendering is checked in the actual published Power BI
report through Codex's internal browser. All15 pages, including the hidden original
detail page, are captured and reviewed with native data. No visibility setting is
changed. Early loading captures are retained but rejected as final evidence.
Separate final receipts cover removal, audit retention, return after undo, empty
audit, confirmedzero and restored default filters. The published discovery page is
left open as the deliverable. Empty calendar/watchlist views and existing fixture
rows retain their earlier scope; they are not evidence of genuine business events.

Full source suite:2,538 tests pass with22 existing capability skips. Focused
relevance/discovery/repair tests pass;446 project checks, web-first contracts and
Conductor structure validation pass at their local scope. Every published part
reproduces from the maintained authoring/repair source and frozen inputs. Local
contract native-acceptance flags remain false by design; the native acceptance
claimed here is tied to the retained service receipts and rendered checks.

## Receipt location

Ignored native captures, inverse definitions, send intents, operation handles,
complete definition readbacks, validation diagnostics, count queries and rendering
receipts are under `private/ops/display-publish-20261105/` in the owned
flow-conductor-reconciliation-20261105 worktree. Earlier evidence remains under
`private/ops/display-default-20261105/`. No native identifiers, raw records or
authentication material are copied into tracked source.

Schedules remain protected. RMD-05 remains pending for the natural1December
export and healthy monthly delivery correlation.
