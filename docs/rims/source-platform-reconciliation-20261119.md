# RIMS source and platform reconciliation — 19 November 2026

## Queensland Health deployment candidates

PAC exported the existing unmanaged solution and returned fresh saved definitions
for the seven selected workflows. The export matched every complete definition
and connection-reference object. The source projections and their private
bindings reproduced those same graphs. The five Draft and two Activated native
records were read without changing their state.

The [solution candidate builder](../../portfolio-scripts/rims_source_template.py)
uses those projections for the existing solution. It keeps the seven workflow
identities and their required connection references. All seven workflow
declarations in the candidate package are Draft, including the recurrence.
PAC unpacked, packed and unpacked the candidate again. The final archive
contained the same complete definitions and references for all seven.
The packer allows the reviewed SharePoint and Power BI operations and checks
the SharePoint HTTP paths. The deployment settings match the two active
connection references read back from the tenant. The standalone templates
still support their portable packaging route.

Run the builder from the repository root with its pinned Python. Supply the
native solution export, exact target map and separate private bindings. The
candidate package and its deployment settings stay in ignored storage.

```sh
.venv-careops-ci/bin/python portfolio-scripts/rims_source_template.py \
  --native-solution .local/rims/live-solution.zip \
  --private-targets .local/rims/flow-source-targets.json \
  --private-bindings .local/rims/flow-bindings \
  --output-directory .local/rims/seven-candidates
```

## Full Research Outcomes model read

Power BI returned the exact report and semantic model identities after renewal
of the existing CLI sign-in. The Fabric definition request returned
`ItemNotFound`, and the Power BI DAX metadata request returned
`Unauthorized`. The XMLA endpoint confirmed that the account lacks permission
to call `Discover`. The full service-generated tabular definition remains
unverified. The retained scorecard and publication-model bindings have their
own exact readback.

## CLI reconciliation of the Outcomes scorecard and solution flows

The Research Outcomes model is the Power BI Goals model associated with the
live scorecard. The Power BI CLI capture joined its report, model, workspace
and scorecard by native identity. All four domain headings and 23 indicators
matched the maintained T18 source. On 20 November the interactive report
named CHHHS Research Dashboard, the four
connected indicators and the T18 paginated report all referenced the same
research publications semantic model. The scorecard uses a separate
Power BI Goals model to store its goals and history. The connected indicators
are publication outputs, open access rate, open access assessment coverage and
study records. The other 19 indicators remain unavailable. Targets remain blank.

To rebuild a private copy of the paginated report, pass the dashboard's
Power BI Get Report JSON to `build_t18_paginated.py --source-report` with
`--model-revision` (the source revision displayed in the report) and
`--output`. Without either binding option, the builder produces the portable
template. Rebuilding for an unchanged binding does not require a service import.

The [Outcomes model contract](../../modules/careops-rims/contracts/t18-research-outcomes-model.json)
records the source-safe result. The [CLI comparator](../../portfolio-scripts/rims_outcomes_scorecard.py)
checks saved Power BI Scorecard, Report, Dataset and Datasources responses
against the existing indicator and connection contracts. Its output contains
governed indicators and measure names. The raw responses and native identities
are retained privately. Fabric returned ItemNotFound for the model and Power BI
denied the model export, so the service-generated tabular definition remains
unverified.

The [solution flow manifest](../../portfolio/rims/flows/solution/manifest.json)
pins source-only copies of seven saved Dataverse workflows. PAC returned five
Draft and two Activated records. Restoring the private values reproduces
every parsed workflow definition and connection reference. The original
standalone templates are also pinned in the manifest with their observed
differences. The source-only copies carry a Stopped state and email delivery
Off.

## Live follow-up after PR 350

The refreshed private grants worker binding round-trips with the original
tracked template and the current Queensland Health definition and connection
references. The previous binding remains available for historical verification.

The latest PubMed archive passed its native register-membership check. Its
1,288 publication identities and projected source fields match the previous
admitted batch. A single on-demand transactional Power BI refresh completed the
two tables used by the digest. Native key readback matched all 1,288 retained
rows and all 1,355 canonical rows. The canonical review-field projection also
matched exactly.

The create-only SharePoint admission receipt passed native byte readback. The
saved weekly digest reads that receipt and validates its generation, model,
refresh, hashes, counts and freshness before querying the model. The flow
remains Stopped with its delivery flag false. Its saved definition and existing
connection references match the preview. All four underlying connections were
read back as connected. A subsequent admitted batch requires
its own verified receipt. Use the
[receipt binding builder](../../modules/careops-rims/scripts/prepare_publication_digest_receipt.py)
with the stopped digest preimage.

SharePoint identifies the publication write target as ReviewStatus. Included,
Needs Review and Excluded are retained reader dispositions. The field description
says explicit exclusions stay stored and are filtered by publication readers and
that Needs Review is informational. Existing review fields and dispositions were
preserved.

The GrantConnect ready-register alternative has successful native runs. The
legacy RSS bootstrap remains Stopped after its Forbidden feed read. Remaining
release work covers access to the full Research Outcomes model definition and
generator equivalence for the extra templates.

## PR 350 source edition

The source edition now includes the additional GitHub implementation, the
archived Power BI project and source projections for all ten additional visible
flows. This is a read-only comparison with Queensland Health. Deployment,
activation, sends, scheduled acceptance and scientific acceptance remain separate.

## Source accounting

| Input | Disposition |
|---|---|
| CareOps remote RIMS commit `6155519f698f0c2c9b316b7f6bead5a68c5b590d` | Retained 36-flow programme and source contracts; compare against the supplied solution and native component map. |
| PR 319 head `4163bbd478f5eca3f43ccae768310257785b3b1a` | Integrated the 150-path source delta, merging inventory and Conductor entries. Eight analysis scripts, eight test files, public reference products and existing research tracks retain their conditional claims. |
| Archived research-publications main `2cbde867abf2364741996e6cb5edde63c426ca1d` | Recovered 111 missing Power BI text assets, including 84 visual definitions. Corrected the previously misrecorded predecessor SHA; per-file provenance is in the module source provenance file. No predecessor Git history imported. |
| Supplied solution ZIP, SHA-256 `571aff12cf2bc0aba5065a66a6568b42b1ae0cf25e241026233a4775e6f0138f` | Retained privately; used as the 36-component comparison baseline. No operational export committed. |
| Downloads scientometrics implementation report | Compared with the later PR source review; retained as earlier evidence, without replacing the newer source or claiming scientific sign-off. |
| Downloads crosswalk medallion package | Its README identifies a private CHHHS/RACMA/ACHSM mapping dataset. Separate from RIMS; retained in place without importing its data or exporter into this source edition. |
| Downloads workforce reference extracts | Identical duplicate archives; separate module scope, retained in place. |

The archived Power BI project is source recovery. It is not the current native
89-part model definition or a deployment binding. Scientific results retain their
source-labelled population, uncertainty, rights and institutional-adjudication
limitations. A source `Included` label does not establish independent approval.

## Selected solution and current model

The Dataverse solution inventory contains all 36 baseline workflow GUIDs: 15
saved as Activated and 21 Draft. Canonical definition comparison is exact for
34/36. One source-archive definition changes six qualification/provenance
timestamps; the weekly digest adds `Read_publication_admission_receipt` (78 to
79 top-level actions). Six logical connection-reference names resolve to native
records. Raw payload differences on eight workflows require resolved binding
interpretation, rather than an inference of broken connections.

The fresh Flow API digest definition exactly matches the saved Dataverse
definition and is Stopped. Its receipt reader exists, but points to a fixed
qualification generation. No downstream string expression references the reader
output. Current-generation freshness integration is therefore unverified.

The current Power BI model's 89 parts exactly match the retained fresh-run
definition. The latest recorded completed refresh ended on 9 November at 19:24
Brisbane time. A PubMed collector run subsequently succeeded on 19 November at
01:32 Brisbane time. Acquisition success does not prove that those later records
are in the model. The aggregate query timed out without returned rows; fresh
model counts remain unverified. No refresh or model/report write was performed.

## Ten additional visible flows

Join Flow API resources to Dataverse using `resourceid`, not
`workflowidunique`. Of 21 visible RIMS Flow API resources, 11 match the selected
36-component inventory and ten do not. This is not a tenant-wide inventory or
evidence that the ten are absent from every solution.

| Additional flow | Observed state | Top-level / nested actions |
|---|---|---:|
| Grants email worker | Started | 20 / 22 |
| WHO ICTRP public CSV | Stopped | 25 / 25 |
| GrantConnect ready register | Started | 2 / 50 |
| Crossref incremental DOI | Started | 89 / 137 |
| Grants business notifications | Started | 18 / 75 |
| Calendar subscriptions | Started | 19 / 78 |
| Calendar classification signal | Started | 1 / 1 |
| Calendar deadline signal | Started | 1 / 1 |
| Calendar preference signal | Started | 1 / 1 |
| GrantConnect RSS bootstrap | Stopped | 2 / 2 |

[Additional source manifest](../../portfolio/rims/flows/additional/manifest.json)
binds each template's SHA, observed modification time, related source and exact
inverse-comparison result. All ten complete parsed definitions and connection
references round-trip exactly using private literal bindings; unknown definition
properties are preserved. Static nested `runAfter` checks report no structural
errors. Connector classification and runtime behaviour remain distinct gates.

`rims_source_template.py` creates non-deployable source projections with email
delivery Off and output state Stopped. It omits creator/environment/control-plane
metadata and callbacks. Tenant literals, saved event content, recipients,
connections and the inverse maps remain private. These templates are not packed
solution releases. Related generators are indexed for maintenance; generator
equivalence to the current native graph remains explicitly unverified.

## Remaining acceptance boundaries

Three baseline create-item paths still assign the literal `Included`. Their
source-stage versus reviewer-authorised meaning needs the owning native review;
no historical decision was rewritten. Actual list schema/reviewer UI acceptance,
current-generation digest integration, live model freshness, ownership of native
changes and scheduled delivery remain with their existing owners. No business
flow was invoked, enabled, stopped or changed during this comparison.

Private evidence retains original inputs, component/resource maps, fresh native
captures, definition/model comparisons and inverse bindings. Repository privacy,
source security, dependencies and current-head hosted checks must pass before
the integration can be described as synchronised or merged.

## Source privacy and security repairs

The outgoing edition retains public bibliographic titles, source links and
attribution. The retained CSV projections contain citation metadata, without
abstracts or article text. OpenAlex describes its metadata as CC0; NLM provides
downloadable citation data while identifying separate rights in abstracts.
These source rights do not grant rights over private records or full articles.
See [OpenAlex data transparency](https://openalex.org/transparency) and
[NLM data and copyright information](https://www.nlm.nih.gov/databases/download.html).

Account names, enterprise bindings, native run/item/file locators and private
attachment associations are replaced with portable role placeholders. Original
bytes, inverse mappings and exact review evidence remain private. Public policy
citations, published attribution and chat/source ownership records are preserved.
The ten additional flow projections retain their separately verified inverse
bindings; none is an operational export or an authorised deployment payload.

XML readers now reject entity declarations and external references before
interpretation, including alternate encodings. Ordinary PubMed public DTD
declarations remain readable without fetching the DTD. Workbook and bounded
GrantConnect profiles retain their stricter declaration refusal. Authenticated
Power BI reads refuse redirects and untrusted origins.

Retired unqualified SharePoint browser writers and ambient-client retrieval or
PPG mutation paths fail before native invocation. The source mail worker remains
Off even when private configuration exists. Existing live flow states were only
observed; no native worker or schedule was changed. Operator retrieval plans
remain available, while execution needs the qualified workload route. Existing
qualified native owners retain their objects and recovery journals.

The protocol-study compatibility fixture explicitly represents the retained
legacy adapter contract. It does not prove equivalence to the newer typed
producer interface. Archived report source and current model freshness likewise
remain separate qualifications.

Dependency qualification identified an obsolete auditor/HTTP-client graph in
the development lock. The existing pinned audit profile now runs separately
from the preparation/test environment. Its serializer's upstream
`defusedxml<0.8` constraint is confined to the audit tool; the workbook runtime
retains `defusedxml==0.8.0rc2`. The parent OSV gate checks all active locks.

Verification at this checkpoint: the network-free RIMS suite ran 2,938 tests
with 14 capability skips; the parent source suite passed 432 tests. Independent
XML review covered 141 exact alerts on 73 files, with 17 focused tests. Local PAC
pack/unpack preserved all 22 fictional PPG and two Improvement workflow graphs.
These are source/package checks. Final privacy, dependency and protected
current-head hosted gates remain required before merge and synchronisation.
