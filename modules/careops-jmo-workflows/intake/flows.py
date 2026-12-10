"""Build Forms intake and the SharePoint actions shared with campaign intake."""

import json

from clinician_onboarding.validation import parse_json_schema
from workflow_support import api, append, branch, compose, loop, parse, step, stop

from .contracts import (
    ANSWERS,
    FORMS_PENDING,
    PROFILE,
    REVISION,
    SUPERVISOR_NEXT,
    UNIQUE_FIELDS,
    WORKER_NEXT,
    list_columns,
    record,
)
from .target import INTAKE_RESOURCES
from .text_validation import RESPONSE_ID, record_formats

FORMS = "shared_microsoftforms"
ALL = ["Succeeded", "Failed", "TimedOut"]


def param(name):
    return f"parameters('{name} (jmow_{name})')"


def problem(code, key="", after=None):
    return append("Issues", {"reason": code, "key": key}, after)


def reject_unless(condition, code, after):
    return branch(condition, {}, {"Reject_" + code: stop(code)}, after)


def checked_json(label, content, schema, after=None):
    return {
        label: parse(content, parse_json_schema(schema), after),
        "Check_" + label + "_text": reject_unless(
            record_formats(f"body('{label}')", schema), label + "FormatInvalid", label
        ),
    }


def list_params(table):
    return {"dataset": "@" + param("Site"), "table": "@" + param(table)}


def lookup(table, key, after=None, *, parameters=list_params):
    action = api(
        "GetItems",
        {**parameters(table), "$filter": f"@concat('IntakeKey eq ''',{key[1:]},'''')", "$top": 2},
        after,
    )
    action["inputs"]["retryPolicy"] = {"type": "none"}
    return action


def first_row(rows):
    return f"first(union({rows},json('[{{}}]')))"


def item_uri(table, item_id):
    return f"@concat('_api/web/lists(guid''',{param(table)},''')/items(',string({item_id}),')')"


VERBOSE = "application/json;odata=verbose"


def read_item(table, item_id, after):
    return api(
        "HttpRequest",
        {
            "dataset": "@" + param("Site"),
            "parameters/method": "GET",
            "parameters/uri": item_uri(table, item_id),
            "parameters/headers": {"Accept": VERBOSE},
        },
        after,
    )


def etag_available(row):
    tag = f"{row}?['__metadata']?['etag']"
    return f"and(not(empty({tag})),not(equals({tag},'*')),not(empty({row}?['__metadata']?['type'])))"


def merge_item(table, item_id, row, values, label):
    """Patch only named fields, using the ETag of the just-read item."""
    payload = "Patch_fields_" + label
    data = {"__metadata": {"type": f"@{row}?['__metadata']?['type']"}, **values}
    patch = api(
        "HttpRequest",
        {
            "dataset": "@" + param("Site"),
            "parameters/method": "POST",
            "parameters/uri": item_uri(table, item_id),
            "parameters/headers": {
                "Accept": VERBOSE,
                "Content-Type": VERBOSE,
                "X-HTTP-Method": "MERGE",
                "IF-MATCH": f"@{row}?['__metadata']?['etag']",
            },
            "parameters/body": f"@string(outputs('{payload}'))",
        },
        payload,
    )
    patch["inputs"]["retryPolicy"] = {"type": "none"}
    return {payload: compose(data), "Merge_" + label: patch}


def unique_write(
    label,
    table,
    key,
    snapshot,
    fields,
    on_match,
    on_change=None,
    after=None,
    *,
    json_snapshot=False,
    compare_snapshot=True,
    checks=(),
    create_when=None,
    parameters=list_params,
    item_body=True,
):
    """Creating first lets the SharePoint unique index arbitrate simultaneous attempts."""
    create, read = "Create_" + label, "Read_" + label
    stored = first_row(f"outputs('Rows_{label}')")
    item = {"Title": key, "IntakeKey": key, "SourceSnapshot": snapshot, **fields}
    body = {"item": item} if item_body else {"item/" + k: v for k, v in item.items()}
    create_params = {**parameters(table), **body}
    key_expr = key[1:]
    expected = snapshot[1:] if snapshot.startswith("@") else f"'{snapshot}'"
    observed = f"{stored}?['SourceSnapshot']"
    if json_snapshot:
        observed = f"json(coalesce({observed},'{{}}'))"
        expected = f"json({expected})"
    same_key = f"equals({stored}?['IntakeKey'],{key_expr})"
    supplied_checks = [*checks]
    if compare_snapshot:
        supplied_checks.append(f"equals({observed},{expected})")
    if "ApplicationId" in fields:
        supplied_checks.append(f"equals({stored}?['ApplicationId'],{fields['ApplicationId'][1:]})")
    one = f"equals(length(outputs('Rows_{label}')),1)"
    identity = f"and({one},{same_key})"
    condition = "and(" + ",".join([one, same_key, *supplied_checks]) + ")"
    otherwise = {
        "Unresolved_" + label: problem(
            f"@if({one},'Stored content or relationship differs','Exact row unconfirmed')", key
        )
    }
    if on_change is not None:
        otherwise = {"Changed_" + label: branch(identity, on_change, otherwise)}
    post = api("PostItem", create_params, after)
    post["inputs"]["retryPolicy"] = {"type": "none"}
    if create_when is not None:
        add = "Add_" + label
        post["runAfter"] = {}
        post = branch(
            create_when,
            {
                add: post,
                "Check_" + label: compose("Read the exact key after the create attempt.", {add: ALL}),
            },
            after=after,
        )
    query = lookup(table, key, parameters=parameters)

    def set_readback(value, depends):
        return step("SetVariable", depends, inputs={"name": "Readback", "value": value})

    clear = {"rows": [], "failed": False}
    ok, err = "Found_" + label, "Read_error_" + label
    settled = "or(variables('Readback')?['failed'],not(empty(variables('Readback')?['rows'])))"
    # Each run has its own readback variable. Nested write loops run sequentially.
    poll = step(
        "Until",
        "Clear_" + label,
        expression="@" + settled,
        limit={"count": 3, "timeout": "PT30S"},
        actions={
            read: query,
            ok: set_readback({"rows": f"@body('{read}')?['value']", "failed": False}, read),
            err: set_readback({"rows": [], "failed": True}, {read: ["Failed", "TimedOut"]}),
            "Wait_if_empty_" + label: branch(
                "not(" + settled + ")",
                {"Wait_" + label: step("Wait", inputs={"interval": {"count": 5, "unit": "Second"}})},
                after={ok: ["Succeeded", "Skipped"], err: ["Succeeded", "Skipped"]},
            ),
        },
    )
    return {
        create: post,
        "Clear_" + label: set_readback(clear, {create: ALL}),
        "Poll_" + label: poll,
        "Rows_" + label: step("Compose", "Poll_" + label, inputs="@variables('Readback')?['rows']"),
        "Resolve_" + label: branch(condition, on_match, otherwise, "Rows_" + label),
        "Poll_failed_" + label: problem(
            "Readback timed out", key, {"Poll_" + label: ["Failed", "TimedOut"]}
        ),
    }


def row_id(label):
    return f"first(outputs('Rows_{label}'))?['ID']"


def supervisor_actions(label, key, application, service, term, fields=None):
    task_key = f"@concat('supervisor/',{key[1:]})"
    # A placement request contains no contact details or recruitment evidence.
    task = {
        "ApplicationId": f"@{application}?['ID']",
        "CaseReference": f"@{application}?['CaseReference']",
        "Service": service,
        "Term": term,
        "NextStep": SUPERVISOR_NEXT,
        **(fields or {}),
    }
    return unique_write(label, "SupervisorTasks", task_key, service, task, {})


def preflight():
    list_uri = "@concat('_api/web/lists(guid''',item()?['id'],''')?$select=Id,EnableVersioning')"
    fields_uri = (
        "@concat('_api/web/lists(guid''',item()?['id'],''')/fields?"
        "$select=InternalName,TypeAsString,Indexed,Required,EnforceUniqueValues&$filter=',item()?['filter'])"
    )

    def get(uri, after=None):
        return api(
            "HttpRequest",
            {
                "dataset": "@" + param("Site"),
                "parameters/method": "GET",
                "parameters/uri": uri,
                "parameters/headers": {"Accept": "application/json;odata=nometadata"},
            },
            after,
        )

    shape = {
        "name": "@item()?['InternalName']",
        "type": "@item()?['TypeAsString']",
        "uniqueKey": "@and(contains(json('"
        + json.dumps(UNIQUE_FIELDS)
        + "'),item()?['InternalName']),equals(item()?['Required'],true),equals(item()?['Indexed'],true),equals(item()?['EnforceUniqueValues'],true))",
    }
    check_fields = loop(
        "items('Check_lists')?['columns']",
        {
            "Check_field": branch(
                "contains(body('Column_shapes'),item())",
                {},
                {
                    "Invalid_field": problem(
                        "Missing or incompatible field",
                        "@concat(items('Check_lists')?['table'],'.',item()?['name'])",
                    )
                },
            )
        },
        "Column_shapes",
    )
    fields = {
        "Fields_metadata": get(fields_uri),
        "Column_shapes": step(
            "Select",
            "Fields_metadata",
            inputs={"from": "@body('Fields_metadata')?['value']", "select": shape},
        ),
        "Required_fields": check_fields,
    }
    return loop(
        "outputs('Required_lists')",
        {
            "List_metadata": get(list_uri),
            "Check_versioning": branch(
                "and(equals(body('List_metadata')?['EnableVersioning'],true),equals(toLower(body('List_metadata')?['Id']),toLower(item()?['id'])))",
                {},
                {"Invalid_list": problem("Incorrect list or versioning", "@item()?['table']")},
                "List_metadata",
            ),
            "Check_columns": branch("not(empty(item()?['columns']))", fields, after="Check_versioning"),
        },
        "Required_lists",
    )


def required_list(table):
    fields = [] if table in ("CampaignLibrary", "RecruitmentDocuments") else list_columns(table)
    return {
        "id": "@" + param(table),
        "table": table,
        "columns": fields,
        "filter": " or ".join(f"InternalName eq '{field['name']}'" for field in fields),
    }


def common(tables):
    return {
        **checked_json("Profile", "@json(" + param("IntakeProfile") + ")", PROFILE),
        "Init_readback": step(
            "InitializeVariable",
            "Init_results",
            inputs={
                "variables": [
                    {"name": "Readback", "type": "object", "value": {"rows": [], "failed": False}}
                ]
            },
        ),
        "Init_issues": step(
            "InitializeVariable",
            "Check_Profile_text",
            inputs={"variables": [{"name": "Issues", "type": "array", "value": []}]},
        ),
        "Init_results": step(
            "InitializeVariable",
            "Init_issues",
            inputs={"variables": [{"name": "Results", "type": "array", "value": []}]},
        ),
        "Required_lists": step(
            "Compose", "Init_readback", inputs=[required_list(t) for t in ("SourceBindings", *tables)]
        ),
        "Check_lists": preflight(),
        "Read_registration": api(
            "GetItems",
            {
                "dataset": "@" + param("Site"),
                "table": "@" + param("SourceBindings"),
                "$filter": "@concat('IntakeKey eq ''',body('Profile')?['namespace'],'''')",
                "$top": 2,
            },
            "Check_lists",
        ),
        "One_registration": branch(
            "equals(length(body('Read_registration')?['value']),1)",
            {},
            {"Stop_unregistered": stop("SourceRegistrationMissing")},
            "Read_registration",
        ),
        "Expected_binding": step(
            "Compose",
            "One_registration",
            inputs={
                "profile": "@body('Profile')",
                **{k: "@" + param(k) for k in ("Site", *INTAKE_RESOURCES)},
            },
        ),
        "Approved_binding": branch(
            "and(equals(first(body('Read_registration')?['value'])?['SourceFormId'],body('Profile')?['formId']),equals(first(body('Read_registration')?['value'])?['ReferencePrefix'],body('Profile')?['referencePrefix']),equals(json(first(body('Read_registration')?['value'])?['SourceSnapshot']),outputs('Expected_binding')))",
            {},
            {"Stop_wrong_registration": stop("SourceRegistrationMismatch")},
            "Expected_binding",
        ),
    }


def complete(actions, after):
    actions["Finish"] = branch(
        "and(empty(variables('Issues')),not(empty(variables('Results'))))",
        {"Intake_results": step("Compose", inputs="@variables('Results')")},
        {"Review_required": stop("IntakeUnresolved")},
        after,
    )


def forms():
    actions = common(["Applications", "Reviews", "SupervisorTasks"])
    trigger = api("CreateFormWebhook", {"form_id": "@" + param("FormId")}, connector=FORMS)
    trigger.pop("runAfter")
    trigger.update(type="OpenApiConnectionWebhook", splitOn="@triggerOutputs()?['body/value']")
    actions["Run_forms"] = branch(
        "and(empty(variables('Issues')),equals(body('Profile')?['formId']," + param("FormId") + "))",
        {},
        {"Stop_binding": stop("FormBindingInvalid")},
        "Approved_binding",
    )
    # The connector takes an integer. Recognise both serializations of that identity.
    event_id = "triggerBody()?['resourceData']?['responseId']"
    actions.update(
        checked_json(
            "Response_id",
            {"value": "@" + event_id},
            record(value={"anyOf": [REVISION, {"type": "string", "pattern": RESPONSE_ID}]}),
            "Run_forms",
        )
    )
    response_id = "body('Response_number')?['value']"
    actions["Response_number"] = parse(
        {"value": "@int(body('Response_id')?['value'])"},
        record(value=REVISION),
        "Check_Response_id_text",
    )
    actions["Get_response"] = api(
        "GetFormResponseById",
        {"form_id": "@" + param("FormId"), "response_id": "@" + response_id},
        "Response_number",
        connector=FORMS,
    )
    projected = {
        k: f"@body('Get_response')?[body('Profile')?['questions']?['{k}']]" for k in ANSWERS["properties"]
    }
    actions.update(checked_json("Allowed_answers", projected, ANSWERS, "Get_response"))
    actions["Source_values"] = compose(
        {"mapEdition": "@body('Profile')?['mapEdition']", "answers": "@body('Allowed_answers')"},
        "Check_Allowed_answers_text",
    )
    actions["Forms_key"] = compose(
        f"@concat('forms/',body('Profile')?['namespace'],'/',string({response_id}))",
        "Source_values",
    )
    key = "@outputs('Forms_key')"
    reference = f"@concat('JMO-',body('Profile')?['referencePrefix'],'-',string({response_id}))"
    snapshot = "@string(outputs('Source_values'))"
    service, term = "@body('Allowed_answers')?['service']", "@body('Allowed_answers')?['term']"

    # The campaign may have opened the matched case. Only its empty Forms evidence can be filled.
    aid = row_id("form")
    latest = "body('Check_forms_case')?['d']"
    current = "body('Confirm_forms_case')?['d']"
    active = f"equals({current}?['RecordState'],'Open')"
    awaiting = f"equals({current}?['SourceSnapshot'],'{FORMS_PENDING}')"
    receipt = {
        "applicationId": "@" + aid,
        "caseReference": reference,
        "workerNextStep": WORKER_NEXT,
    }
    amendment = unique_write(
        "correction",
        "Reviews",
        key,
        snapshot,
        {"ApplicationId": "@" + aid, "NextStep": "Review changed worker answers with the original case."},
        {"Return_review": append("Results", {**receipt, "disposition": "Review"})},
        json_snapshot=True,
    )
    matching = {
        "Return_case": append("Results", {**receipt, "disposition": f"@if({active},'Received','Closed')"}),
        "Supervisor_needed": branch(
            f"and({active},equals({service[1:]},body('Profile')?['service']),"
            "equals(body('Allowed_answers')?['supervision'],'requested'))",
            supervisor_actions("form_task", key, current, service, term),
        ),
    }
    capture = merge_item(
        "Applications",
        aid,
        latest,
        {
            "SourceSnapshot": snapshot,
            "Service": f"@coalesce({latest}?['Service'],{service[1:]})",
            "Term": f"@coalesce({latest}?['Term'],{term[1:]})",
        },
        "forms",
    )
    capture["Capture_readback"] = compose("Read after the conditional write.", {"Merge_forms": ALL})
    on_found = {
        "Check_forms_case": read_item("Applications", aid, None),
        "Capture_first_answers": branch(
            f"and(equals({latest}?['IntakeKey'],{key[1:]}),equals({latest}?['SourceSnapshot'],'{FORMS_PENDING}'),"
            f"equals({latest}?['RecordState'],'Open'),{etag_available(latest)})",
            capture,
            after="Check_forms_case",
        ),
        "Confirm_forms_case": read_item("Applications", aid, "Capture_first_answers"),
        "Saved_forms_answers": branch(
            f"and(equals({current}?['IntakeKey'],{key[1:]}),not(empty({current}?['SourceSnapshot'])),"
            f"not(and({active},{awaiting})))",
            {
                "Compare_forms": branch(
                    f"or({awaiting},equals(json(if({awaiting},'{{}}',{current}?['SourceSnapshot'])),outputs('Source_values')))",
                    matching,
                    amendment,
                )
            },
            {"Unconfirmed_forms_capture": problem("First Forms answers unconfirmed", key)},
            "Confirm_forms_case",
        ),
    }
    stored = first_row("outputs('Rows_form')")
    actions.update(
        unique_write(
            "form",
            "Applications",
            key,
            snapshot,
            {
                "RecordState": "Open",
                "CaseReference": reference,
                "Service": service,
                "Term": term,
                "WorkerNextStep": WORKER_NEXT,
            },
            on_found,
            after="Forms_key",
            compare_snapshot=False,
            checks=(f"equals({stored}?['CaseReference'],{reference[1:]})",),
        )
    )
    complete(actions, "Resolve_form")
    return trigger, actions, ["IntakeProfile", "Site", "FormId", *INTAKE_RESOURCES]
