# Clinician onboarding checks

The local `JMOClinicianOnboarding` 1.0.0.4 package contains two cloud flows in Draft/Off state. The package leaves the SharePoint connection and environment variable blank. Both flows use the existing JMO case reference and staff authority pattern. [1]

| Flow | Staff submit | Flow records |
| --- | --- | --- |
| JMO Ahpra registration verification | A review of the matched registration entry, with one dated, versioned PDF under the approved procedure. The reviewer records the identity, current status, category, qualifications and compatibility of conditions with the proposed role. [2] | A task and review receipt for the exact claim and evidence editions. An incomplete or discrepant finding can be recorded for workforce follow-up, including an unavailable PDF. |
| JMO Google results review | The query, locale, checked time and one versioned PDF per numbered Google results page. A reviewer records the significance of any leads after checking the relevant sources. | A task and review receipt. The pilot records a finding of no role-relevant issue only after the reviewer attests to reviewing all five distinct pages. Fewer pages or a blocked capture can be recorded with a reason and referred. |

The flows open tasks, check staff authority, reconcile saved evidence references and record human findings. Staff perform the lookups, print the source pages and review their contents. The offline case readback combines both reviews and open exceptions for the current role and editions. The existing workforce process owns the appointment decision.

## Request and evidence contract

The generated `sharepoint-contract.json` lists the fields for the same-site request, case, grant, review receipt and exception lists and the versioned PDF library. Reuse the JMO request, application, grants and Reviews lists where their restricted access matches the pilot. [1]

Create one staff request row for each action. Set its title to the case reference and its action to `onboarding-ahpra-start`, `onboarding-ahpra-review`, `onboarding-google-start` or `onboarding-google-review`. The plain-text `ScreeningPayload` holds the proposed role, claims edition and evidence edition. A review adds the check-specific finding and PDF references. The fictional walkthrough contains saved examples of all four requests.

The flow confirms the original saved request and author. A workforce grant can open a task. A case-specific registration or screening reviewer grant is needed to record the respective review. Each PDF must match the case, role, claims and evidence editions, capture reference and page number. The file must have content and its version must match the request on readback.

The receipt and exception lists require unique, indexed `IntakeKey` values. A replay reuses a matching receipt. Simultaneous requests are reconciled to the first committed review. The flow creates a work item when a competing review or an incomplete write needs attention. Prior versions remain available for review. A change to the case or evidence requires a new edition.

## Build and rehearse locally

Use the repo-local Python 3.15.1 environment, the pinned fixture dependency from `tests/requirements.txt` and the qualified PAC executable. Use a fresh output directory. The build runs the local PAC solution pack, unpack and create-settings commands. [3]

```sh
.local/venv/bin/python --version
.local/venv/bin/python -m clinician_onboarding.build --pac "$JMO_PAC" --out .local/onboarding-pilot
JMO_ONBOARDING_ZIP=.local/onboarding-pilot/JMOClinicianOnboarding_1_0_0_1.zip \
JMO_ONBOARDING_EXAMPLE=.local/onboarding-pilot/fictional-walkthrough \
.local/venv/bin/python -m unittest -v tests.test_clinician_onboarding
```

The test command runs the WDL read from the ZIP through the local SharePoint fixture. It uses SQLite to verify unique writes and saved receipts. It exercises competing reviews, a lost reply after a write, changed case or file versions, incomplete Google captures and staff without the required grant. The walkthrough saves six labelled fictional PDFs, the request rows and the current case's two review receipts.

## Connected pilot acceptance

Qualify the exact six resources, field types, versioning, unique indexes, saved author shape, permissions and connector actions before creating a native pilot. The case owner confirms how to increment the claims and evidence editions and how to close exceptions in the workforce view. The current rehearsal uses one operator and verifies that operator’s run history. The release plan records the deferred access checks and the confirmed authority for Ahpra PDF retention and the existing Google screening procedure, including referral of incomplete captures. [1] [Pilot and release plan](PILOT-RELEASE.md)

## References

[1] [JMO staff handoffs and evidence-bound decisions](../conductor/tracks/forms_intake_20261126/case-handoffs.md).

[2] [Ahpra employer registration guidance](https://www.ahpra.gov.au/documents/default.aspx?chksum=gVeo8JD7tnXaIKu37Xui7A%3D%3D&dbid=AP&record=WD16%2F20625).

[3] [Microsoft PAC solution commands](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution).
