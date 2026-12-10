# Recruitment intake rehearsal

Version 0.2.0.0 of JMORecruitmentBootstrap adapts the existing Forms intake and adds a SharePoint flow for the first facility release from a campaign. Workforce can look up a case reference after a retry and can review a changed answer on the original case. The supervisor queue records a request for the configured service and term. This edition was exercised locally with fictional data. [Solution ZIP](../../../.private/alm/v0.2.0.0/JMORecruitmentBootstrap_0_2_0_0.zip) · [Saved results and database fingerprints](../../../.private/alm/v0.2.0.0/fictional/readback.json)

## What happened to the fictional records

| Case | Result read directly from storage |
| --- | --- |
| Form A, response 17, delivered twice | Both runs returned application 2 and reference `JMO-RIV-17`. One application and one requested supervision task existed after the replay. |
| Two simultaneous creates for the same response | Two independent connections competed for the same unique key. Both runs recovered the same application ID. The case and supervision counts were each one. |
| Worker corrects their contact address | Two deliveries of the correction produced one workforce review. The original address, the staff note and the worker's case reference survived. |
| Campaign releases application `app-104` | The same file event arrived twice, followed by a second file with the same bytes. All three attempts returned the same application. Storage held one batch receipt, one application and two preferences. The River service had one requested supervision task for term 1. |
| Recovery and closure | The tests recovered a committed create after a lost reply and resumed a partially written batch. An archived application received no new preference or supervision task on replay. |

The counts come from separate fictional test databases. The pipeline reopens each saved database read-only and compares the run outputs with the item IDs. The cases also cover an unregistered form binding, a disabled unique index, inaccessible list metadata, an unexpected field type, a wrong publisher, a wrong facility and conflicting batch bytes. [Test results](../../../.private/alm/v0.2.0.0/fictional/tests.txt) · [Fictional inputs](../../../tests/fictional.json)

## Using the building blocks

Flow 08 binds the trigger and response lookup to one registered form. It stores the original mapped answers and identifies each submission by form namespace and response ID. SharePoint's unique column arbitrates creates. A duplicate or uncertain result triggers up to three exact-key reads. A changed submission opens a restricted review. If a further, different correction arrives, the run flags a conflict for workforce to reconcile. Recording a later authorised correction remains open.

Flow 10 accepts first releases from the configured publisher for one issuer, campaign, facility and round. It checks the versioned source library, file version, schema, expected count and distinct IDs before admitting the batch. Each preference points to its application. Revisions, withdrawals and claimed cross-channel links require the campaign custodian and workforce to agree how to act on them. They stop before this edition admits the file. [SharePoint list and permissions contract](../../../.private/alm/v0.2.0.0/sharepoint-contract.json)

For a worker, the case carries a short reference and instructions for asking workforce to correct the original record. Workforce would communicate those details through its approved channel. For a clinical supervisor, the task gives the case reference, service, term and a request to confirm capacity or return it to workforce. The fixture checks that the supervisor task omits contact details. Worker self-service, the supervisor's reply, direct-list permissions and the manager and delegate handoffs still need verification or implementation. At walkthrough, record repeat information requests per worker and duplicate or misrouted requests per supervisor alongside staff touches and waiting times.

## Reproducing the run

From the JMO Workflows checkout, use its Python 3.15.1 environment, the private 0.1.0.0 baseline and Power Platform CLI. Install the pinned JSON Schema validator in the local environment if required. Use a fresh output directory for each rehearsal.

```sh
.local/venv/bin/python --version
uv pip install --python .local/venv/bin/python -r tests/requirements.txt
.local/venv/bin/python -m tests.rehearse --output .local/rehearsal-01
```

The Ponytail review kept the pipeline to one command. It packs the existing solution, unpacks it, checks the empty settings and exercises the two saved intake definitions. Each run records the fixture and source fingerprints, test results and four SQLite snapshots. Power Platform CLI retains the eight other captured definitions byte for byte. All ten workflows have Off metadata. The release includes ten configuration variables and 28 unassigned connection references. [Release manifest](../../../.private/alm/v0.2.0.0/release.json) · [Deployment settings](../../../.private/alm/v0.2.0.0/deployment-settings.template.json)

Both intake paths use Standard connectors. Seven of the original nine templates use Premium Word actions. A connected exercise would need an assigned form, lists, access groups and connection identities. The question map, unique columns, run-history access and actual people who can follow direct list links require target verification. [Licensing review](platform-and-licensing.md) · [Microsoft Forms](https://learn.microsoft.com/en-us/connectors/microsoftforms/) · [SharePoint](https://learn.microsoft.com/en-us/connectors/sharepointonline/) · [Word Online (Business)](https://learn.microsoft.com/en-us/connectors/wordonlinebusiness/)

The campaign contract, cross-channel identity, protected deletion and target cutover remain open in Conductor. The packaged definitions are checked against Microsoft's action count and nesting limits. The local connector fixture cannot establish tenant import, subscriptions, hosted concurrency, access rights or human acceptance. [Track plan](plan.md) · [Microsoft flow limits](https://learn.microsoft.com/en-us/power-automate/limits-and-config)
