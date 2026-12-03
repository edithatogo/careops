# M365 delivery and sequencing — standard-only

## Platform allocation

| Need | Preferred existing capability | Qualification / fallback |
|---|---|---|
| Authoritative records | SharePoint Lists with indexed stable keys, version history, typed fields and scoped views | Verify schema, pagination, uniqueness, concurrency and access; text links alone do not enforce referential integrity |
| Original evidence | Existing SharePoint libraries, metadata, versions and exact source links | Preserve ACLs and earlier captures; native version history alone is not a frozen submission archive |
| Operator workspace | Modern SharePoint page, Microsoft Lists forms, filtered views and JSON formatting | Rendering is not validation/security; prove writes and access separately; no custom app needed initially |
| Bounded orchestration | Existing Power Automate manual flows with standard SharePoint/RSS/OneDrive actions | Inspect exact action entitlement/DLP and definitions; source upload needs actual bytes/readback, not action success |
| Teams navigation | Existing permitted Teams tabs/links to SharePoint workspace | Optional navigation only; no new team, messages or permission expansion implied |
| Action management | Existing Lists action/evidence-request queue | Optional Planner basic-plan projection only after actual need/access/notification review; List remains authority and reconciliation preserves task IDs |
| Analysis | Indexed Lists views first; existing Excel export/pivot capability for bounded analysis | Source period and refresh time visible; spreadsheets are views, not a second assessment register |
| Richer forms | Optional Power Apps using only qualified standard SharePoint connections | Introduce only for a demonstrated Lists-form gap; inspect entitlement, all dependencies and actual delegated-query completeness; no Dataverse/model-driven dependency |
| Dashboards | SharePoint readiness views with separate indicators | Power BI is optional only if existing author/viewer entitlements and access are qualified; no capacity purchase, premium feature or new licence dependency |
| Assessment packs | Evaluate preferred maintained SharePoint structured-document route first against no-Copilot/no-premium constraint | If unavailable/excluded, retain qualified existing output or reviewed manual Word assembly plus frozen manifest; do not use premium Word Online (Business) actions or build a new generator |

[SharePoint connector](https://learn.microsoft.com/en-us/connectors/sharepointonline/),
[Planner connector](https://learn.microsoft.com/en-us/connectors/planner/) and
[view formatting](https://learn.microsoft.com/en-us/sharepoint/dev/declarative-customization/view-formatting)
are documented capabilities; Planner connector supports basic plans. Standard labels
are not proof of tenant availability. Verify current exact operations at deployment.

Exclude generic HTTP flow actions, HTTP with Entra ID, custom connectors, premium
Dataverse actions, AI Builder and Copilot; also exclude hidden premium dependencies
in templates, child flows and optional apps. No RPA or new paid runtime workaround.
Use the existing flow allowlist harness; adding an operation requires explicit
review and focused tests, not relaxing the gate. No email, Teams posting, approval
notification or subscriptions are enabled by this plan. Native alert state must be
read back before runs; optional projections must not introduce incidental delivery.

## CLI implementation and bootstrap

Reuse [FS bootstrap/authentication/harness](../../archive/ppg_standards_flow_sourcing_20261024/bootstrap-and-harness.md).
Start with `.venv/bin/python -m scripts.ppg_sourcing_preflight bootstrap` using the
actual repo-local Python 3.15.1. Inspect existing M365 CLI connection privately and
read the exact target before mutation; retain the successful browser-authenticated
Agents Toolkit route. Do not reset shared login, copy tokens or create another app.

Version schemas, view-format JSON, source manifests and flow definitions in Git;
keep native IDs, personal data, credentials and detailed receipts private. CLI
provisioning computes a dry-run diff, checks ownership/current versions, makes bounded
idempotent changes, then reads back fields/views/records/flow bindings. Export the
pre-change state. Preserve uncertain results and read before retry; do not blindly
replay writes. UI is a bounded fallback for unsupported operations and for user
experience/output verification, not a second unaudited implementation route.

Focus tests on references, scope/applicability, temporal rules, duplicate requests,
conflicts, snapshot stability and no automatic acceptance. Use synthetic/restricted
access fixtures appropriately; never send a test email. Local tests, native save,
runtime output and operational acceptance are separate milestones. Shared writers
and existing environments retain ownership. No additional skills/dependencies needed
for planning; inspect supported CLI command syntax at implementation time.

## Delivery order and explicit deferrals

1. AC-01/02 plus AC-10: minimally compatible identity, expectation, currency,
   responsibility and applicability contract. Use EC-02/FS-02 concurrently as task
   slices; do not wait for full accreditation tooling before source acquisition.
2. FS-04 first acquisition proof; EC required NSQHS corpus; AC-03–05 full source-bound
   granular requirements. Foundation refinements cannot reduce corpus completeness.
3. AC-06 plus AC-11/12: bounded NSQHS pilot with narratives, evidence requests and
   audit-to-improvement/follow-up chain. Select a small representative set; no
   organisation-wide review or accepted compliance inferred.
4. AC-07 and AC-13: frozen snapshots, change impact and source-backed external
   decisions/conditions/change-in-circumstance tracking for the pilot.
5. AC-16 verifies the NSQHS reference milestone; AC-17–19 acquire and prove one
   Clinical Care Standard with no required accreditation cycle. AC-08 follows: PMAQ PGY1 fixtures test program/term scope, separate evidence sufficiency,
   authority/decisions and change workflows. Live PMAQ population follows NSQHS and
   remains a separate commissioned increment; later schemes reuse the same checklist.
6. AC-20 consolidates reuse across the three examples. AC-14/15: readiness views and bounded assessment workspace after reliable records
   and access checks. Do not make dashboard/presentation work a source-pipeline gate.
7. AC-09: consolidated recovery/access/acceptance handoff after selected new tasks.

Optional Planner, Teams embedding, Power Apps and Power BI are disposition decisions,
not mandatory builds. Record adopt/defer with exact rationale; retain native Lists
fallbacks. External assessor sharing, production scheduling and external submissions
remain distinct operations requiring their actual selected scope and authority.

The [v3 foundation contract](reusable-foundation.md) governs example sequencing and optional accreditation semantics. Existing CLI, standard-only and no-Copilot constraints apply to all examples.
