# RIMS relationship assurance — executable task plan

## Publication relationship status — 21 November 2026

The working CareOps model has 23,699 typed publication and relationship
evidence rows across eight source labels. It preserves source-supported and
unresolved identity states. All rows in that evidence table are marked
Not reviewed. Use the existing typed producers, review ledger and
model/report projections for the publication scope.

Crossref update assertions and OpenCitations incoming observations retain
separate source semantics. Three rows in Funding Relationship Context belong
to its own typed admission path. DataCite references now use the current
canonical DOI bindings backed by their retained source files. The
[publication assurance code](../../../modules/careops-rims/scripts/publication_relationship_assurance.py)
tracks the original claim, exact relationship direction and dependent source
revisions. It reopens a changed review and preserves the earlier disposition
when evidence becomes unavailable. Confirmed relationship counts require
applicable evidence and review authority.

The two-cycle production follow-up in T14 belongs to
[source operations](../../../modules/careops-rims/conductor/tracks/source_operations_20261121/plan.md).
The [publication closeout](../../../modules/careops-rims/docs/PUBLICATION_WIDER_TECHNICAL.md#conductor-contract-closeout)
records the controlled correction and withdrawal replay through the existing
portfolio reporting candidate. Wider cross-domain relationships retain their
own task criteria below.

| Task | MoSCoW / dependency | Implementation, executable evidence and exit |
| --- | --- | --- |
| RRA-T01 Source inventory | Must / none | Compare current RIMS G06, author registry, organisation enrichment, clinical attribution and grant/award crosswalks with PR #309 source registry; pin actual accepted schema and known defects; record native source owner. |
| RRA-T02 Identity contract | Must / T01 | Define canonical source-qualified publication/author/organisation/award/project keys and alias namespace rules. Test ORCID/ROR duplication, invalid identifiers, name collision, identity-history continuity. |
| RRA-T03 Typed relation schema | Must / T02 | Versioned relationship and assertion schemas, exact predicate taxonomy, status mapping to existing RIMS ReviewStatus; machine-validate all positive/negative fictional cases. |
| RRA-T04 Evidence-origin contract | Must / T02 | Upstream-origin provenance chain; distinguish copied Crossref records in OpenAlex/OpenAIRE, ORCID/ROR identity-only and independent internal registry observations. Test two-vendor/one-origin versus two genuinely independent origins. |
| RRA-T05 Source-use qualification | Must / T01,T04 | Reuse existing 17 providers, complete retained source-field profiles and consumer mappings, then record **specific** missing field gaps before adding any API. Keep keyless/free credential constraints, licensing/terms, source freshness and partial-data states. |
| RRA-T06 Pure deterministic assessor | Must / T03–05 | Fail-closed no-I/O evaluator for proposed authorship, affiliation, partner, grant, study, output and relevance links; separate supported, held, disputed, insufficient and rejected results. Prove no name-only/employment/formal-partner/funding promotion. |
| RRA-T07 Existing grant relationship integration | Must / T03,T06 | Adapt `grants_relationships.py` without changing old relationship IDs/statuses; demonstrate exact award+funder match, relevant opportunity candidate and contradictory award sources. |
| RRA-T08 Author/institution integration | Must / T02,T06 | Integrate `author_registry.py`, `organisation_enrichment.py` and `clinical_attribution.py` as candidate producers; preserve author order/date/evidence and role distinctions, no automatic promotion from facility keyword alone. |
| RRA-T09 Review and decision ledger | Must / T03,T06 | Use existing RIMS review exception object/surface, stable case ID, explicit dispositions/authority, optimistic concurrency and changed-source replay. Human review only on genuine uncertainty/conflict. |
| RRA-T10 Selective invalidation | Must / T04,T09 | Source→assertion→relationship→consumer dependency graph; rerun changed dependencies only; test unchanged replay, corrected author/award, conflicting record, human-edit preservation and supersession. |
| RRA-T11 Native SharePoint/flow admission | Must / T07–10 | Qualify actual List/field IDs, Standard connector schema, pagination, version/ETag, one approved writer, no-mail effects and recovery. Prepare stopped candidate, pack/preserve through Power Platform mechanisms; native save/run only with existing owner/approval. |
| RRA-T12 Reporting reconciliation | Must / T10–11 | Extend accepted RIMS model/report/paginated contracts using verified relationship snapshots; test candidate versus verified counts, denominators, service vs institution, partner/funding distinctions and source freshness. No report deployment assumed. |
| RRA-T13 Adversarial testing and profiling | Must / T06–12 | Run deterministic fixtures, Hypothesis properties, metamorphic source-order/duplicate-provider tests, mutation/security/privacy/dependency tests and benchmark bounded batch size. Use pinned RIMS Python 3.15.1, exact-head CI and no private data in logs. |
| RRA-T14 Pilot and acceptance | Must / T11–13 | Two new publication cycles and bounded re-enrichment/changed-award cases; native readback/permissions, exact keys, original evidence and reviewer queue; classify passed/failed/held/unexecuted. |
| RRA-T15 Optional consumers | Should / T12 | Read-only versioned outputs to Grants, Improvement, Catalogue and Decisions review, with no new operational authority or premium dependency. |
| RRA-T16 Research evaluation | Could / T14 | Measure false matches/omissions, percentage needing review, source coverage, attribution agreement, correction time and net administrative burden versus current rules; do not claim causality without design. |

## Prescribed development sequence

1. **Reconcile first:** identify current module head, RIMS G06 ownership, PR #309's in-progress utilisation work and any concurrent author/organisation track. Never copy/integrate stale parent submodule code as though it were main.
2. **Tests first:** establish two independent providers repeating the same Crossref origin; a publication with matching service keyword but no authorship evidence; confirmed author affiliation versus employment; a topical grant match without award evidence; conflicting grant IDs; mutable author affiliation revision; previously accepted record with later correction.
3. **Implement bounded pure source logic** in existing RIMS scripts with a minimum new module; preserve canonical IDs and statuses. Use existing review queue, storage and List bindings.
4. **Review gates:** profile/usage data checks, code/security/privacy/source inventory, machine schema, property/metamorphic and quality review. Hosted CI refusal = unexecuted; protected merge requires actual required checks.
5. **Native qualification and consumers:** make no new Flow/List/scheduled operation unless current owner authorises the exact target; readback and rollback first. Update the existing semantic model/report only after exact native and analytical contract acceptance.

## Non-goals / scope safety

No automatic emails, research-performance ranking, grants application, tenant-wide directory mining, unreviewed publication inclusion, speculative partnerships or spending. Keep source-only evidence fictional and any private employer/author/award references outside Git. An optional AI model may only propose relation candidates after a measured deterministic gap and must retain the same review controls.

## GitHub repository state verification — 11 November 2026

A renewed GitHub check reports `edithatogo/careops-rims` **archived=true**, even though the authenticated `edithatogo` account has admin/push repository permissions. A repeated branch creation against the pinned RIMS main SHA `8fdc68f09a2bdbb9dc1ab0bc39743e810fef6714` returned HTTP 403 (`Resource not accessible by integration`). The actual source modification blocker is the repository's archived/read-only state (and potentially app-specific write restrictions), not lack of ordinary account-level repository permission. The archived RIMS predecessor must not be unarchived or have history rewritten automatically. Source development should remain in the canonical CareOps ownership lane; any decision to reactivate this archived repository requires a separate explicit repository-management action. No RIMS child code/track has been written.

## Canonical destination correction — 11 November 2026

The user confirms RIMS development was moved under **CareOps**. The archived `edithatogo/careops-rims` repository is a predecessor/recovery reference, **not the requested active write destination**. The prior attempt to create a branch there was misdirected and must not be used to determine whether CareOps implementation can proceed. Current remote readback of `edithatogo/careops` at `main` (`7de89d644b66123b47d75816dd9f5f9600e69f83`) shows `modules/careops-rims` still as a gitlink to `8fdc68f09a2bdbb9dc1ab0bc39743e810fef6714`; the open parent RIMS PR #309 (head `e8ee02fef239c84acc12176a7b68e0b27356d528`) also currently exposes that gitlink. Treat the migration/source-admission status as **unreconciled** rather than asserting fully integrated source or requesting predecessor unarchival.

**Implementation handoff:** work in the active CareOps source-integration lane, first reconcile the intended source tree, parent registry, submodule/gitlink and PR #309. Once in-tree RIMS source is established in an owned CareOps branch, implement RRA tasks there, not by writing to the archived repository. Preserve RIMS prior provenance, security inventories, existing native deployment owners and historical records. No new parent change converts a gitlink into source or proves source migration completed.

## Local Development Closeout — 2026-12-29
Local development complete and verified on Python `3.15.1` (`135/135` relationship assurance tests passed):
- **RRA-T02 / T06 / T10 / T13 / T15**: Added stdlib-only `modules/careops-rims/scripts/relationship_assurance_bridge.py` composing `scripts.publication_relationship_assurance.reconcile` (ORCID ISO 7064, ROR, DOI, PMID, award/study key validation; weak heuristic gating; selective invalidation and absent-evidence preservation; read-only projections for `grants`, `improvement`, `catalogue`, and `decisions`).
- Added deterministic and metamorphic invariance tests in `modules/careops-rims/tests/test_relationship_assurance_bridge.py`.
- All remaining live SharePoint/Flow qualification, two-cycle natural monthly pilot, and post-pilot evaluation tasks (`RRA-T11`, `RRA-T14`, `RRA-T16`; `native_acceptance: false`) are handed off to [rims_private_data_pilot_acceptance_20261229](../rims_private_data_pilot_acceptance_20261229/plan.md).
