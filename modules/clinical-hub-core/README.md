# Committees (formerly Clinical Hub Core)

Current source home: `edithatogo/careops`, `modules/clinical-hub-core`.
See [migration and continuity](MIGRATION.md). This supersedes older child-repository development directions below.

Reusable committee and meeting-management development tools for Power Platform and Microsoft 365.
Clinical Hub is one configurable instance. Eight NSQHS second-edition starter designs
reuse the existing review-only compiler, templates and flow catalogue. The stable
legacy capability ID, path, package names and native identities remain compatible.
Starter designs are not adopted terms of reference, actual authority or evidence
of accreditation. See the official NSQHS standards at
https://www.safetyandquality.gov.au/national-standards/nsqhs-standards.
This source-only repository contains fictional tests and no deployed application,
tenant bindings, meeting records or credentials. Its Git history starts fresh.

## Included capabilities

- Agenda review transitions, source/version validation and linked-paper preflight.
- Editable agenda/minutes development fixtures with overwrite protection.
- Transcript/candidate contracts and reviewed-outcome previews.
- Carry-forward source adapters and operator-input builders.
- Calendar comparison, configuration and portable flow-definition builders.
- Solution-package validation and explicit site-binding portability candidates.

Python utilities are development and verification tools. Ongoing meeting operation
belongs in Power Platform/Microsoft 365. Prefer maintained Word templates with the
selected SharePoint library-column route; local document utilities support
one-time preparation and testing, not a hosted replacement runtime.

## Setup and checks

The current qualified baseline is Python 3.15.1. Evaluate newer development
runtimes in isolation before changing `.python-version` and the hash lock:

```sh
uv python install 3.15.1
uv venv --python 3.15.1 .venv-ci
uv pip sync --python .venv-ci/bin/python --require-hashes requirements-dev.lock
make ci audit
# CareOps root CI owns publication/security checks; preserve its hooks.
# Use scripts/install_hooks.sh only for an independent standalone checkout.
```

Install Gitleaks 8.30.1 before committing or pushing. The hooks scan staged source
and history. CI repeats source validation, tests, bounded Hypothesis property
fuzzing, secret scanning and dependency auditing without tenant credentials.
`make fuzz` runs just the fuzz target. Renovate proposes dependency updates without
automerging them. No automated tenant deployment is configured.

See [the implementation plan](conductor/implementation-plan.md) and
[tool routing](conductor/tool-routing.md). Required deployment inputs must be supplied
privately and qualified for the selected operation. Tests are not proof of a native
flow deployment, licence, access permission or authority to distribute records.
For mailbox retrieval through an existing connection, see the
[CLI-managed Outlook connector route](conductor/outlook-connector-cli.md).

## Checking a downloaded source archive

The manual source-package workflow distributes committed source and an SPDX file
SBOM, without Git history or a bundled Python runtime. Before extraction, verify
the archive's provenance and SBOM attestations against this repository and the
source-release workflow. Compare the extracted files with the SBOM checksums;
`release.json` identifies the packaged commit, which may differ from current main.
Before trusting the separately downloaded `source.spdx.json`, check that it agrees
with the signed SPDX predicate returned by verification (`--format json`).

From the downloaded artifact directory, these commands verify the two signed
claims for the archive before extraction:

```sh
gh attestation verify clinical-hub-core.tar --repo edithatogo/careops \
  --signer-workflow edithatogo/careops/.github/workflows/clinical-hub-release.yml
gh attestation verify clinical-hub-core.tar --repo edithatogo/careops \
  --signer-workflow edithatogo/careops/.github/workflows/clinical-hub-release.yml \
  --predicate-type https://spdx.dev/Document
```

After extraction, run the first three setup commands above to install the selected
Python, create `.venv-ci` and sync the hash lock. Then run `make test audit` from
the extracted source root. This checks the offline
suite and declared dependencies without creating a Git repository. Fixture tests
that exercise Git create their own disposable repositories; Git must be installed.

`make ci`, `make validate`, commit hooks and `make secrets` inspect a Git index or
history and belong in a real checkout. Do not initialise an archive as a new
repository just to claim committed-source validation. An archive's own allowlist
does not replace verified provenance, checksum inspection or the checkout's
source/security gates. Keep `make ci audit` for development and PR qualification.

## Private working material

Operational records and the original repository history are intentionally absent.
Do not copy private files or historical commits into this repository. Preserve
working operational copies separately. `PUBLIC_SOURCE_FILES.json` lists the initial
reviewed source import; new files require the same source-only checks.

## Canonical development and migration

All new Clinical Hub source development uses this repository. The archived private
predecessor is retained as recovery evidence, not a second development remote.
No private history, operational evidence, real-content records or binaries were
merged. The external ignored `.private-workspace/` retains every prior work item,
uncommitted file and native receipt. The ignored `private/` link exposes the same
operational evidence without copying it into public source.

See [migration and active work](conductor/canonical-migration.md) for continuity,
qualification limits and recovery. Public helpers and Office Script fixtures are
fictional maker tools; native bindings and deployed identities remain private.

## Reconciled meeting capability

Selected-register adapters, preparation carry-forward, aggregate feedback and
source-only write-lifecycle guards are integrated with the existing meeting
helpers. See [historical dispositions and connected verification](conductor/historical-integration.md).
The domain suite includes the connected fictional meeting cycle and independent
DDMS/recovery boundaries. Private operational prerequisites retain their own scope.

## Current project-owned source licence

Project-owned source uses the included [Apache-2.0 licence](LICENSE) and
[notice](NOTICE). Original migration/provenance records retain their dated
meaning. External documents, private evidence and third-party components retain
their own rights; this does not authorise their redistribution or native use.

## Executive correspondence

Use the [correspondence guide](conductor/correspondence-operations.md) for the
existing-log capture/review pattern and selected linked Basic Planner actions.
Source compilers default to Stopped/disabled. Deployment authority, actual
connections and operational evidence are separate private records. The optional
selected task never automatically closes its correspondence.

## Multi-forum reuse (source-only)

Use `scripts/meeting_blueprints.py::compile_meeting_portfolio` to compile a deterministic review-only catalogue of independently named meeting forums. A forum can share Word templates and one authoritative Decisions register with other forums without sharing its namespace. It rejects unknown/premium capabilities and does not create native Lists, flows, decisions, tasks, minutes or approvals. Existing `forum_configuration.resolve` remains the richer effective-dated profile/occurrence preparation contract. Native multi-forum configuration, one Decisions standard provider and runtime qualification are tracked at [portfolio Conductor](../../conductor/tracks/reusable_meeting_system_20261110/index.md).

### SharePoint Decisions read-admission candidate

`scripts/sharepoint_decisions_reader.py` verifies **pre-normalised** multi-page SharePoint register snapshots before the existing read-only Decisions projection. It is a pure source component and does not fetch native records or check actual permissions. A separately qualified Power Automate Standard-connector adapter and native multi-forum acceptance remain pending. Do not deploy the local compiler as a hosted business runtime or infer that any meeting, action or decision has been authorised. [Implementation/evidence track](../../conductor/tracks/reusable_meeting_system_20261110/plan.md).

### Native Standard SharePoint read-flow candidate (11 November)

`scripts/sharepoint_decisions_flow.py::build` compiles a **Stopped, disabled, manual-trigger Power Automate** flow using the **Standard SharePoint GetItems connector** and native pagination. It validates an exact, privately selected site/List/view/connection and internal-column mapping. Its only successful output is a non-authoritative, read-only Select projection; it does not write, send emails, use premium connectors or run Python in production. This is committed WDL source, not a deployed connector. The [Conductor native commissioning record](../../conductor/tracks/reusable_meeting_system_20261110/native-sharepoint-getitems.md) specifies actual PAC packing, source/permission/ETag/pagination readback and two-forum runtime acceptance that remain to be done.
