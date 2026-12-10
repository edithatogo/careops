# Campaign revisions and confirmed Forms matches

Version 0.3.0.0 adds campaign corrections, withdrawals and confirmed cross-channel matching to the existing intake flows. The fictional run passed 34 tests against the Power Automate definitions in the PAC-built ZIP. Each case below has saved run results and a read-only SQLite check. [Solution ZIP](../../../.private/alm/v0.3.0.0/JMORecruitmentBootstrap_0_3_0_0.zip) · [Replay evidence](../../../.private/alm/v0.3.0.0/fictional/readback.json)

| Fictional case | Result |
| --- | --- |
| Forms response 17 and campaign application `app-104` | A steward confirmed the pair. Forms first, campaign first and simultaneous delivery each left one application and two source keys in their respective test targets. Both sources returned the same application ID and case reference `JMO-RIV-17` within each test. |
| Authorised correction | Revision 2 replaced the two initial preferences with one preference for term 2 on the same application. The earlier preferences and the workforce interview note remained in history. The term 2 supervision request was the current campaign request. |
| Authorised withdrawal | Revision 3 left zero current campaign preferences and zero current campaign supervision requests. Replaying an earlier file returned a stale outcome. The previous records and application ID remained available. |
| Withdrawal on a matched application | The campaign source became withdrawn. The Forms case, original answers and independently requested local supervision remained available to workforce. |
| Failure and recovery | An interrupted match reused the reserved identity. A failed preference write left the prior revision current. A lost reply was reconciled by reading the item. Concurrent publishers could not overwrite a later revision with an older one. |
| Unconfirmed or late match | Duplicate copies of an unconfirmed claim opened one steward review. A claim involving an already admitted standalone campaign case was held with its prior case history. |

The original repeat-safe Forms tests still passed, including unchanged responses, the first-answer review, simultaneous writes and an archived-case replay. The legacy campaign fixture reused its existing application and preference IDs when its initial file was replayed. [Complete test log](../../../.private/alm/v0.3.0.0/fictional/tests.txt) · [Earlier rehearsal](implementation.md)

## Intake rules

The steward records the exact campaign key, registered Forms namespace and response ID, scope, worker reference and approval reference in the restricted `ConfirmedMatches` list. The campaign publisher declares the matching response ID and approval reference. The flow verifies that declaration against the steward's row before using the Forms key as the shared application key. A campaign record without a declared or confirmed pair uses its campaign key. An inconsistent declaration stops for workforce review. If the campaign arrives first for a confirmed pair, Forms can fill its own evidence on the existing case and preserve staff edits.

Each correction or withdrawal arrives as a new first-version file using `jmo-campaign/2`. After the first active release, a higher active revision replaces the complete preference set for that application in the stated facility and round. A withdrawal explicitly supplies an empty set. Other applications absent from the file retain their previous state. This edition holds later attempts to reactivate a withdrawn campaign identity. The existing `jmo-initial/1` payload remains the initial-release format for unmatched cases.

The flow retains immutable batch and revision receipts, stages versioned preference and supervision rows, then publishes the current revision on one `CampaignRecords` item. It uses the SharePoint ETag to reject a write based on a changed item and reads the item back to determine what persisted. The workforce view can use the published preference set. A campaign supervision row is current only when it belongs to that published active revision and the local case is open. Direct access and the actual supervisor inbox remain to be qualified. [SharePoint schema and access contract](../../../.private/alm/v0.3.0.0/sharepoint-contract.json) · [SharePoint REST item updates](https://learn.microsoft.com/en-us/sharepoint/dev/sp-add-ins/working-with-lists-and-list-items-with-rest)

## Build and bootstrap

Run the existing local pipeline with the project's Python 3.15.1 environment and an unused output directory.

```sh
.local/venv/bin/python -m tests.rehearse --output .local/campaign-rehearsal
```

PAC packs and unpacks the solution and generates 12 blank environment settings and 28 unassigned connection references. The package carries ten flows with Off metadata. The settings renderer produced the same settings and source registration as fictional target A. The other captured templates remain available as building blocks. [Settings template](../../../.private/alm/v0.3.0.0/deployment-settings.template.json) · [Fictional target A](../../../.private/alm/v0.3.0.0/fictional/target-A.json) · [PAC solution commands](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution)

For a connected bootstrap, use the SharePoint contract as the inventory for CLI for Microsoft 365. Read the exact list IDs and existing columns first. `m365 spo field add` accepts CAML for missing columns, and `m365 spo list set` supports versioning. Render target settings and the source registration with `python -m intake.target` after the list IDs are known. The steward seeds each approved pair independently. For an existing 0.2.0.0 target, carry forward its intake keys, extend its registered target snapshot and replay each retained initial campaign file to establish its current revision before accepting changes. These provisioning routes were assessed using local CLI help and fictional settings. [CLI field creation](https://pnp.github.io/cli-microsoft365/cmd/spo/field/field-add/) · [CLI list settings](https://pnp.github.io/cli-microsoft365/cmd/spo/list/list-set/)

## Engineering review

The Power Automate plugin accepted both packaged definitions in its offline validator. The installed PAC Power Automate commands inspect flows, actions and runs in an environment. PAC solution commands are the local packaging route. The plugin's connector lookup needs an environment. Microsoft publishes the SharePoint connector operations and REST update contract used here. [SharePoint connector](https://learn.microsoft.com/en-us/connectors/sharepointonline/) · [PAC solution commands](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution)

Power CAT's complexity guidance matters for the campaign flow. It expanded from 94 to 164 actions and reaches eight nesting levels. The Forms flow has 80 actions and seven levels. Both are within Microsoft limits. They share generated list-write and readback actions and use Standard Forms and SharePoint connectors. If more campaign stages are added, a same-solution child flow for revision admission would give a shorter designer flow, with another connection and deployment boundary to verify. Dataverse alternate keys and transactional change sets become a stronger option if working records must commit across multiple related tables in one transaction. That route changes licensing. [Microsoft flow limits](https://learn.microsoft.com/en-us/power-automate/limits-and-config) · [Microsoft child-flow guidance](https://learn.microsoft.com/en-us/power-automate/guidance/coding-guidelines/create-reusable-code) · [Dataverse upsert](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/use-upsert-insert-update-record?tabs=webapi) · [Dataverse transactions](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/webapi/execute-batch-operations-using-web-api) · [Licensing review](platform-and-licensing.md)

The remaining track work covers steward adjudication of late matches, an agreed reopening policy, the campaign custodian's return acknowledgement and role walkthroughs. The evidence for this edition is local. Hosted execution, run-history access, direct list permissions and operational acceptance remain open. [Implementation plan](plan.md)
