# Clinician onboarding staff handoff

The fictional staff rehearsal connects the four Ahpra and Google requests to the two saved onboarding flows. The workforce view shows the current task and review receipt for each check, links the saved PDF versions and lists open screening exceptions. Staff provide the findings, and workforce retains the appointment decision. [1]

## Run the staff rehearsal

From the JMO onboarding worktree, use the repo-local Python 3.15.1 environment and the verified onboarding and developer casework ZIPs. The local service seeds one fictional case. The identity switch exercises assigned reviewers, workforce, the evidence custodian and a staff member without a case grant.

```sh
.local/venv/bin/python -m tests.rehearse_onboarding_staff \
  --onboarding-zip .local/clinician-onboarding-1.0.0.4/JMOClinicianOnboarding_1_0_0_4.zip \
  --casework-zip "$JMO_CASEWORK_ZIP"
```

Open the printed loopback address in the Codex internal browser. Workforce opens the two tasks. Each reviewer selects the corresponding fictional identity, opens the saved PDFs and records a finding. The workforce view confirms the resulting receipt and any referral against that case. The evidence custodian can simulate a PDF replacement and advance the affected edition while retaining the original receipt and PDF history.

## Map the six pilot resources

The offline mapper checks the saved IDs and same-site readbacks for the four candidate lists. The worksheet preserves the versioning and access observations and identifies the fields that need adding or reconciling. The saved custodian control still needs direct checks from approved staff identities. [2]

| Role in the flows | Candidate resource | Required work |
| --- | --- | --- |
| Staff requests | JMO Pilot CaseRequests | Add the plain-text ScreeningPayload column and qualify the saved author and own-item behaviour. |
| Case and edition | JMO Pilot Applications | Add the role reference, claims edition and both evidence editions. Verify the CaseReference index. |
| Reviewer authority | JMO Pilot CaseGrants | Confirm reviewer and workforce grants for the named case, service and effective period. |
| Review receipts | JMO Pilot Screening Receipts | Confirm or provision the versioned list with a required, indexed, unique IntakeKey. |
| Exceptions | JMO Pilot Reviews | Verify the CaseReference index and the existing unique key and closure fields. |
| PDF evidence | JMO Pilot Screening Evidence | Confirm or provision the restricted, versioned library with capture and case metadata. |

```sh
.local/venv/bin/python -m clinician_onboarding.handoff \
  --capture "$JMO_BINDING_CAPTURE" \
  --out .local/onboarding-staff-target-map
```

The Medical Workforce lead approves case-specific reviewer grants. The Clinical Hub site custodian enters and maintains the approved grants. The JMO workforce case custodian advances the affected evidence edition after a PDF changes. The other check keeps its current edition. Direct access to each resource needs its own check. [2]

## Close an exception

An officer with the current workforce grant submits the existing Workforce close request with the exact review key and a reason. The screen checks the displayed version before submission. The saved casework flow reads the current ETag and uses a version-checked write. The rehearsal displays Closed after it reads back the saved resolution, actor and authority. A policy denial or a conflicting edit leaves the exception open in the local replay. [3]

The saved onboarding and developer casework flows were exercised against a fictional SharePoint store. Connected acceptance needs the exact six bindings, approved role identities, actual field and file-version readbacks and confirmation of the SharePoint HTTP action used for closure. The earlier selection-sheet action denial is evidence for that flow. [2] [4]

## References

[1] [Clinician onboarding workflow and evidence contract](README.md).

[2] [Clinical Hub pilot resource and role readback](../conductor/tracks/forms_intake_20261126/canvas-pilot.md).

[3] [Version-checked workforce exception closure](../intake/casework.py).

[4] [JMO plan and selection-sheet connector policy observation](../conductor/tracks/forms_intake_20261126/plan.md).
