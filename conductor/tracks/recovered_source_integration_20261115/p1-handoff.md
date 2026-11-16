# P1 reconciliation and bounded owner handoff

**16 November 2026, Australia/Brisbane.** Fresh artifact reconstruction,
source/main/owner comparison and an executable evidence verifier are implemented.
Application source imports, receiving-owner acceptance, protected integration and
native/operational qualification remain pending.

The sole shared integrator is coordinator
`6af804a0-2e6c-83ec-b207-9e72c38da276` / [PR334](https://github.com/edithatogo/careops/pull/334).
This P1 change is stacked on the unchanged [PR337](https://github.com/edithatogo/careops/pull/337)
P0 head. Existing #304, #305, #313 and module owners retain their scopes. A
prepared packet is a request for that owner's decision; it is not acceptance or
authority to start an unowned runtime implementation.

## What has been implemented

- [Source manifest](source-manifest.json): all **20 supplied instances / 16
  distinct artifacts** have exact size and SHA-256 identities. The three missing
  later ZIP hashes are now recorded. All supplied instances were read and
  verified in this pass, including duplicate aliases.
- [P1 reconciliation](p1-reconciliation.json): all **191 latest-source/main
  exceptions**, including **73 post-root changed paths**, have exact blob,
  SHA-256 and mode identities; rights context; a recorded admission hold;
  proposed owner/destination or explicit owner hold; missing evidence; and
  comparisons with **11 pinned owner heads**. The 73 are a subset of the 191.
- [Evidence verifier](tools/verify_p1.py): validates the record/manifest binding,
  all supplied artifact instances and actual local Git objects. It recomputes
  the complete exception set, root-to-tip coverage and sparse owner differences.
  A fabricated smaller record cannot pass merely by reducing its declared count.
- [Independent tests](tests/test_verify_p1.py): fictional artifact bytes and two
  temporary Git histories exercise missing/corrupt inputs, stale owner refs,
  omitted paths, tag/commit confusion and invented admission/completion claims.
  No recovered application source is imported or executed by these tests.

Raw archives and recovered Git objects remain in isolated private stores with no
network remotes. Only metadata, derived findings and newly written verification
code/tests are proposed for publication. The artifact manifest and P0 ledger
preserve earlier evidence without presenting old receipts as fresh execution.

## Exact reconstruction and comparison

| Identity | Value |
| --- | --- |
| Receiving main | `11f5b224fdd0263cc9ec7f27441231eb72674a24` |
| Receiving main tree | `88943cf0cc0a4db6f74f28b341d456ed8e2cb6a1` |
| Preserved P0 / PR337 head | `cbb2bcc7a02d04ba8950ed67b5457289a249ba1f` |
| Recovered snapshot root | `6b819d90891ad368415942ed0987c8dcb54c9383` |
| Latest v0.7.1 source commit | `b356e39f1b7e290d938b6b7c5c2ccb80010d4048` |
| Latest source tree | `51cd16ba6a579de7522ccd5e9c578c0b515e3075` |
| v0.7.1 annotated tag object | `a959a2cdbd2d4236221119e3698c984f8462e54d` |

Full v0.7.0 → incremental v0.7.1 and full v0.6.0 → incremental v0.7.0 →
incremental v0.7.1 independently reconstruct that tip. Both stores pass
`git fsck --full --strict`. Six bundles pass verification in the reconstructed
stores, including v0.5.0 once its prerequisite is available. The chain has
**25 commits, 24 after its snapshot root**. The advertised full-v0.7.0 `master`
is two commits behind the selected tip. Original pre-snapshot history and the
objects behind external gitlinks remain unresolved.

All three later ZIPs pass CRC and exact path parity with their release trees.
v0.6.0 has 4,152 regular files; v0.7.0/v0.7.1 have 4,157. Each ZIP has exactly
28 CRLF-only differences and no other byte differences. Release inventories
match their Git entries, including three external gitlinks.

| Latest v0.7.1 versus main | Paths |
| --- | ---: |
| Same path and content blob | 3,966 |
| Same path, different content blob | 30 |
| Source path absent from main | 161 |
| Total source regular files | 4,157 |
| Main-only regular paths | 449 |
| Shared paths with different Git modes | 3,972 |
| Identical-content paths with different modes | 3,942 |

Current files and modes remain controlling. No archive tree replacement, blanket
chmod, historical lock replay or automatic legacy-directory rename is admitted.

None of the **73 post-root source blobs** occurs anywhere in the 11 inspected
owner trees. Across all 191 exceptions, **54 source blobs** occur in an owner
tree, all also in PR314; this does not establish precedence over maintained main.
The **20 P0 tooling files and 14 P0 legacy planning files** match PR314 exactly.
That last observation applies to the P0 updated snapshots: the latest recovered
legacy index has changed and is not an identical match.

The machine record stores each full owner commit/tree. The inspected scopes are:

| Existing PR | Retained responsibility and boundary |
| --- | --- |
| #304 / #305 | Standard core/source migration and catalogue design; conflicting heads need their owners' reconciliation. |
| #313 | Engineering frontier and execution evidence; receives proposed gate-reporting review. |
| #314 | Historical workforce application and tooling source; useful capabilities go through maintained MJP authority. |
| #319 | RIMS bibliometrics; equipment/consumer acquisition ownership is not established. |
| #326 | Registration assurance; original unlicensed archive remains excluded. |
| #330 | Three independent qualification test files; no transfer of source or shared integration ownership. |
| #331 | Process EML changes within its existing four-file scope. |
| #332 | Decisions packet qualification; reporting ownership is not established by this adjacent scope. |
| #333 | Finance VMO reporting; authoritative generic Metrics ownership is not established. |
| #334 | Sole shared integrator; existing four-file shared/security correction stays in that lane. |

## Rights, privacy and semantic admission

All **191 recovered-source imports remain held**. The record attaches **21
distinct nearest licence/notice/provenance contexts** across the exceptions,
with exact source identities. Apache/MIT declaration signals are evidence of a
declaration, not proof of original authorship, redistribution permission or
approval of source documents/data. MJP-002/MJP-005 rights holds remain intact.
Selected third-party tooling still needs independent upstream licence/parity
verification. No historical licence evidence has been rewritten.

The pinned current-main content checker screened all 191 exceptions with an
empty approval map and returned **zero pattern findings**. This limited screen
does not grant privacy admission, clear complete Git history or override the
failing hosted security gates. Qualification fixtures remain synthetic only;
caller-provided synthetic labels do not themselves establish provenance.

Fresh static inspection identified the following admission obligations. These
are findings from source inspection, not executed application test results:

| Finding | Required owner decision and qualification |
| --- | --- |
| P1-S01: missing/unknown fatigue activation can pass; reporter similarly overstates status | Define closed permitted states and required evidence; test missing, empty, whitespace, unknown, unassigned and unauthorized states. |
| P1-S02: synthetic source labels are caller-controlled | Bind admitted fixture/input identity to the evidence; reject absent, mismatched and forged provenance. |
| P1-S03–S05: duplicate rows overwrite, calendar gaps count as consecutive, numerical validation is incomplete | Choose duplicate semantics, period adjacency/missingness and finite numerical/threshold domains; test useful positive cases and all refusal boundaries. |
| P1-S06: notification state inferred from names, substrings and aggregate counts | Check exact per-flow inventory and disabled states in source; native enforcement remains separately owned. |
| P1-S07: Trove/Graph admission records contain no collector | Preserve design-only/deferred status until an owned implementation is selected and qualified. |
| P1-S08: declaration role matching accepts actor prefixes | Select the COI/outside-work business authority; use an exact-role contract and independent empty/partial/unauthorized actor cases. |
| P1-S09: reporting depends on absent Metrics and can search ancestors without a bound | Resolve the authoritative metric contract, standalone termination/fallback and completeness semantics for unknown metrics. |
| P1-S10: weekly threshold language versus monthly observations | Data/policy authority must resolve units and time basis before any runtime or operational interpretation. |

The archived changed tests contain **170 declared test functions in 13 files**;
**zero archived application tests were executed**. Historical test totals are
retained as history and do not establish current Python 3.15.1 qualification.

## Bounded P2–P5 handoff

All rows require exact-source rights/public admission, receiving-owner
acknowledgment, independently reviewed positive/negative qualification under the
current pinned runtime, current-head checks and receiving-main readback. The
record's `source_paths` gives each packet's exact file boundary. Counts below
refer to latest-source exceptions; P0 tooling matches are separately labelled.

### Prepared for existing owner decisions

| Packet / path count | Existing route | First bounded action and exit evidence |
| --- | --- | --- |
| P2-CATALOGUE / 7 | #304 and #305 | Compare schema, seed, maintenance definition, generator, validator, tests and README against the native SharePoint design. Regenerate the historical 32-entry seed from admitted source; prove stable identity, duplicate/dangling-reference rejection and core operation without optional providers. No CKAN runtime or native M0–M4 completion claim. |
| P4-LEGACY-MJP / 96 | #314 through maintained MJP track; consult independent #330 lane | Select useful capabilities and resolve MJP-002/MJP-005 first. Reconcile current clean-room negotiation/version/CAS contracts; review 81 tentative app-path mappings individually, retaining existing source. Source tests and native import/render/authority acceptance remain distinct. |
| P5-TOOLING / 7 latest exceptions plus 20 P0 matches | #314 | Select useful files already in its branch; verify upstream notices, selected file parity and bootstrap side effects. Preserve optionality. No host installation, instruction takeover or automatic publication of third-party material. |
| P5-GATE-REPORTING / 2 | #313 | Reconcile the reporter and its tests with existing engineering contracts. Address P1-S01/S06 before admission; preserve the distinction between reporting, executed source qualification and native enforcement. |

### Held until the receiving lane is established

These are precise candidate work boundaries, not new assignments to adjacent
owners. The coordinator must confirm the receiving authority and acknowledgment
before implementation begins.

| Packet / path count | Required receiving authority | First bounded action after acceptance |
| --- | --- | --- |
| P3-METRICS / 7 | Authoritative metric owner | Agree identifiers, units, denominators, periods and optional consumer bindings; qualify dictionary/validator before dependent reporting. |
| P3-INCIDENTS / 5 | Existing Incidents maintainer confirmation | Reconcile safety inputs, scorecard and committee-pack source with admitted metric identities; test missing/invalid/time-window cases. |
| P3-DECLARATIONS / 4 | COI/outside-work Decisions/governance and workforce-policy owner | Define scope and exact-role authority. Consult #326 for identity/credentialing and #332 for meeting-level conflict boundaries; neither automatically receives the module. |
| P3-TRAINEE / 7 | Progression/competency authority | Select maintained destination and evidence lifecycle; test invalid progression, missing evidence and review requirements. |
| P3-WORKED-HOURS / 3 | Workforce data and policy authority | Resolve units, periods, missingness, catalogue/privacy admission and optional consumers while preserving feed/model ownership. A policy template is not approved policy. |
| P3-DECISIONS-REPORTING / 3 | Existing Decisions/Clinical Hub reporting owner | Resolve Metrics dependency and P1-S09; qualify deterministic generation, measure grain and standalone fallback. Consult #304/#332/#333 only within their scopes. |
| P4-FATIGUE / 6 | Source-data, policy and privacy authority | Resolve P1-S01–S05/S10 in a synthetic candidate. Qualification must establish refusal and useful allowed behaviour before source admission. |
| P5-VERTICALS / 9 | RIMS/portfolio vertical authority and named N09 architect | Agree equipment/consumer field use, identity, minimisation and contract versions. N09 currently says its architect is to be named. Trove/Graph acquisition remains deferred. |

The remaining **35 exceptions** are P6 reconciliation evidence: **23 shared
records** and **12 maintained-module records**. PR334 coordinates their delivery
to existing shared, PPG, Workforce BI and Clinical Hub owners; it does not acquire
their module authority. Regenerate accepted inventories/locks/status records
from current source instead of copying archived records or modes.

## Exact-head CI dependency and coordinator handoff

PR337 head `cbb2bcc7a02d04ba8950ed67b5457289a249ba1f` was tested through merge
`0e697c94a5e3e60cb10167e5ed2161ca27d284f0`, whose tree equals the PR head tree.
The inspected result is **31 success, 3 failure, 3 skipped**. The failures are
Privacy and secrets, security / Shared source security, and the aggregate
Security gate. The shared failure occurs during full-history scanning; this is
not evidence that the configuration-fuzz tests themselves failed.

The actual [Privacy job](https://github.com/edithatogo/careops/actions/runs/43708273411/job/132794046640)
reports five `generic-api-key` findings in the existing
`modules/careops-process/tests/test_email_observation.py`:

- `6cf02b316262f3029aad9f05e112bd2cf40554ae`: lines 17 and 70.
- `ca20fbb7c08b9f2c4d235b2ea959b8a2a8bd54a1`: lines 17, 68 and 119.

Matched values are not reproduced. These are pre-existing descendant commits on
other fetched refs, not ancestors of receiving main; the scans use all-ref
history. The [shared job](https://github.com/edithatogo/careops/actions/runs/43708273704/job/132794048260)
reports five findings without individual identities, so association with the
Privacy list is an inference. PR337 changed neither that source nor the shared
scanner configuration. Its changed-content check and 13 privacy tests passed
before the full-history failure.

PR334 head `ddc934eb29b3cf345e05326151752dcf798e6bf0` has a separate
[shared-security result](https://github.com/edithatogo/careops/actions/runs/43651767224/job/132626299883)
and [Privacy result](https://github.com/edithatogo/careops/actions/runs/43651767114/job/132621592563).
Actual logs show original positives detected, exact reviewed cases accepted,
fresh-commit copies still rejected, then the full-history scan passing. All six
required contexts passed at that head. PR334 remains draft and unmerged; those
results do not transfer to PR337 or P1.

The sanitized exact-head dependency was delivered to the sole integrator in
[the PR334 handoff](https://github.com/edithatogo/careops/pull/334#issuecomment-6903394546).
The coordinator chooses the coherent integration route and reruns its own
candidate. P1 copies no shared fix, adds no scanner exceptions, weakens no gate
and claims no receiving-owner acceptance.

## Reproduce the bounded checks

Use the exact `.python-version` through a repository-local virtual environment.
Do not fetch private recovery objects into the public clone. The full evidence
command below uses local locations supplied by an authorized custodian:

```sh
.venv-careops-ci/bin/python conductor/tracks/recovered_source_integration_20261115/tools/verify_p1.py \
  --artifact-root "$P1_FIRST_INPUT_DIRECTORY" \
  --artifact-root "$P1_SECOND_INPUT_DIRECTORY" \
  --archive-git "$P1_PRIVATE_ARCHIVE_STORE" \
  --public-git .
```

Populate `refs/remotes/origin/pr/<number>` from current public PR heads and
refresh `origin/main` before the Git comparison. An advanced main or owner ref
fails verification until the evidence is reconciled. The command never fetches,
copies recovered objects, alters Git refs or executes archived source.

Without optional local inputs, the tool reports record consistency only and
explicitly reports Git comparison as `not_run`. It must not be described as a
fresh source reconstruction. Independent synthetic verifier tests run with:

```sh
.venv-careops-ci/bin/python portfolio-scripts/run_tests.py \
  --runner unittest --mode focused \
  --tests-root conductor/tracks/recovered_source_integration_20261115/tests \
  test_verify_p1.py
```

Fresh local execution verified all **20 instances**, the complete **191-path**
comparison and all **11 owner heads**. **47 focused tests passed, zero skipped**.
An independent review exposed ten evidence-tampering cases in the initial
implementation; the corrected verifier rejects all ten while the authentic
record still passes. The checks bind packet membership/admission, destination
paths, rights identities, screening summaries and actual owner/mode counts.

The [first PR338 hosted receipt](https://github.com/edithatogo/careops/pull/338#issuecomment-6903985663)
preserves three new source-security findings in the initial verifier/test code,
separately from the inherited Process history findings. The follow-up uses
Git's native object-ID calculation for fictional fixtures, a fixed Git executable
with an explicit read-operation set in the verifier, and an enforced temporary
repository boundary for fixture mutations. Git protocol identities retain their
original format; independent content evidence continues to use SHA-256. Added
negative tests reject write/network operations and outside-fixture mutation.
No scanner suppression, shared review-policy or gate change is included.

The verifier checks identities and record consistency. It does not re-execute
the separately evidenced bundle reconstruction, ZIP-parity or privacy-screening
workflows, and it cannot authenticate a human owner's acceptance. Those limits
remain explicit even when artifact/Git verification passes.

The P1 PR is the receipt location for independent review and publication/check
results tied to the exact candidate. This document does not imply those gates
have passed before the receipts exist.

## Receiving-main and completion gate

Receiving main was re-read at the pinned `11f5b224...` head. PR337 and PR334 remain
unmerged. This handoff claims completed reconstruction/comparison and implemented
verification tooling only. No recovered application source, runtime integration,
native deployment or operational completion is claimed.

Before any integration claim, the sole coordinator must obtain the required
independent review, resolve the shared CI dependency, require all current-head
protected checks, and verify the resulting receiving-main tree, inventory and
source pointers after merge. Preserve recoverable originals and the exact
preimage; a later withdrawal uses a reviewed source revert, with native records
and operational recovery remaining with their existing owners.
