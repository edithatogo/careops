"""Offline candidate for a positional workbook mirror flow.

Excel connector paging, positional column access and SharePoint field behavior must
be qualified before this contract can be translated into a native flow.
"""



# This definition is an offline candidate. Connector behaviors and the protected
# run history must be qualified in the selected nonproduction environment.
def definition(headers):
    import hashlib
    import json

    from selection_sheet.flow import EXCEL, PAGE_LIMIT, connector, protected, query
    from workflow_support import branch, compose, loop, parse, step, stop

    if not headers or len(headers) > 500 or len(set(headers)) != len(headers):
        raise ValueError("Table headers must be nonempty, distinct and at most 500")
    if any(not isinstance(header, str) or not header for header in headers):
        raise ValueError("Each table header must be a nonempty string")
    param = lambda name: f"body('Configuration')?['{name}']"
    source = {"dataset": "@" + param("sourceSite"), "id": "@" + param("sourceFile")}
    excel = {"source": "@" + param("excelLocation"), "drive": "@" + param("excelDrive"),
             "file": "@" + param("sourceFile"), "table": "@" + param("table")}
    target = {"dataset": "@" + param("listSite"), "table": "@" + param("listId")}
    rows = "body('Read_table')?['value']"
    targets = "body('Read_mirror')?['value']"
    position = "items('Each_source_position')"
    ordinal = position + "?['SourceOrdinal']"
    source_projection = {"SourceOrdinal": "@add(item(),1)", "SourcePresent": True}
    mirror_projection = {"SourceOrdinal": "@item()?['SourceOrdinal']", "SourcePresent": "@equals(item()?['SourcePresent'],true)"}
    for i, header in enumerate(headers, 1):
        name = f"Source{i:03d}"
        key = header.replace("'", "''")
        source_projection[name] = f"@string(coalesce({rows}[item()]?['{key}'],''))"
        mirror_projection[name] = f"@string(coalesce(item()?['{name}'],''))"
    fields = {f"item/Source{i:03d}": f"@{position}?['Source{i:03d}']" for i in range(1, len(headers) + 1)}
    values = {"item/Title": f"@concat('Row ',string({ordinal}))", "item/SourceOrdinal": "@" + ordinal,
              "item/SourcePresent": True, "item/SourceVersion": "@body('Source_before')?['ETag']", **fields}
    found = "body('Find_position')"
    each = {
        "Find_position": protected(query(targets, f"equals(item()?['SourceOrdinal'],{ordinal})")),
        "Create_or_update": branch(
            f"empty({found})",
            {"Create_position": connector("PostItem", {**target, **values}, mutation=True)},
            {"Update_position": connector("PatchItem", {**target, "id": f"@first({found})?['ID']", **values}, mutation=True)},
            after="Find_position"),
    }
    missing = {"Mark_absent": connector("PatchItem", {**target, "id": "@item()?['ID']",
               "item/SourceOrdinal": "@item()?['SourceOrdinal']", "item/SourcePresent": False,
               "item/SourceVersion": "@body('Source_before')?['ETag']"}, mutation=True)}
    header_checks = ["contains(item(),'" + h.replace("'", "''") + "')" for h in headers]
    header_actions = {}
    source_for_check = rows
    previous = "Source_after"
    for offset in range(0, len(header_checks), 20):
        name = f"Rows_with_headers_{offset // 20 + 1}"
        header_actions[name] = protected(query(source_for_check, "and(" + ",".join(header_checks[offset:offset + 20]) + ")", previous))
        source_for_check = f"body('{name}')"
        previous = name
    marker = "body('Read_control')?['value']"
    marker_values = {"item/Title": "Mirror control", "item/SourceOrdinal": 0,
                     "item/SourcePresent": False, "item/SourceBinding": "@outputs('Source_binding')"}
    pending_values = {**marker_values, "item/SourceVersion": "PENDING"}
    complete_values = {**marker_values, "item/SourceVersion": "@concat('COMPLETE:',body('Source_before')?['ETag'])",
                       "item/SourceReconciledAt": "@utcNow()"}
    marker_id = f"if(empty({marker}),body('Create_pending')?['ID'],first({marker})?['ID'])"
    refresh = {
        "Read_table": connector("GetItems", excel, name=EXCEL, pages=True),
        "Probe_source_end": connector("GetItems", {**excel, "$skip": f"@length({rows})", "$top": 1}, "Read_table", name=EXCEL),
        "Read_mirror": connector("GetItems", {**target, "$orderby": "ID asc"}, "Probe_source_end", pages=True),
        "Probe_mirror_end": connector("GetItems", {**target, "$filter": f"@concat('ID gt ',string(if(empty({targets}),0,last({targets})?['ID'])))", "$top": 1}, "Read_mirror"),
        "Source_after": connector("GetFileMetadata", source, "Probe_mirror_end"),
        **header_actions,
        "Check_complete_and_stable": branch(
            f"and(not(empty(body('Source_before')?['ETag'])),equals(body('Source_before')?['ETag'],body('Source_after')?['ETag']),"
            f"equals(body('Source_before')?['Id'],body('Source_after')?['Id']),"
            f"contains(body('Read_table'),'value'),contains(body('Read_mirror'),'value'),"
            f"less(length({rows}),{PAGE_LIMIT}),less(length({targets}),{PAGE_LIMIT}),"
            f"empty(body('Read_table')?['@odata.nextLink']),empty(body('Read_mirror')?['@odata.nextLink']),"
            f"contains(body('Probe_source_end'),'value'),empty(body('Probe_source_end')?['value']),empty(body('Probe_source_end')?['@odata.nextLink']),"
            f"contains(body('Probe_mirror_end'),'value'),empty(body('Probe_mirror_end')?['value']),empty(body('Probe_mirror_end')?['@odata.nextLink']),"
            f"equals(length({source_for_check}),length({rows})))",
            {"Project_source": step("Select", inputs={"from": f"@range(0,length({rows}))", "select": source_projection}),
             "Mirror_rows": query(targets, "greater(item()?['SourceOrdinal'],0)", "Project_source"),
             "Mirror_ordinals": step("Select", "Mirror_rows", inputs={"from": "@body('Mirror_rows')", "select": "@item()?['SourceOrdinal']"}),
             "Check_unique_ordinals": branch(
                 f"and(equals(length(body('Mirror_ordinals')),length(union(body('Mirror_ordinals'),body('Mirror_ordinals')))),equals(add(length(body('Mirror_rows')),length({marker})),length({targets})))",
                 {"Project_mirror": step("Select", inputs={"from": "@body('Mirror_rows')", "select": mirror_projection}),
                  "Unchanged_positions": compose("@intersection(body('Project_source'),body('Project_mirror'))", "Project_mirror"),
                  "Changed_positions": query("body('Project_source')", "not(contains(outputs('Unchanged_positions'),item()))", "Unchanged_positions"),
                  "Trailing_positions": query("body('Mirror_rows')", f"and(greater(item()?['SourceOrdinal'],length({rows})),not(equals(item()?['SourcePresent'],false)))", "Changed_positions"),
                  "Set_pending": branch(
                      f"empty({marker})",
                      {"Create_pending": connector("PostItem", {**target, **pending_values}, mutation=True)},
                      {"Update_pending": connector("PatchItem", {**target, "id": f"@first({marker})?['ID']", **pending_values}, mutation=True)}, "Trailing_positions"),
                  "Each_source_position": loop("body('Changed_positions')", each, "Set_pending"),
                  "Each_mirror_position": loop("body('Trailing_positions')", missing, "Each_source_position"),
                  "Source_final": connector("GetFileMetadata", source, "Each_mirror_position"),
                  "Check_final_version": branch(
                      "and(equals(body('Source_before')?['Id'],body('Source_final')?['Id']),equals(body('Source_before')?['ETag'],body('Source_final')?['ETag']))",
                      {"Save_completed_version": connector("PatchItem", {**target, "id": "@" + marker_id, **complete_values}, mutation=True)},
                      {"Changed_during_apply": stop("SourceChangedDuringApply")}, "Source_final")},
                 {"Duplicate_or_invalid_ordinal": stop("DuplicateOrInvalidOrdinal")}, "Mirror_ordinals")},
            {"Incomplete_or_changed": stop("IncompleteOrChangedSourceOrMirror")}, previous),
    }
    unique = refresh["Check_complete_and_stable"]["actions"]["Check_unique_ordinals"]
    apply_actions = unique["actions"]
    source_ordinals = "body('Source_ordinals')"
    mirror_ordinals = "body('Mirror_ordinals')"
    projected = (f"add(add(length({targets}),sub(length(union({source_ordinals},{mirror_ordinals})),"
                 f"length({mirror_ordinals}))),if(empty({marker}),1,0))")
    unique["actions"] = {
        "Source_ordinals": step("Select", inputs={"from": f"@range(0,length({rows}))", "select": "@add(item(),1)"}),
        "Check_capacity": branch(f"less({projected},{PAGE_LIMIT})", apply_actions,
                                 {"Capacity_exceeded": stop("MirrorCapacityExceeded")}, "Source_ordinals"),
    }
    required = ("sourceSite", "sourceFile", "excelLocation", "excelDrive", "table", "listSite", "listId")
    fingerprint = hashlib.sha256(json.dumps(headers, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()
    binding = "string(createArray(" + ",".join(param(name) for name in required) + ",'" + fingerprint + "'))"
    actions = {
        "Unqualified_source": stop("SourceIdentityAndSchemaNotQualified"),
        "Configuration": parse("@json(parameters('Workbook mirror configuration (jmow_WorkbookMirrorConfig)'))",
                               {"type": "object", "required": list(required), "additionalProperties": False,
                                "properties": {name: {"type": "string", "minLength": 1} for name in required}}, "Unqualified_source"),
        "Source_binding": compose("@" + binding, "Configuration"),
        "Source_before": connector("GetFileMetadata", source, "Source_binding"),
        "Read_control": connector("GetItems", {**target, "$filter": "SourceOrdinal eq 0", "$top": 2}, "Source_before"),
        "Check_control": branch(
            f"and(not(empty(body('Source_before')?['Id'])),not(empty(body('Source_before')?['ETag'])),contains(body('Read_control'),'value'),lessOrEquals(length({marker}),1),empty(body('Read_control')?['@odata.nextLink']))",
            {"Refresh_if_changed": branch(
                f"if(empty({marker}),true,if(and(equals(first({marker})?['SourceVersion'],concat('COMPLETE:',body('Source_before')?['ETag'])),equals(first({marker})?['SourceBinding'],outputs('Source_binding'))),if(empty(first({marker})?['SourceReconciledAt']),true,or(lessOrEquals(ticks(first({marker})?['SourceReconciledAt']),sub(ticks(utcNow()),864000000000)),greater(ticks(first({marker})?['SourceReconciledAt']),ticks(utcNow())))),true))",
                refresh)},
            {"Invalid_control": stop("InvalidControlOrSource")}, "Read_control"),
    }
    actions["Unqualified_source"]["inputs"]["runError"]["message"] = (
        "Source file identity and exact table schema require native qualification before this flow can run."
    )

    def protect_nested(action):
        protected(action)
        for child in action.get("actions", {}).values():
            protect_nested(child)
        for child in action.get("else", {}).get("actions", {}).values():
            protect_nested(child)

    for action in actions.values():
        protect_nested(action)
    return {
        "$schema": "https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2016-06-01/workflowdefinition.json#",
        "contentVersion": "1.0.0.0",
        "parameters": {"$authentication": {"type": "SecureObject", "defaultValue": {}},
                       "$connections": {"type": "Object", "defaultValue": {}},
                       "Workbook mirror configuration (jmow_WorkbookMirrorConfig)": {"type": "String", "defaultValue": "",
                           "metadata": {"schemaName": "jmow_WorkbookMirrorConfig"}}},
        "triggers": {"Scheduled_refresh": {"type": "Recurrence", "recurrence": {"frequency": "Minute", "interval": 15},
                          "runtimeConfiguration": {"concurrency": {"runs": 1}}}},
        "actions": actions, "outputs": {},
    }
