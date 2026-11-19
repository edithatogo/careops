# Accreditation foundation — 25 October 2026

This report is the historical 25 October foundation snapshot. Later scoped
milestones supersede its early partial-state statements: AC-03 source accounting,
AC-04 normative reconciliation and AC-05 native register population are complete
for their named May 2021 NSQHS scope. A synthetic native evidence workflow and
selected-case isolated recovery have also been demonstrated. The accreditation
track remains in progress; real service assessment, full-history recovery,
readiness judgement and accreditation decision are not established. See the
dated milestone reports linked below for current evidence and limits.

## Shared identities and actual native state

Read-only M365 CLI calls freshly inspected fields and all item pages in the five
existing registers. Pagination ended with no continuation link:

| Register | Records | Treatment |
|---|---:|---|
| Framework Editions | 2 | Published second edition and draft remain distinct |
| Standard Requirements | 162 | Eleven headings, including draft headings, and 151 second-edition action indexes |
| Standards Mappings | 8 | Existing records retained |
| Requirement Crosswalks | 0 | No inferred correspondence |
| Document Relationships | 19 | Existing relationship writer retains ownership |

[Contract v1](../config/accreditation-contract-v1.json) retains all existing
FrameworkKey, RequirementKey, MappingKey, CrosswalkKey and DocumentUID values.
The selected join is `nsqhs-2-2021` to EC `acsqhc:nsqhs` /
`edition:nsqhs-2-2021`, through the existing capture whose original SHA256 is
`f9432f4b52e8465d36f4ec5ff9c7bbc849d98f2877df05b3f6a37b16784d0f97`.
All 151 action keys/codes/editions match the fresh native rows. This is identity
parity, not full normative coverage or current applicability.

EC remains the sole publication/edition/capture producer. FS owns acquisition
mechanisms and byte/receipt proof. AC consumes those identities and owns granular
requirements/evidence preparation. Source-owner coordination was sent through the
existing authorised handoff route. No source-owned flow, workbook, script,
checkpoint, authentication cache, subscription or native row was changed.

### Additive migration requirements — historical pre-migration snapshot

| Existing binding | Demonstrated gap | Compatible next change |
|---|---|---|
| RequirementKind | Choice allows only Standard/Criterion/Action | Inspect source hierarchy, then add only demonstrated kinds; preserve old choices/defaults |
| RequirementCode | Required text cannot represent an unnumbered publisher segment | Keep old codes; bind a separate stable local node key and optional publisher code without inventing a code |
| RequirementText | Holds non-normative index summaries | Add source-bound full-text/inspection fields; never overwrite summaries or human edits automatically |
| FrameworkKey/ParentRequirementKey and mapping RequirementKey | Reference fields are not indexed | Qualify additive indexes and representative paginated queries before scale claims |
| Legacy DocumentUID/DocumentVersion mapping | No explicit scoped evidence-version/context/assessment fields inspected | Preserve MappingKey; introduce an explicit compatibility binding after native schema qualification |

The private native proof includes field definitions, current item-version labels,
input hashes and the unapplied diff. Full native history/ACL recovery is not proved.
No new list or generic graph service was created.

## Source register preparation

The existing retained EC original PDF was hashed and extracted read-only using
installed `pdftotext -layout`. The parser separately scanned action-like table
rows and reconciled every code and starting PDF page against all eight retained
index supplements. A statistical decimal in the introduction is excluded by the
capitalised action-body pattern; the parser refuses missing/duplicate action codes
or page/edition/hash mismatches.

| Standard | Observed action candidates |
|---|---:|
| 1 | 33 |
| 2 | 14 |
| 3 | 19 |
| 4 | 15 |
| 5 | 36 |
| 6 | 11 |
| 7 | 10 |
| 8 | 13 |
| Total | 151 |

The private ledger preserves all **92 pages**, exact text offsets/hashes, existing
151 action identities and **281 lettered-subclause leads**. These leads have no
new publisher code or accepted RequirementKey. Candidate spans deliberately retain
intervening table columns, headings, notes and references: they are **unreviewed
extraction spans, not clean normative action text**. The final span also includes
later material until end-of-file; source-boundary inspection must separate it.
Criteria, action groups, all unlettered qualifiers/notes/tables and bidirectional
normative coverage still need independent enumeration and inspection. The observed
151 count supersedes neither the source nor the historical 148 reference by fiat;
it matches the already-qualified edition-specific index. Do not force a count.

The official [NSQHS landing page](https://www.safetyandquality.gov.au/national-standards/nsqhs-standards)
and [second-edition resource page](https://www.safetyandquality.gov.au/resources/national-safety-and-quality-health-service-standards-second-edition)
were inspected during this increment. The old advisory route was inaccessible
through the web reader. Those page reads do not close EC's retained unresolved
collection/edition assertions or refresh every required advisory. Reuse
[EC's dated reconciliation](external-catalogue-reconciliation-20261025.md) and
[FS qualification](nsqhs-discovery-qualification-20261025.md); do not duplicate
acquisition or relabel a fixed-PDF success as full-corpus completeness.

## Bounded evidence workflow — local technical fixture

The [validator](../scripts/ppg_accreditation_contract.py) reuses the existing
standards hierarchy validator. The portable fictional graph demonstrates:

- One scope-selected review context without a mandatory fake accreditation cycle.
- Three source-bound requirement nodes, a fictional policy version and audit version.
- One evidence version mapped to two requirements, with separate rationales/locators.
- Unknown applicability/outcome and an editable narrative; links cannot mark a requirement met.
- Refusal of duplicate keys/codes within an edition, dangling/cyclic/cross-edition parents,
  source-edition mismatch, scope mismatch, unreferenced assessment mappings and acceptance transfer.
- Deduplicated evidence-change leads; a frozen graph preserves old narrative after working edits.

A decision reference is only a presence check; actor identity, authority and
substantive judgement are not verified. No actual denied-access/restricted-title
readback, native persistence, native request workflow, snapshot-file retention,
cycle membership or accreditation rating vocabulary is qualified by this fixture.
Official guidance/local expectations, currency rules and accountability need AC-10.

Run from the repository root using the verified repo-local Python **3.15.1**:

```sh
.venv/bin/python -m scripts.ppg_accreditation_contract \
  --graph tests/fixtures/accreditation/minimal-graph.json \
  --output .local/accreditation-example-new
```

The output contains private `validation.json` and `snapshot.json`; an existing
output directory is refused. It performs no network calls, native writes, messages
or decisions. For the source ledger, use `scripts.ppg_accreditation_register` with
`--pdf`, `--catalogue` and a new `--output` directory. Source text stays private.

## Evidence and remaining work — historical first-slice snapshot

Private evidence is under `.local/accreditation-foundation-20261025/`:
`native-contract-proof.json`, `register-v1/`, `workflow-v1/`, fixture proof and
recovery manifest/archive. A deterministic re-extraction and fixture replay are
checked separately from actual native recovery. The focused contract/register and
existing standards tests pass on Python 3.15.1; no premium connector/dependency,
new consent, permission change or schedule is required.

This section's next-work paragraph describes the initial snapshot only. Its
source, normative ledger, native schema and register work was later completed as
documented in the milestone reports below; do not use this paragraph as current
status.

## 25 October source baseline and native navigation refresh

This dated source-baseline note is superseded by [AC-03 collection reconciliation](nsqhs-source-collection-reconciliation-20261025.md), [AC-04 normative reconciliation](nsqhs-normative-reconciliation-20261025.md) and [AC-05 native register population](nsqhs-native-register-population-20261025.md). Those later reports establish source accounting, all 533 expected normative nodes, and native persistence/navigation for the pinned edition. Their exact-scope limitations remain documented in each report.

## 25 October bounded workflow / AC-16 gate

[The acceptance-gate record](nsqhs-acceptance-milestone-20261025.md) is updated with the subsequent native evidence. The original local-only run remains historical; it is superseded for the selected synthetic case by [native evidence and assessment pilot](nsqhs-native-evidence-assessment-pilot-20261025.md) and [native access and isolated recovery](nsqhs-native-access-isolated-recovery-20261025.md). AC-16 remains unaccepted because broader workflow, user-specific restricted access, complete native source-history recovery, change/snapshot behavior and human acceptance are not qualified.
