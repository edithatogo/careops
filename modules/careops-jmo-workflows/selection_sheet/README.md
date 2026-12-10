# Selection sheet follow-up pilot

This Power Automate solution builds a Microsoft Lists queue for the team that uses the existing shared workbook. Its named table is the intake source. The staff outcome, assigned officer, due date and received date belong to the List.

## Files and build

The release contains an unmanaged solution ZIP, the Power Automate workflow definition, the SharePoint worklist setup, a blank import settings file, a fictional binding example and a 257-row Excel named table. All workbook references and unit names in that example are fictional. Source code and the packaged-workflow rehearsal are in the JMO Workflows repository. Use a new output folder for each build.

```sh
.local/venv/bin/python --version
.local/venv/bin/python -m selection_sheet.build --pac /path/to/pac --out .local/selection-sheet-release
JMO_SELECTION_SOLUTION=.local/selection-sheet-release/JMOSelectionSheetPilot_1_0_0_19.zip .local/venv/bin/python -m unittest -v tests.test_selection_sheet_create_only
```

The build uses Python 3.15.1 and the Power Platform CLI. PAC packs the solution, unpacks it, generates blank settings and checks the workflow JSON against its source. The automated rehearsal executes the saved WDL through a local Excel and SharePoint adapter. Its dependencies are in tests/requirements.txt. The workbook includes references DEMO-001 through DEMO-257 and a blank selection-sheet marker for DEMO-017.

## Set up the SharePoint worklist

The [worklist definition](worklist.mjs) specifies the List columns, validation, views and receipt button. The provisioning command uses the existing guarded Microsoft 365 session adapter to apply and read back the definition. It can create the List on an approved private SharePoint web or finish setting up an empty pilot List by its exact ID.

```sh
node selection_sheet/provision_worklist.mjs definition
node --test tests/selection_sheet_worklist.test.mjs
```

For connected setup, keep `siteUrl` and `webId` in a private binding JSON. Omit `listId` to create the List titled **JMO selection sheet pilot**. Supply the verified `listId` when resuming or inspecting it. Use the retained JMO SharePoint session adapter from its expected working directory. The List inherits access from the site on creation. Verify that inheritance is suitable for the approved Workforce group before loading records. The List views filter work by assignment and follow-up state. Access is set by SharePoint permissions.

```sh
node "$setup" apply "$binding" "$session_adapter" "$new_private_journal"
node "$setup" verify "$binding_with_list_id" "$session_adapter"
```

Set `setup` to the absolute path of `provision_worklist.mjs`, `binding` to the private JSON path and `session_adapter` to the retained adapter that exports `session()`. Use a new private journal path for each apply. The journal records the target and each write before it is sent. If a response is uncertain, read back the exact List and verify its ID before resuming. Setup retains an existing matching List, field or view. A same-name List without a binding, incompatible schema or a populated List that needs setup stops the command.

### Staff walkthrough

- **Needs review** is the default view. It shows unreviewed cases and outstanding cases with an unassigned officer or a missing source row. The Workbook status and Workbook presence columns show the last recorded source evidence. The create-only refresh reports new source changes and missing cases in its private receipt; it does not update these columns. Review the case and save the officer, due date if known, and agreed follow-up status.
- **My outstanding documents** shows incomplete cases marked Outstanding and assigned to the signed-in officer. Cases are ordered by due date, then application reference.
- Select the case and choose **Edit** on the List command bar. Enter the actual **Date received** first, set **Follow-up status** to **Received**, then save once. The List validates the pair together and stores both fields in the same item version. Refresh the view to see the case leave the queue.

The **Record receipt** shortcut also saved both fields in one version when tested on a second fictional case with the date entered first. An earlier status-first attempt failed. Standard **Edit** remains available. Staff testing can follow when the owner expands access. Check direct List and item access under each approved officer and confirm the assignment filter in **My outstanding documents**. [Private custodian walkthrough](../.private/alm/selection-sheet-pilot/2026-11-30/native-closure/JMO%20selection-sheet%20pilot%20walkthrough.pdf) · [Shortcut retest](../.private/alm/selection-sheet-pilot/2026-11-30/native-shortcut-retest/shortcut-observation.json)

[SharePoint field schema](https://learn.microsoft.com/en-us/sharepoint/dev/schema/field-element-list) · [Current-user CAML filter](https://learn.microsoft.com/en-us/sharepoint/dev/schema/userid-element-query) · [Native edit action](https://learn.microsoft.com/en-us/sharepoint/dev/declarative-customization/formatting-syntax-reference#customrowaction) · [List validation property](https://learn.microsoft.com/en-us/dotnet/api/microsoft.sharepoint.client.list.validationformula?view=sharepoint-csom)

## Bind the developer rehearsal

1. Use the approved JMO developer environment and a private rehearsal site. Select a working-file location, a restricted snapshot folder and a separate receipt folder. Use the synthetic workbook first. Each run stores a full workbook copy, which can include personal information unrelated to the queue. Before real data is used, record the authorised library owner, access, retention periods and who will dispose of expired snapshots and receipts under local records rules.
2. Apply the worklist setup above to the dedicated pilot List and verify the saved schema and views. Use a separate List from the import trial. Supply a workforce-confirmed ApplicationRef in the working source before attempting a real pilot. Each application needs a durable, unique reference, including applicants with multiple rounds or appointments. Assign the reference to the application itself, independent of workbook order and staff identifiers.
3. Bind the two dedicated connection references using the deployment settings file. The SharePoint connection requires read access to the selected original file, read/create in the staging and receipt folders, and read/create on the rehearsal List. The Excel connection requires write access to the staging workbook for its read operation. Choose connections already authorised for these resources. Use the copied file's staging site and document-library drive for excelLocation and excelDrive.
4. Supply the JSON configuration as the current text value of jmow_SelectionSheetPilot. Use config.FICTIONAL.json as the example, replacing sourceSite, sourceFile (SharePoint file identifier), sourceName (exact working filename), stageSite, snapshotFolder, receiptFolder, excelLocation, excelDrive, table, listSite, listId (List GUID), scope and refPrefix. Bind the team's existing file and named table and use a stable scope for that source. Omit the optional `unit` setting to process applications across the table. An existing configuration that supplies `unit` retains its filter. Confirm the reference prefix and a nonempty suffix for each stable application key. Set mode to Preview. Enter only confirmed lower-case, trimmed marker literals in receivedValues and outstandingValues. The arrays must be disjoint and may be empty while evidence is undecided.
5. Import the ZIP as a solution, with the pilot-specific connection IDs explicitly supplied. The package declares an inactive flow. Leave activation and publishing unselected. Check the recorded environment, actual connection mappings and native flow state after import. For the later pilot, bind the staff working file with read-only source access. Stage folders and the trial List need separate recorded identifiers from the workbook invitation.
6. When a developer test run is authorised, compare the synthetic named table count of 257 against both Excel pages and the restricted receipt. Review projected actions in Preview, then test Apply against the synthetic List. Re-run without changes, correct DEMO-017's workbook marker after a staff closure, remove a test source row, introduce a duplicate/missing key and interrupt a write. Verify List version history and the receipt. Replace fixture bindings only after the workforce team confirms how a real application is identified and how receipt, due date and closure are decided.

Apply also requires `uniqueKeyVerifiedForListId` to match `listId` and both `applicationKeysConfirmed` and `markerValuesConfirmed` to be true. These are operator attestations, not a live inspection by the flow. Verify the exact List's required, indexed, unique text `ApplicationRef` with the setup command before Apply and recheck it if the List or schema changes. Confirm the business rules separately for real data. Preview does not require these attestations. Keep the recurrence Off until the current edition is qualified in the target environment and its operation is authorised.

### Backfill application references

The workforce owner can open a private CSV alongside the frozen workbook. Use the worksheet row number to look up the source. A shared group code flags repeated names for review. Enter `confirm` for one reviewed application row, `hold` for unresolved rows, or `exclude`. Blank decisions stay pending. Add a known application reference to a confirmed row where one already exists. The proposal checks every source row against the same workbook fingerprint and sends only confirmed rows to the existing backfill checks. Keep both files private.

```sh
.local/venv/bin/python -m selection_sheet.backfill review-sheet "$WORKBOOK" "$PRIVATE_REVIEW_CSV"
.local/venv/bin/python -m selection_sheet.backfill review-proposal "$WORKBOOK" "$PRIVATE_REVIEW_CSV" "$PRIVATE_PROPOSAL" --prefix "$REFERENCE_PREFIX"
```


The reviewed workbook is the team's intake register. If the live table still lacks an application key, generate one opaque text `ApplicationRef` for each confirmed application. Save it in the existing named table and retain it in the List. Give separate applications from the same person distinct references. When several rows describe one application, identify the canonical row before assigning its reference. Leave unused and unresolved rows blank.

The archived workbook's **Selection Sheet Received** dropdown allows **Complete**, **Outstanding** and blank. Its heading and choices support mapping `complete` to `Received` and `outstanding` to `Outstanding` in **Workbook status**. Blank or unrecognised values stay in `Needs review`. Confirm this interpretation before processing real workbook rows. The officer confirms the receipt from evidence and records **Received** and **Date received** together using standard List **Edit**. [Workbook contract](../.private/alm/selection-sheet-pilot/2026-11-30/independent-workbook-contract/source-contract.json)

The repository tool reads a frozen `.xlsx` or a message with one `.xlsx` attachment. Inspect it to check the named table, paste range and workbook fingerprint. Keep the review, generated mapping and column in a private working folder. First decide which rows each represent one distinct application; leave ambiguous rows out. For a case already in the List, include its existing `applicationRef` in the review. The `propose` command retains existing workbook keys and known references and generates random opaque keys for the other reviewed applications. It refuses to overwrite the mapping, so save and reuse that file. Do not generate a second mapping for the same applications: it would assign different keys.

The private review has the following shape, using the fingerprint from `inspect` and fictional row numbers. A true `applicationRowsConfirmed` records that the selected rows, including repeat applicants, have been reviewed as distinct applications; the tool does not infer that from names.

```json
{
  "sourceSha256": "replace-with-the-inspected-workbook-fingerprint",
  "table": "Table5",
  "refPrefix": "JMO-",
  "applicationRowsConfirmed": true,
  "applications": [
    {"worksheetRow": 12},
    {"worksheetRow": 25, "applicationRef": "JMO-EXISTING"}
  ]
}
```

The generated mapping records `sourceSha256`, `table`, `unit`, `refPrefix` and `assignments`. Each assignment contains `worksheetRow` and `applicationRef`. The row number locates the reviewed row in that exact edition. The literal `ApplicationRef` persists when staff sort the table.

```sh
.local/venv/bin/python -m selection_sheet.backfill inspect "$source"
.local/venv/bin/python -m selection_sheet.backfill propose "$source" "$reviewed_json" "$new_mapping_json"
.local/venv/bin/python -m selection_sheet.backfill prepare "$source" "$new_mapping_json" "$new_column_csv"
.local/venv/bin/python -m selection_sheet.backfill verify "$source" "$new_mapping_json" "$saved_copy"
```

Prepare the column from the frozen edition. Import the generated CSV as a single text column with its blank rows in place. In a separate copy of the workbook, paste values into the reported range and resize the named Excel table to include `ApplicationRef` if it was added. Save the copied workbook and run the verification before any other edits or sorting. Verification checks the keys, table bounds and prior cell values and formulas. An interrupted or repeated preparation can use the same approval file. A changed source edition needs a new review of the row mapping. [Excel named tables](https://learn.microsoft.com/en-us/office/open-xml/spreadsheet/working-with-tables)

The [recommended marker configuration](workbook-marker-config.json) sets `receivedValues` to `["complete"]` and `outstandingValues` to `["outstanding"]`. Copy those settings into the private flow configuration for this workbook. The template leaves both Apply attestations false: set them only after checking the exact selected applications and workbook interpretation. Start with Preview and reconcile the admitted and held rows for the selected workbook edition and List before Apply.

```sh
.local/venv/bin/python -m unittest -v tests.test_selection_sheet_backfill
```

## List fields

| Internal name | SharePoint field and pilot use |
| --- | --- |
| Title | Single line of text. Seeded with the application reference at creation. |
| ApplicationRef | Single line of text, required, indexed, unique. The operator verifies these native properties on the exact List before Apply. |
| FlowScope | Single line of text, indexed. Stable unit/round identifier. |
| Unit | Single line of text. Copies the workbook's UNIT value when present. |
| SourceStatus | Single line of text. Received, Outstanding or Needs review. |
| SourcePresence | Single line of text. Present or Not seen - review. |
| SourceVersion | Single line of text. Working-file ETag at the latest source-field change. |
| SourceCheckedAt | Date/time. UTC timestamp of that change. The receipt records every completed refresh. |
| FollowUpStatus | Choice, staff-owned. Unreviewed (List default), Outstanding or Received. |
| FollowUpOwner | Person, single, optional. The officer accepts or assigns the case here. |
| DueDate, ReceivedDate | Date only, optional, staff-owned. A blank workbook marker does not supply a date. |

The flow reads the exact table headers ApplicationRef, UNIT and Selection Sheet Received. It trims source cells, normalises reference case and checks repeated references across the entire table. For the team workbook, a row with both name headers available and with empty names, reference and marker is an unused table row. A named row without a reference stays in review. The flow uses the name fields only for this check. Source labels match an approved marker list. Blank and unmapped markers produce Needs review. Workforce decisions take precedence in the operational view. Suppress overdue labels for completed cases or missing due dates. The flow creates no reminders.

## Recovery and review

The recurrence is daily with one run at a time. The team can choose the time when the developer rehearsal is complete. SharePoint reads the selected original's metadata and content. The ETag and file ID must remain stable across capture. A run-specific restricted copy feeds the Excel action. Pagination is enabled on Excel and Lists. The flow stops if the source is empty, required header keys are absent from any row, an unresolved continuation remains, or either read reaches the 5,000-row safety ceiling. A second Excel query skips the fetched row count and requests one further row. Any returned row stops reconciliation. Verify the Excel table supports this query in the developer rehearsal, including any hidden columns. The snapshot and receipt names include the service run ID.

In the fictional native test, the downloaded source and processed snapshot had different file bytes from the locally generated workbook. All 257 named-table rows matched in both. This check did not establish formula or other workbook fidelity for a real file. [Source comparison](../.private/alm/selection-sheet-pilot/2026-11-30/native-exceptions/source-values-verification.json) · [Snapshot comparison](../.private/alm/selection-sheet-pilot/2026-11-30/native-exceptions/snapshot-verification.json)

Preview writes a snapshot and a private JSON receipt without List writes. Apply creates new cases only. The receipt marks changed existing cases as `Held - changed`, including the existing and proposed source status. Existing cases whose source status is `Needs review` remain `Held - source needs review` even if the marker appears unchanged, so an unrecognised value is not silently treated as reconciled. The flow never writes existing List items. The verified unique `ApplicationRef` rejects competing creates. The flow performs no automatic retry of a mutation. A timeout after a committed write can leave a partial run: inspect its history and List versions, then replay the current source. Every completed run saves its scoped row count and per-row disposition. Failed attempts retain their run history and any captured snapshot.

Missing or invalid references and duplicate input rows stay out of the queue. The restricted receipt identifies them by 1-based table-data ordinal. If the pilot slice has complete, unambiguous keys, the receipt lists existing references missing from that slice for manual review. An ambiguous or empty slice does not assert that a case is missing. Staff reconcile the receipt, source snapshot and List before deciding whether to edit a case. A conditional update remains a separate, unqualified option: the tenant currently blocks the HTTP action used by the earlier version-check design.

Microsoft documents the Excel 256-row default and the SharePoint action's file Id as a supported Excel File input. The native rehearsal must prove that this environment's selected stage site, drive, snapshot and table resolve together. [Excel Online (Business) connector](https://learn.microsoft.com/en-us/connectors/excelonlinebusiness/) · [SharePoint connector](https://learn.microsoft.com/en-us/connectors/sharepointonline/) · [SharePoint item concurrency and MERGE](https://learn.microsoft.com/en-us/sharepoint/dev/sp-add-ins/working-with-lists-and-list-items-with-rest) · [Solution import](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/import-update-export-solutions)

## Version check candidate

The optional version check handles changed, recognised workbook statuses for existing cases in the same scope. Preview reports **Would update**. A changed unit goes to manual review. Apply reads the exact List item, checks its identity and source fields, and uses the List item ETag in `If-Match`. The workbook ETag identifies the input snapshot. The write covers Workbook status, presence, source version and check time. Officers continue to control assignment, due date and receipt in the List.

SharePoint returns `412` if the item changes after the version read. The private receipt records the conflict for review. For other responses, the flow reads the item back and reports an update only when the intended source fields match. Each run sends a conditional write at most once for an application. Missing cases and unrecognised markers stay in review.

```sh
.local/venv/bin/python -m selection_sheet.build --profile version-checked --pac "$pac" --out "$new_candidate_directory"
.local/venv/bin/python -m selection_sheet.build --profile create-only-recovery --pac "$pac" --out "$new_recovery_directory"
JMO_SELECTION_VERSION_CHECK_PACKAGE="$new_candidate_directory/JMOSelectionSheetPilot_1_0_0_20.zip" \
  .local/venv/bin/python -m unittest -v tests.test_selection_sheet_version_checked
```

The version check package is inactive with blank connection settings. Qualify **Send an HTTP request to SharePoint** for the exact developer environment before installing it for a fictional run. In that test, save a fictional receipt after the flow has read the item version. Verify the `412` response and the saved staff fields, then repeat with a current version and check the source fields. The higher version recovery package restores create-only behaviour if the candidate is stopped and replaced. Confirm the restored flow is Off with Preview saved. Until the conditional action is permitted and tested, use the create-only flow and manual List review. [Connector action control](https://learn.microsoft.com/en-us/power-platform/admin/connector-action-control)
