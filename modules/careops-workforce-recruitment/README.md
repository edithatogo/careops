# CareOps Workforce Recruitment and Onboarding (source candidate)

Optional logical child of `careops-workforce`, designed for independent deployment; native provisioning remains unqualified. Source-admission candidate linked to CareOps issue #372. No native deployment or repository admission is implied. The standard route is SharePoint Lists, controlled document library, standard SharePoint flows and manual Word drafting. Dataverse is an explicit optional extension, not a prerequisite. The existing Workforce Power BI source/lock remains independent and unchanged.

## Use and ownership

- Operational Lists: recruitment, establishment/term allocations, tasks, history, reference data and offer drafts; personal views are not security controls. Verify permissions, retention, index/schema readback and access withdrawal before exposing any records.
- Initial integration: Lists authoring for a defined approved cohort; a manually triggered standard-connector flow may stage minimised snapshots into a restricted Lists migration queue. Off by default. Observe is read-only with respect to business records. Publish requires explicit native acceptance and approval of scope. No automatic email; draft preparation only.
- Future: migrate using reviewed mappings and approved existing domain commands. Do not bypass authoritative commands or write directly to protected Dataverse tables. After cutover Dataverse owns recruitment records; one-way, least-privilege scoped projections support personal views. Local annotations remain distinct and never write back. Disable integration and reconcile on drift or stale access. No automatic deletes or last-write-wins sync.
- Approve owns manager/delegate decision receipts; Process may consume minimised events; Workforce BI consumes approved reconciled extracts via a separately qualified adapter. Registration/credentialing, job planning, establishment approval, HR and signature authority remain with existing owners. No dependency on any sibling runtime.

## Offline migration and follow-up preparation

Use the [offline staging procedure](reference/offline-staging.md) for reviewed workbook CSV exports, typed staging, identity/reference and FTE validation, and independently observed receiving reconciliation. It creates no native records. The [draft-only follow-up planner](automation/flow-build-guide.md#f02--daily-overdue-internal-work-queue) uses the standard route's canonical daily queue key, supports Off/Observe/Publish planning, and holds conflicting or incomplete inputs. Native execution remains unqualified. See the [receiving-owner handoffs](reference/consumer-handoffs.md) for Approve, Process and Workforce BI; no competing interface is created.

The [offer and reporting preparation utility](reference/offline-outputs.md) reuses the v2 staging packet and independently matched receiving export. It preserves selected approved clause editions and full text for manual Word drafting, produces restricted point-in-time reviewed-allocation FTE and application-stage counts, and holds stale, incomplete or ambiguous evidence. No new approval or document issue occurs.

The [standard workflow guide](reference/standard-workflows.md) covers the manual SharePoint-only follow-up draft, reviewed checklist proposals, generic Word review worksheet, restricted reporting/Process observations and optional Dataverse staging proposals. Native execution and receiving-owner acceptance remain separate.

## Build and review

Use the exact parent `.python-version` pin through a repository-local environment. From the CareOps root, run:

```bash
.venv/bin/python portfolio-scripts/run_tests.py --runner unittest --mode focused --tests-root modules/careops-workforce-recruitment/tests 'test_*.py'
.venv/bin/python modules/careops-workforce-recruitment/sync/build_contract.py
.venv/bin/python modules/careops-workforce-recruitment/generate_site_scripts.py
```

The source-only Python tools require the standard library. Compare regenerated output to reviewed source. A generated flow request is a draft, not a deployment; the generator does not submit API requests. Binding checks also run under Python optimisation. The draft checks canonical keys, timestamp parsing and integer FTE thousandths before planning writes; native expression, connector and failure-path acceptance remains necessary. Invalid timestamps must stop before publication. The native maker must exercise malformed-key, invalid-date, fractional-FTE and partial-write cases with synthetic rows. The expressions use the [Microsoft Workflow Definition Language reference](https://learn.microsoft.com/en-us/azure/logic-apps/expression-functions-reference).

Keep actual bindings and generated/native exports outside Git. All site-script JSON is candidate configuration, not a verified tenant installer. No live connectivity is required to run the reference tests. Use the actual installed managed privacy gate for any subsequent Git push.

The source contract and scripts derive from the supplied v0.2 companion; the binary, full source inventory, original workbook, workbook crosswalk and private evidence are excluded. The reduced Dataverse projection schema retains only logical field names/types/display names and entity-set facts required by the mapping; the owner must reverify these against the approved solution revision. See `SOURCE_PROVENANCE.json` and `conductor/tracks/workforce_recruitment_20261130/` in the parent repository. Source-specific workbook diagnostics and personal names are removed. Project-owned additions follow the parent Apache-2.0 licence; original materials retain their separate rights. Source admission and native approval remain separate decisions.
