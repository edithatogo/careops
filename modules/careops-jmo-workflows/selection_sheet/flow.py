"""Power Automate workflows for the selection-sheet pilot, without environment bindings."""

from copy import deepcopy

from workflow_support import SP, api, append, branch, compose, loop, parse, step, stop

EXCEL = "shared_excelonlinebusiness"
SETTING = "Selection sheet pilot (jmow_SelectionSheetPilot)"
PAGE_LIMIT = 5000
FIELDS = ("ApplicationRef", "UNIT", "Selection Sheet Received")
APPLICANT_NAMES = ("First Name", "Last Name")
PRESENT = "Present"
ABSENT = "Not seen - review"
SECURE = {"properties": ["inputs", "outputs"]}


def cfg(key):
    return f"body('Configuration')?['{key}']"


def target_key(item):
    return f"toUpper(trim(string(coalesce({item}?['ApplicationRef'],''))))"


def valid_ref(key):
    prefix = cfg("refPrefix")
    return f"and(startsWith({key},{prefix}),greater(length({key}),length({prefix})),lessOrEquals(length({key}),120))"


def protected(action, *, pages=False):
    runtime = action.setdefault("runtimeConfiguration", {})
    runtime["secureData"] = SECURE
    if pages:
        runtime["paginationPolicy"] = {"minimumItemCount": PAGE_LIMIT}
    return action


def connector(op, params, after=None, *, name=SP, pages=False, mutation=False):
    result = api(op, params, after, connector=name)
    if mutation:
        result["inputs"]["retryPolicy"] = {"type": "none"}
    return protected(result, pages=pages)


def query(source, where, after=None):
    return step("Query", after, inputs={"from": "@" + source, "where": "@" + where})


def select(source, fields, after=None):
    return step("Select", after, inputs={"from": "@" + source, "select": fields})


def init(name, after):
    return step(
        "InitializeVariable",
        after,
        inputs={"variables": [{"name": name, "type": "Array", "value": []}]},
    )


def config_schema():
    required = [
        "mode",
        "sourceSite",
        "sourceFile",
        "sourceName",
        "stageSite",
        "snapshotFolder",
        "receiptFolder",
        "excelLocation",
        "excelDrive",
        "table",
        "listSite",
        "listId",
        "scope",
        "refPrefix",
        "receivedValues",
        "outstandingValues",
    ]
    props = {k: {"type": "string", "minLength": 1} for k in required}
    props["unit"] = {"type": "string", "minLength": 1}
    props["mode"] = {"enum": ["Preview", "Apply"]}
    props["listId"]["pattern"] = "^[A-Fa-f0-9]{8}(-[A-Fa-f0-9]{4}){3}-[A-Fa-f0-9]{12}$"
    props["scope"]["pattern"] = "^[A-Za-z0-9_-]{1,70}$"
    props["refPrefix"]["pattern"] = "^[A-Z0-9-]{1,20}$"
    for key in ("sourceSite", "stageSite", "listSite"):
        props[key]["pattern"] = "^https://"
    for key in ("snapshotFolder", "receiptFolder"):
        props[key]["pattern"] = "^/"
    for key in ("receivedValues", "outstandingValues"):
        props[key] = {
            "type": "array",
            "uniqueItems": True,
            "items": {"type": "string", "pattern": r"^(?=[^A-Z]*$)\S(?:.*\S)?$"},
        }
    props.update(
        uniqueKeyVerifiedForListId={"type": "string"},
        applicationKeysConfirmed={"type": "boolean"},
        markerValuesConfirmed={"type": "boolean"},
    )
    return {"type": "object", "additionalProperties": False, "required": required, "properties": props}


def target_uri(suffix):
    return f"concat('_api/web/lists(guid''',{cfg('listId')},''')/{suffix}')"


def sp_http(method, uri, after=None, *, headers=None, payload=None):
    parameters = {
        "dataset": "@" + cfg("listSite"),
        "parameters/method": method,
        "parameters/uri": "@" + uri,
        "parameters/headers": {"Accept": "application/json;odata=verbose", **(headers or {})},
    }
    if payload is not None:
        parameters["parameters/body"] = payload
    return connector("HttpRequest", parameters, after, mutation=method == "POST")


def update_fields(label, item_id, expected_key, values):
    """Reject a moved or replaced record before an ETag-conditional source-field MERGE."""
    uri = f"concat('_api/web/lists(guid''',{cfg('listId')},''')/items(',string({item_id}),')')"
    read = "Read_" + label
    checked = "Check_identity_and_etag_" + label
    row = f"body('{read}')?['d']"
    etag = row + "?['__metadata']?['etag']"
    data = "Fields_" + label
    return {
        read: sp_http("GET", uri),
        checked: parse(
            f"@and(not(empty({etag})),not(equals({etag},'*')),equals({target_key(row)},{expected_key}),equals({row}?['FlowScope'],{cfg('scope')}))",
            {"type": "boolean", "enum": [True]},
            read,
        ),
        data: compose({"__metadata": {"type": f"@{row}?['__metadata']?['type']"}, **values}, checked),
        "Merge_" + label: sp_http(
            "POST",
            uri,
            data,
            headers={
                "Content-Type": "application/json;odata=verbose",
                "X-HTTP-Method": "MERGE",
                "IF-MATCH": "@" + etag,
            },
            payload=f"@string(outputs('{data}'))",
        ),
    }


def conditional_definition():
    """Retained design only; the tenant has not qualified conditional updates."""
    source_id = {"dataset": "@" + cfg("sourceSite"), "id": "@" + cfg("sourceFile")}
    target = {"dataset": "@" + cfg("listSite"), "table": "@" + cfg("listId")}
    snapshot_table = {
        "source": "@" + cfg("excelLocation"),
        "drive": "@" + cfg("excelDrive"),
        "file": "@body('Create_snapshot')?['Id']",
        "table": "@" + cfg("table"),
    }
    array = "body('Read_Excel_table')?['value']"
    rows = "body('Project_rows')"
    pilot = "body('Pilot_rows')"
    row_ref = "item()?['ref']"
    source = "items('Each_pilot_row')"
    key = source + "?['ref']"
    tag = "body('Source_before')?['ETag']"
    run = "workflow()?['run']?['name']"
    apply = f"equals({cfg('mode')},'Apply')"
    complete_pilot_keys = (
        f"and(not(empty({pilot})),equals(length(body('Admissible_keys')),length({pilot})))"
    )
    current = "first(body('Find_existing'))"
    header_test = ",".join(f"contains(item(),'{name}')" for name in FIELDS)
    field_vals = {
        "Unit": "@" + source + "?['unit']",
        "SourceStatus": "@outputs('Source_status')",
        "SourcePresence": PRESENT,
        "SourceVersion": "@" + tag,
        "SourceCheckedAt": "@utcNow()",
    }
    initial = {
        "item/Title": "@" + key,
        "item/ApplicationRef": "@" + key,
        "item/FlowScope": "@" + cfg("scope"),
    }
    for name, value in field_vals.items():
        initial["item/" + name] = value
    project_cell = f"{array}[item()]"

    def projection(column):
        return f"trim(string(coalesce({project_cell}?['{column}'],'')))"

    name_headers = ",".join(f"contains({project_cell},'{column}')" for column in APPLICANT_NAMES)
    applicant_values = ",".join(
        f"not(empty({projection(column)}))" for column in (FIELDS[0], FIELDS[2], *APPLICANT_NAMES)
    )
    unit_filter = f"equals(toLower(item()?['unit']),toLower(coalesce({cfg('unit')},'')))"
    source_fields_changed = (
        f"not(and(equals(string(coalesce({current}?['Unit'],'')),{source}?['unit']),"
        f"equals({current}?['SourceStatus'],outputs('Source_status')),"
        f"equals({current}?['SourcePresence'],'{PRESENT}')))"
    )
    status = (
        f"if(empty({source}?['marker']),'Needs review',"
        f"if(contains({cfg('receivedValues')},{source}?['marker']),'Received',"
        f"if(contains({cfg('outstandingValues')},{source}?['marker']),'Outstanding','Needs review')))"
    )
    classify = (
        f"if(empty({key}),'Missing reference',"
        f"if(not({valid_ref(key)}),'Invalid reference',"
        f"if(contains(variables('Duplicate'),{key}),'Duplicate reference',"
        f"if(empty(body('Find_existing')),'Create',"
        f"if(equals(length(body('Find_existing')),1),if({source_fields_changed},'Update','Unchanged'),'Duplicate target')))))"
    )
    source_decision = {
        "Find_existing": query("body('Read_target')?['value']", f"equals({target_key('item()')},{key})"),
        "Source_status": compose("@" + status, "Find_existing"),
        "Decision": compose("@" + classify, "Source_status"),
        "Apply_source_change": branch(
            f"and({apply},or(equals(outputs('Decision'),'Create'),equals(outputs('Decision'),'Update')))",
            {
                "Create_or_update": branch(
                    "equals(outputs('Decision'),'Create')",
                    {"Create_case": connector("PostItem", {**target, **initial}, mutation=True)},
                    update_fields("case", current + "?['ID']", key, field_vals),
                )
            },
            after="Decision",
        ),
        "Record_source_row": append(
            "Decisions",
            {
                "tableRow": "@" + source + "?['ordinal']",
                # The ordinal locates bad inputs without persisting unrecognised workbook text.
                "reference": f"@if(or(equals(outputs('Decision'),'Missing reference'),equals(outputs('Decision'),'Invalid reference')),'',{key})",
                "action": "@outputs('Decision')",
            },
            "Apply_source_change",
        ),
    }
    absent = "items('Each_missing_case')"
    mark = update_fields(
        "absence",
        absent + "?['ID']",
        target_key(absent),
        {
            "SourcePresence": ABSENT,
            "SourceVersion": "@" + tag,
            "SourceCheckedAt": "@utcNow()",
        },
    )
    actions = {
        "Configuration": parse(f"@json(parameters('{SETTING}'))", config_schema()),
        "Seen": init("Seen", "Configuration"),
        "Duplicate": init("Duplicate", "Seen"),
        "Decisions": init("Decisions", "Duplicate"),
        "Missing": init("Missing", "Decisions"),
        "Check_rules": branch(
            f"and(empty(intersection({cfg('receivedValues')},{cfg('outstandingValues')})),not(equals({cfg('snapshotFolder')},{cfg('receiptFolder')})))",
            {},
            {"Invalid_configuration": stop("InvalidPilotRulesOrFolders")},
            "Missing",
        ),
        "Key_column": sp_http(
            "GET",
            target_uri(
                "fields/getbyinternalnameortitle(''ApplicationRef'')?$select=InternalName,TypeAsString,EnforceUniqueValues,Indexed,Required"
            ),
            "Check_rules",
        ),
        "Check_unique_index": branch(
            "and(equals(body('Key_column')?['d']?['InternalName'],'ApplicationRef'),equals(body('Key_column')?['d']?['TypeAsString'],'Text'),equals(body('Key_column')?['d']?['Required'],true),equals(body('Key_column')?['d']?['Indexed'],true),equals(body('Key_column')?['d']?['EnforceUniqueValues'],true))",
            {},
            {"Invalid_target_key": stop("RequiredUniqueTargetReferenceMissing")},
            "Key_column",
        ),
        "Source_before": connector("GetFileMetadata", source_id, "Check_unique_index"),
        "Check_file": branch(
            f"and(equals(body('Source_before')?['Name'],{cfg('sourceName')}),equals(body('Source_before')?['IsFolder'],false),not(empty(body('Source_before')?['Id'])),not(empty({tag})))",
            {},
            {"Wrong_file": stop("SourceIdentityNotConfirmed")},
            "Source_before",
        ),
        "Working_file_content": connector(
            "GetFileContent", {**source_id, "inferContentType": True}, "Check_file"
        ),
        "Source_after": connector("GetFileMetadata", source_id, "Working_file_content"),
        "Check_source_version": branch(
            f"and(equals({tag},body('Source_after')?['ETag']),equals(body('Source_before')?['Id'],body('Source_after')?['Id']))",
            {},
            {"Edition_changed": stop("SourceChangedDuringCapture")},
            "Source_after",
        ),
        "Create_snapshot": connector(
            "CreateFile",
            {
                "dataset": "@" + cfg("stageSite"),
                "folderPath": "@" + cfg("snapshotFolder"),
                "name": f"@concat('selection-',{run},'.xlsx')",
                "body": "@body('Working_file_content')",
            },
            "Check_source_version",
            mutation=True,
        ),
        "Read_Excel_table": connector(
            "GetItems", snapshot_table, "Create_snapshot", name=EXCEL, pages=True
        ),
        "Check_headers": protected(query(array, f"and({header_test})", "Read_Excel_table")),
        "Check_source_completeness": branch(
            f"and(not(empty({array})),equals(length(body('Check_headers')),length({array})),less(length({array}),{PAGE_LIMIT}),empty(body('Read_Excel_table')?['@odata.nextLink']))",
            {},
            {"Header_or_capacity_change": stop("HeadersMissingOrSourcePagingIncomplete")},
            "Check_headers",
        ),
        "Probe_after_last_row": connector(
            "GetItems",
            {
                **snapshot_table,
                "$skip": f"@length({array})",
                "$top": 1,
            },
            "Check_source_completeness",
            name=EXCEL,
        ),
        "Check_end_of_table": branch(
            "and(contains(body('Probe_after_last_row'),'value'),empty(body('Probe_after_last_row')?['value']),empty(body('Probe_after_last_row')?['@odata.nextLink']))",
            {},
            {"Unconsumed_page": stop("UnreadSourceRows")},
            "Probe_after_last_row",
        ),
        "Project_rows": protected(
            select(
                f"range(0,length({array}))",
                {
                    "ordinal": "@add(item(),1)",
                    "ref": "@toUpper(" + projection(FIELDS[0]) + ")",
                    "unit": "@" + projection(FIELDS[1]),
                    "marker": "@toLower(" + projection(FIELDS[2]) + ")",
                    "hasApplicationData": f"@or(not(and({name_headers})),{applicant_values})",
                },
                "Check_end_of_table",
            )
        ),
        "Index_references": loop(
            rows,
            {
                "Named_key": branch(
                    "not(empty(item()?['ref']))",
                    {
                        "Already_seen": branch(
                            "contains(variables('Seen'),item()?['ref'])",
                            {"Note_duplicate": append("Duplicate", "@item()?['ref']")},
                            {"Note_first": append("Seen", "@item()?['ref']")},
                        )
                    },
                )
            },
            "Project_rows",
        ),
        "Pilot_rows": query(
            rows,
            f"if(contains(body('Configuration'),'unit'),{unit_filter},item()?['hasApplicationData'])",
            "Index_references",
        ),
        "Admissible_keys": query(
            pilot,
            f"and({valid_ref(row_ref)},not(contains(variables('Duplicate'),{row_ref})))",
            "Pilot_rows",
        ),
        "Read_target": connector(
            "GetItems",
            {
                **target,
                "$filter": f"@concat('FlowScope eq ''',{cfg('scope')},'''')",
            },
            "Admissible_keys",
            pages=True,
        ),
        "Check_target_completeness": branch(
            f"and(less(length(body('Read_target')?['value']),{PAGE_LIMIT}),empty(body('Read_target')?['@odata.nextLink']))",
            {},
            {"Target_paging_incomplete": stop("TargetPagingIncomplete")},
            "Read_target",
        ),
        "Each_pilot_row": loop(pilot, source_decision, "Check_target_completeness"),
        "Pilot_keys": select(pilot, "@item()?['ref']", "Each_pilot_row"),
        "Missing_cases": query(
            "body('Read_target')?['value']",
            f"not(contains(body('Pilot_keys'),{target_key('item()')}))",
            "Pilot_keys",
        ),
        "Each_missing_case": loop(
            "body('Missing_cases')",
            {
                "Mark_if_reconcilable": branch(
                    f"and({apply},{complete_pilot_keys},not(equals({absent}?['SourcePresence'],'{ABSENT}')))",
                    mark,
                ),
                "Record_missing": append(
                    "Missing", "@" + absent + "?['ApplicationRef']", "Mark_if_reconcilable"
                ),
            },
            "Missing_cases",
        ),
        "Run_receipt": compose(
            {
                "scope": "@" + cfg("scope"),
                "mode": "@" + cfg("mode"),
                "run": "@" + run,
                "sourceVersion": "@" + tag,
                "snapshot": "@body('Create_snapshot')?['Name']",
                "readAtUtc": "@utcNow()",
                "tableCount": f"@length({array})",
                "pilotCount": f"@length({pilot})",
                "admissibleCount": "@length(body('Admissible_keys'))",
                "absenceReviewEligible": "@" + complete_pilot_keys,
                "disposition": "@if(empty(body('Admissible_keys')),'Held - no admissible pilot keys','Reconciled with recorded dispositions')",
                "sourceRows": "@variables('Decisions')",
                "missingTargetReferences": "@variables('Missing')",
            },
            "Each_missing_case",
        ),
        "Save_receipt": connector(
            "CreateFile",
            {
                "dataset": "@" + cfg("stageSite"),
                "folderPath": "@" + cfg("receiptFolder"),
                "name": f"@concat('selection-',{run},'.json')",
                "body": "@string(outputs('Run_receipt'))",
            },
            "Run_receipt",
            mutation=True,
        ),
    }
    return {
        "$schema": "https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2016-06-01/workflowdefinition.json#",
        "contentVersion": "1.0.0.0",
        "parameters": {
            "$authentication": {"type": "SecureObject", "defaultValue": {}},
            "$connections": {"type": "Object", "defaultValue": {}},
            SETTING: {
                "type": "String",
                "defaultValue": "",
                "metadata": {"schemaName": "jmow_SelectionSheetPilot"},
            },
        },
        "triggers": {
            "Scheduled_refresh": {
                "type": "Recurrence",
                "recurrence": {"frequency": "Day", "interval": 1},
                "runtimeConfiguration": {"concurrency": {"runs": 1}},
            }
        },
        "actions": actions,
        "outputs": {},
    }


def create_only_definition():
    """Build the policy-compatible refresh; never modify an existing List item.

    The conditional-update definition remains available for later platform
    qualification, but is not included in this release.
    """
    result = deepcopy(conditional_definition())
    actions = result["actions"]
    schema = actions["Configuration"]["inputs"]["schema"]
    for prop in schema["properties"].values():
        prop.pop("pattern", None)
        prop.get("items", {}).pop("pattern", None)

    def safe_identifier(value, forbidden):
        # URI encoding rejects spaces, quotes and non-ASCII text; explicitly
        # exclude punctuation that an implementation may leave unescaped.
        checks = [f"equals(uriComponent({value}),{value})"]
        for character in forbidden:
            literal = "'" + character.replace("'", "''") + "'"
            checks.append(f"not(contains({value},{literal}))")
        return "and(" + ",".join(checks) + ")"

    list_id = cfg("listId")
    hex_chars = f"toLower(replace({list_id},'-',''))"
    for character in "0123456789abcdef":
        hex_chars = f"replace({hex_chars},'{character}','')"
    guid_test = (
        f"and(equals(length({list_id}),36),equals(length(replace({list_id},'-','')),32),"
        f"empty({hex_chars}),equals(substring({list_id},8,1),'-'),"
        f"equals(substring({list_id},13,1),'-'),equals(substring({list_id},18,1),'-'),"
        f"equals(substring({list_id},23,1),'-'))"
    )
    scope, prefix = cfg("scope"), cfg("refPrefix")
    checks = [
        f"empty(intersection({cfg('receivedValues')},{cfg('outstandingValues')}))",
        f"not(equals({cfg('snapshotFolder')},{cfg('receiptFolder')}))",
        "empty(body('Invalid_markers'))",
        guid_test,
        f"lessOrEquals(length({scope}),70)",
        safe_identifier(scope, ".~!'()*"),
        f"lessOrEquals(length({prefix}),20)",
        f"equals(toUpper({prefix}),{prefix})",
        safe_identifier(prefix, "_.~!'()*"),
    ]
    checks.extend(f"startsWith({cfg(key)},'https://')" for key in ("sourceSite", "stageSite", "listSite"))
    checks.extend(f"startsWith({cfg(key)},'/')" for key in ("snapshotFolder", "receiptFolder"))
    actions["Invalid_markers"] = query(
        f"union({cfg('receivedValues')},{cfg('outstandingValues')})",
        "or(empty(item()),not(equals(item(),toLower(trim(item())))))",
        "Missing",
    )
    actions["Check_rules"] = branch(
        "and(" + ",".join(checks) + ")",
        {},
        {"Invalid_configuration": stop("InvalidPilotRulesOrFolders")},
        "Invalid_markers",
    )
    del actions["Key_column"]
    del actions["Check_unique_index"]
    actions["Check_apply_preflight"] = branch(
        f"or(equals({cfg('mode')},'Preview'),and("
        f"equals(coalesce({cfg('uniqueKeyVerifiedForListId')},''),{list_id}),"
        f"equals(coalesce({cfg('applicationKeysConfirmed')},false),true),"
        f"equals(coalesce({cfg('markerValuesConfirmed')},false),true)))",
        {},
        {"Missing_preflight": stop("ApplyPreflightRequired")},
        "Check_rules",
    )
    actions["Source_before"]["runAfter"] = {"Check_apply_preflight": ["Succeeded"]}

    per_row = actions["Each_pilot_row"]["actions"]
    decision = per_row["Decision"]["inputs"]
    assert "'Update','Unchanged'" in decision
    per_row["Decision"]["inputs"] = decision.replace(
        "'Update','Unchanged'",
        "'Held - changed',if(equals(outputs('Source_status'),'Needs review'),"
        "'Held - source needs review','Unchanged')",
    )
    create = per_row["Apply_source_change"]["actions"]["Create_or_update"]["actions"]["Create_case"]
    parameters = create["inputs"]["parameters"]
    fields = [key for key in parameters if key.startswith("item/")]
    parameters["item"] = {key.removeprefix("item/"): parameters.pop(key) for key in fields}
    per_row["Apply_source_change"] = branch(
        f"and(equals({cfg('mode')},'Apply'),equals(outputs('Decision'),'Create'))",
        {"Create_case": create},
        after="Decision",
    )
    recorded = per_row["Record_source_row"]["inputs"]["value"]
    recorded["proposedSourceStatus"] = "@outputs('Source_status')"
    recorded["existingSourceStatus"] = (
        "@if(equals(length(body('Find_existing')),1),"
        "coalesce(first(body('Find_existing'))?['SourceStatus'],''),'')"
    )
    actions["Each_missing_case"]["actions"] = {
        "Report_if_unambiguous": branch(
            "and(not(empty(body('Pilot_rows'))),"
            "equals(length(body('Admissible_keys')),length(body('Pilot_rows'))))",
            {"Record_missing": append("Missing", "@items('Each_missing_case')?['ApplicationRef']")},
        )
    }
    actions["Run_receipt"]["inputs"]["disposition"] = (
        "@if(empty(body('Admissible_keys')),'Held - no admissible pilot keys',"
        "'Completed - changes and missing cases held for review')"
    )
    return result


def set_variable(name, value, after=None):
    return step("SetVariable", after, inputs={"name": name, "value": value})


def version_checked_definition():
    """Reconcile recognised workbook changes with one conditional List write."""
    result = create_only_definition()
    actions = result["actions"]
    actions["Update_outcome"] = step(
        "InitializeVariable",
        "Missing",
        inputs={"variables": [{"name": "UpdateOutcome", "type": "String", "value": ""}]},
    )
    actions["Invalid_markers"]["runAfter"] = {"Update_outcome": ["Succeeded"]}
    per_row = actions["Each_pilot_row"]["actions"]
    source = "items('Each_pilot_row')"
    candidate = "first(body('Find_existing'))"
    proposed = "outputs('Source_status')"

    def same_unit(row):
        return f"equals(toLower(string(coalesce({row}?['Unit'],''))),toLower({source}?['unit']))"

    per_row["Decision"]["inputs"] = per_row["Decision"]["inputs"].replace(
        "'Held - changed'",
        f"if(equals({proposed},'Needs review'),'Held - source needs review',"
        f"if({same_unit(candidate)},'Would update','Held - unit changed'))",
    )
    item_id = f"{candidate}?['ID']"
    uri = f"concat('_api/web/lists(guid''',{cfg('listId')},''')/items(',string({item_id}),')')"
    before, after = "body('Read_case_for_update')?['d']", "body('Read_case_after_update')?['d']"
    tag = f"{before}?['__metadata']?['etag']"
    item_type = f"{before}?['__metadata']?['type']"

    def same_case(row):
        return (
            f"and(equals(string(coalesce({row}?['Id'],{row}?['ID'],'')),string({item_id})),"
            f"equals({target_key(row)},{source}?['ref']),equals({row}?['FlowScope'],{cfg('scope')}),"
            f"{same_unit(row)})"
        )

    def desired_state(row):
        return (
            f"and(equals({row}?['SourceStatus'],{proposed}),equals({row}?['SourcePresence'],'{PRESENT}'))"
        )

    preimage_fields = ("SourceStatus", "SourcePresence", "SourceVersion")
    source_state_unchanged = (
        "and("
        + ",".join(
            f"equals(coalesce({before}?['{field}'],''),coalesce({candidate}?['{field}'],''))"
            for field in preimage_fields
        )
        + ")"
    )
    cleaned_tag = f"trim(string(coalesce({tag},'')))"
    version_ok = f"and({same_case(before)},not(empty({cleaned_tag})),not(equals({cleaned_tag},'*')),not(empty({item_type})))"
    readiness = (
        f"@if(not({version_ok}),'Held - target identity or version changed',"
        f"if({desired_state(before)},'Unchanged',"
        f"if({source_state_unchanged},'Ready','Held - target source changed')))"
    )
    payload = "outputs('Versioned_fields')"
    stamp = "yyyy-MM-ddTHH:mm:ssZ"
    written_at = f"{after}?['SourceCheckedAt']"
    same_timestamp = f"if(empty({written_at}),false,equals(formatDateTime({written_at},'{stamp}'),{payload}?['SourceCheckedAt']))"
    verified = (
        f"and({same_case(after)},{desired_state(after)},"
        f"equals({after}?['SourceVersion'],{payload}?['SourceVersion']),{same_timestamp})"
    )
    unknown = "Held - update not verified"
    failed = ["Failed", "TimedOut"]
    conditional_actions = {
        "Versioned_fields": compose(
            {
                "__metadata": {"type": "@" + item_type},
                "SourceStatus": "@" + proposed,
                "SourcePresence": PRESENT,
                "SourceVersion": "@body('Source_before')?['ETag']",
                "SourceCheckedAt": f"@formatDateTime(utcNow(),'{stamp}')",
            }
        ),
        "Merge_versioned_case": sp_http(
            "POST",
            uri,
            "Versioned_fields",
            headers={
                "Content-Type": "application/json;odata=verbose",
                "X-HTTP-Method": "MERGE",
                "IF-MATCH": "@" + tag,
            },
            payload=f"@string({payload})",
        ),
        "Resolve_merge": branch(
            "equals(string(coalesce(outputs('Merge_versioned_case')?['statusCode'],'')),'412')",
            {"Record_conflict": set_variable("UpdateOutcome", "Held - version conflict")},
            {
                "Read_case_after_update": sp_http("GET", uri),
                "Record_verified_update": set_variable(
                    "UpdateOutcome",
                    f"@if({verified},'Updated - verified','{unknown}')",
                    "Read_case_after_update",
                ),
                "Record_unreadable_update": set_variable(
                    "UpdateOutcome", unknown, {"Read_case_after_update": failed}
                ),
            },
            {"Merge_versioned_case": ["Succeeded", *failed]},
        ),
    }
    per_row["Clear_update_outcome"] = set_variable("UpdateOutcome", "", "Apply_source_change")
    per_row["Check_versioned_update"] = branch(
        f"and(equals({cfg('mode')},'Apply'),equals(outputs('Decision'),'Would update'))",
        {
            "Read_case_for_update": sp_http("GET", uri),
            "Classify_current_item": compose(readiness, "Read_case_for_update"),
            "Record_read_failure": set_variable(
                "UpdateOutcome", "Held - item read failed", {"Read_case_for_update": failed}
            ),
            "Apply_if_current": branch(
                "equals(outputs('Classify_current_item'),'Ready')",
                conditional_actions,
                {"Record_held_update": set_variable("UpdateOutcome", "@outputs('Classify_current_item')")},
                "Classify_current_item",
            ),
        },
        after="Clear_update_outcome",
    )
    record = per_row["Record_source_row"]
    record["runAfter"] = {"Check_versioned_update": ["Succeeded"]}
    record["inputs"]["value"]["action"] = (
        "@if(empty(variables('UpdateOutcome')),outputs('Decision'),variables('UpdateOutcome'))"
    )
    actions["Run_receipt"]["inputs"]["disposition"] = (
        "@if(empty(body('Admissible_keys')),'Held - no admissible pilot keys','Completed - see source row dispositions')"
    )
    return result


def definition():
    """Return the create-only workflow used by the release."""
    return create_only_definition()
