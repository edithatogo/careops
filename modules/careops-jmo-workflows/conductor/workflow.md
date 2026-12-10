# Project workflow

## Choose and record the work

Read the project context and the active track through the Conductor index. Check the actual checkout, worktree and owner before changing shared files or targets. Mark the owned task in progress in the track plan. Keep proposed features in the MVP backlog until they have an agreed scope and evidence. Use the skill map to load the guidance for the work in hand. [Project index](index.md) · [Skills](skills.md) · [Tracks](tracks.md)

Keep the work small enough to verify at its normal entry point. For a behaviour change, capture a failing case, make the focused change and rerun the relevant tests. Use existing source and test paths. Record platform choices, connector licensing and affected roles when the implementation changes them. The campaign flow already reaches eight action levels. Consider splitting reusable behaviour within the solution before adding another stage. [Code style](code_styleguides/general.md) · [Power Automate limits](https://learn.microsoft.com/en-us/power-automate/limits-and-config)

## Run the local development checks

Use the existing repo-local environment. For a new checkout, create it from a qualified local Python 3.15.1 interpreter and install the pinned fixture dependency. Confirm the executable's version and the installed PAC version.

```sh
uv venv --offline --python 3.15.1 .local/venv
.local/venv/bin/python --version
uv pip install --python .local/venv/bin/python -r tests/requirements.txt
pac help
```

Run only the affected tests during edits. An unchanged candidate can be replayed without repacking. Use a fresh ignored directory for a source or package milestone. The private capture and ALM baseline are build inputs. [Latest solution evidence](tracks/forms_intake_20261126/case-handoffs.md)

```sh
JMO_TEST_ZIP=.private/alm/v0.4.0.0/JMORecruitmentBootstrap_0_4_0_0.zip \
  .local/venv/bin/python -m unittest tests.test_intake.IntakeTests.test_confirmed_link_forms_first_keeps_one_case
.local/venv/bin/python -m tests.rehearse --output .local/rehearsal-example
ruff check intake tests
ruff format --check --line-length 108 intake tests
```

Aim for more than 80% statement coverage of new code at a coherent implementation milestone. Keep first failures visible. Use the assembled package for a full intake rehearsal. Read back the stored application ID, revision, source links and exception or task records after replay and recovery. A source or diagram-only edit can reuse unchanged package and runtime evidence. [Local acceptance cases](tracks/forms_intake_20261126/spec.md#acceptance-examples)

## Build and qualify the solution

PAC packs and unpacks source and generates target settings. Check component identity, workflow state, bindings and package contents. Use the Power Automate plugin's offline validator for changed definitions where available. Keep the ZIP fingerprint, tool versions, test scope and results in the private catalogue. Reconcile warnings against what the validator actually examined. [PAC solution commands](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution) · [Test cloud flows](https://learn.microsoft.com/en-us/power-automate/guidance/coding-guidelines/test-cloud-flows)

For an authorised connected exercise, read the exact environment and resource identity, permissions, list and column schema, form subscription and connection references. Qualify the intended operation before a write. Use CLI for Microsoft 365 for supported SharePoint operations and PAC or FlowAgent for their supported workloads. Use the Codex internal browser for a required UI step or human sign-in. Keep retries bounded and read back uncertain writes before another mutation. Preserve the earlier binding and edition for recovery.

Record the native saved state separately from an actual run and what it changed. Test role access through both the intended interface and direct URLs. Release, sending, activation, production support actions and human acceptance follow the applicable user and case authority.

For native releases, retain the local pack and Dataverse exports as separate files. Run the repository comparison against each export and select the managed flag for the distribution package. Compare all process IDs, definitions, connector references and variables, then read the saved states in the test environment. The current release contains a worked example of initial installation and managed update. [Release verification command](../intake/verify_release.py) · [Recruitment release](tracks/forms_intake_20261126/recruitment.md)

## Check documents and process evidence

Maintain the source-to-artefact catalogue for substantive design editions. Record edition, date basis, provenance, location and fingerprint. Run CiteWeft extraction, Sourceright source checking, AuthenText review and scoped repo-local Textstat on saved substantive prose. Reconcile ordinary Markdown links and source passages when the tools leave them unresolved. Reuse evidence for exact unchanged files. [Product guidelines](product-guidelines.md) · [Skill routes](skills.md)

For BPMN changes, validate the XML with the OMG schemas, trace affected nodes to the source and check the rendered diagram. For maintained structured documents, evaluate the preferred SharePoint route and verify the saved document with its applicable format and layout checks. Link the evidence to the decision or handoff that uses it. [Stack](tech-stack.md)

## Close the owned task

Check the changed files against the request and the track acceptance cases. Record the actual result and remaining gaps in the plan. Commit the owned source separately when it helps trace behaviour and attach the task summary in Git Notes. Record the commit in the plan and keep ordinary hooks enabled. Verify the catalogue paths and final hashes. Reuse earlier proof for an unchanged edition.

Mark a phase complete when its required evidence exists. Record a human checkpoint when the phase calls for role, policy or operational acceptance. Routine local changes can close with their own verification while the broader phase remains open. [Track status](tracks.md)
