# JMO Recruitment Bootstrap

Build a reusable recruitment process for junior medical officers and related workforce appointments. The initial Power Platform solution packages nine captured flows as building blocks. The process design preserves the nursing workflow as documented and models the proposed medical workflow around Applicant, Worker and Assignment records.

## Who the system serves

JMO workforce staff should enter a case once, see who owns the next step and spend their time on exceptions. A manager should see the vacancies, applications and evidence that need a service decision. A delegate should receive a complete decision record and be able to return it with a reason. Workers should be able to use the same case reference for a correction. Clinical supervisors need a concise placement request for the term and service they supervise. An applicant should be able to give information once through the appropriate channel and request a correction. Measure staff touches per case, waiting time at each handoff and decisions returned for missing evidence.

## Product scope

- Keep the dated nursing process and the proposed worker process traceable to their sources. The proposed model covers application, assessment, offer release, acceptance and role-specific onboarding.
- Keep role names and rules configurable. A doctor profile can carry local medical workforce requirements and appointments. The shared worker model can also support other workforce groups.
- Reconcile action requests, approval evidence and completed notifications throughout the process. Retain unique intake and delivery keys where an operation may be retried.
- Keep the statewide campaign authoritative for its applications and preferences. Plan a facility-scoped handoff and a local Forms route with explicit provenance. The first track defines how a repeated response returns one Application and how staff review a changed answer. [Intake track](tracks/forms_intake_20261126/index.md)

## Starting material

The private ALM release contains the captured definitions and generated deployment settings. The BPMN models provide the process baseline and proposed changes. [ALM release](../.private/alm/v0.1.0.0/README.md) · [Process models](../.private/process-models/v0.1.0/README.md)
