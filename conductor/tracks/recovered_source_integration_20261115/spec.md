# Specification: recovered source integration

## Purpose

Recover useful, reviewable CareOps source from the supplied bundles, snapshots,
workforce releases and lock patch while retaining maintained public history,
current module authority and independent module operation.

The deliverable is an ordered source-integration programme with explicit
provenance and per-path dispositions. This first change publishes the programme;
subsequent source changes are separate owner-reviewed increments.

## Requirements

1. **Public ancestry:** base each change on current public CareOps history. Do
   not push recovered Git refs, merge unrelated archive history or publish raw
   bundles. Preserve originals privately for reconstruction and rollback.
2. **Exact source identity:** record archive SHA-256, peeled source commit where
   known, source path and blob/content identity, chosen destination and the
   accepted Git commit. An annotated tag object is not the source commit.
3. **Explicit admission:** review rights, third-party notices, confidential
   content and source relevance before adding each candidate. Project-owned
   admitted source follows current Apache-2.0 policy; historical rights are
   retained as evidence rather than rewritten or assumed cleared.
4. **Maintained implementation wins by review:** identical source is retained;
   differing source is semantically reconciled. A newer archive label, receipt
   timestamp or larger file count does not supersede tested live behaviour.
5. **Atomic source records:** qualify the candidate and update its source
   provenance, exact public inventory, affected source lock and authoritative
   portfolio records in the same coherent change. Rebuild generated records
   from accepted source; do not replay old inventories or lock patches blindly.
6. **Independent modules:** preserve optional sibling providers and an
   independently usable standard core. Absent providers, premium services or
   optional adapters must not become core completion gates.
7. **Current qualification:** use the exact `.python-version` in a repository-local
   environment. Run focused meaningful tests while editing, and the applicable
   full integration/release gates at coherent release boundaries. Historical
   Python 3.12 test receipts do not count as current execution.
8. **Truthful maturity:** distinguish source contract, source qualification,
   native deployment, authority adoption and operational acceptance. A generated
   flow, schema, report or dashboard definition proves only its tested scope.
9. **Existing ownership:** this track supports current coordinators and module
   owners. It neither approves their outstanding PRs nor closes their work.
10. **Recoverability:** retain an exact source preimage and use reviewed revert
    commits for rollback. Native data or object rollback is a separate owned
    operation with its own evidence and authority.

## Ownership and target mapping

| Recovered capability | Proposed maintained destination | Required coordination |
| --- | --- | --- |
| Catalogue schema, seed register, validator and maintenance definition | `modules/careops-catalogue/`, subject to the existing catalogue design | Catalogue track and #305; standard core/source migration #304. CKAN remains the conceptual design basis; native SharePoint remains the intended baseline. |
| Metric dictionary and consumer bindings | Candidate `modules/careops-metrics/` source, after contract/owner review | Existing metric consumers and suite coordinator; avoid a second authoritative metric registry. |
| Incident safety signals, committee pack and scorecard manifests | Existing `modules/careops-incidents/` | Incidents composition/native owners and Metrics consumer contract. |
| Practitioner lifecycle/register contracts | Reconcile with `modules/careops-registration-assurance/` and Decisions authority first | Registration track, #326/#330 and Decisions owners; decide consolidation versus a distinct justified scope before choosing a new path. |
| Trainee progression source from later bundles | Owner-selected module/contract after P1 reconstruction | Training/credentialing and Decisions owners; later bytes have not been freshly compared in this pass. |
| Worked-hours interface and data-owner policy template | Existing `modules/careops-workforce/contracts/` | Workforce BI owner; feed/model ownership remains intact. A template does not establish an approved policy. |
| Legacy workforce application | Capability-level reconciliation in `modules/careops-medical-job-planning/` | Existing Medical Job Planning track, rights decision MJP-005 and #314/#330. Workforce BI remains a separate consumer. |
| Fatigue logic from later bundles | Owner-selected source contract after negative qualification | Medical Job Planning/Workforce authority owners; no industrial-policy or native assurance implied. |
| Decisions semantic-model generator and source tests | Existing Decisions reporting source and track | Decisions reporting/authority owners; reconcile #332 and Finance reporting #333 where contracts overlap. |
| Equipment/assets and consumer engagement vertical contracts | Existing RIMS/portfolio vertical work or justified owned contract | Existing RIMS medallion and full-data-utilisation tracks; acquisition remains a separately planned capability. |
| Optional Trove/Graph adapters and gate-status reporting | Existing N09/RIMS and engineering contracts | Native adapter owner and #313; reporting state is not enforcement. |
| Developer skill files and bootstrap helper | Separately reviewed development tooling only | Rights, supported tools and repository instruction owners; no runtime module activation. |

These destinations are proposals until each owner resolves semantic overlap and
admission. Prefix or filename resemblance is not evidence of a successful rename.

## Explicit exclusions from P0

The planning change does not import module code, alter `.careops/module.json`,
change portfolio registrations, replace existing track statuses, repair other
PRs, modify CI/security policy or initialize external gitlinks. It publishes only
the supporting track, navigation and exact inventory/ignore admissions.

Subsequent source integration does not by itself authorize tenant configuration,
deployment bindings, purchase, consent, notification sending, AHPRA access,
industrial policy adoption or changes to clinical/credentialing authority.
Private operational evidence stays with its existing owner.

## Completion definition

Recovery is complete when each distinct supplied artifact has a verifiable
identity; every relevant changed source path has an accepted or explicitly
deferred disposition; each accepted slice has provenance and current required
checks; current registry/locks/docs agree with the accepted tree; and the merged
tree is read back. Historical gaps and native/operational work remain visible
where unresolved. A source programme may close with documented optional
deferrals, without claiming those capabilities were delivered.
