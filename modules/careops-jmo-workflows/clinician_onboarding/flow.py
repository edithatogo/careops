"""Build stopped, solution-aware SharePoint workflows for screening evidence."""

from string import ascii_uppercase

from intake.casework import EMAIL, reject_unless
from intake.contracts import REVISION, record
from intake.flows import ALL, api, branch, compose, first_row, loop, parse, step

from . import validation
from .contracts import (
    AUTHORITY,
    BINDING,
    CASE,
    CASE_REFERENCE,
    CHECKS,
    LISTS,
    PARAMETER,
    PROFILE,
    SCHEMA,
)

REQUEST = "body('Read_request')"
ACTOR = "body('Actor')?['value']"
CASE_REF = "body('Case_reference')?['value']"
CASE_ROW = "body('Case')"
PAYLOAD = "body('Payload')"
REVIEW = f"{PAYLOAD}?['review']"
FILES = f"{REVIEW}?['files']"
OUTCOME = f"{REVIEW}?['outcome']"
ISSUE = "variables('Issue')"
HANDLED = ["Succeeded", "Skipped"]


def protected(action):
    # Secure Inputs also hides outputs for Compose and Parse JSON.
    properties = ["inputs"]
    if action["type"] not in {"Compose", "ParseJson"}:
        properties.append("outputs")
    action["runtimeConfiguration"] = {"secureData": {"properties": properties}}
    return action


def parse_connector_json(value, schema, after=None):
    return parse(value, validation.parse_json_schema(schema), after)


def parse_connector_text(value, schema, after):
    # A bare string is interpreted as serialized JSON by the native action.
    return protected(parse_connector_json({"value": value}, record(value=schema), after))


def binding(field, target="body('Binding')"):
    return f"{target}?['{field}']"


def list_params(table, target="body('Binding')"):
    return {"dataset": "@" + binding("site", target), "table": "@" + binding(table, target)}


def read_item(table, item_id, after, operation="GetItem"):
    return protected(api(operation, {**list_params(table), "id": "@" + item_id}, after))


def find(table, column, value, after=None):
    return protected(
        api(
            "GetItems",
            {**list_params(table), "$filter": f"@concat('{column} eq ''',{value},'''')", "$top": 2},
            after,
        )
    )


def rows(action):
    return f"body('{action}')?['value']"


def one(action):
    return f"equals(length({rows(action)}),1)"


def row(action):
    return first_row(rows(action))


def issue(code, after=None):
    return step("SetVariable", after, inputs={"name": "Issue", "value": code})


def case_fields(row_expr, check):
    columns = {
        "id": "ID",
        "reference": "CaseReference",
        "service": "Service",
        "state": "RecordState",
        "roleRef": "OnboardingRoleRef",
        "claimsEdition": "OnboardingClaimsEdition",
        "evidenceEdition": check["edition"],
    }
    return {key: f"@{row_expr}?['{column}']" for key, column in columns.items()}


def authorize(kind, check):
    start_code, review_code = (f"onboarding-{kind}-{event}" for event in ("start", "review"))
    is_review = f"equals({REQUEST}?['ActionCode'],'{review_code}')"
    trigger_binding = f"json(parameters('{PARAMETER}'))"
    trigger = api("GetOnNewItems", list_params("requests", trigger_binding))
    trigger.pop("runAfter")
    trigger.update(
        recurrence={"frequency": "Minute", "interval": 1},
        splitOn="@triggerOutputs()?['body/value']",
        conditions=[
            {
                "expression": f"@or(equals(triggerBody()?['ActionCode'],'{start_code}'),"
                f"equals(triggerBody()?['ActionCode'],'{review_code}'))"
            },
        ],
        runtimeConfiguration={"secureData": {"properties": ["outputs"]}},
    )
    list_ids = ",".join(binding(name) for name in LISTS)
    binding_valid = validation.all_of(
        validation.site(binding("site")),
        *(validation.guid(binding(name)) for name in LISTS),
        f"equals(length(union(createArray({list_ids}),json('[]'))),{len(LISTS)})",
    )
    author = f"toLower(coalesce({REQUEST}?['Author']?['Email'],''))"
    grant = row("Find_grant")
    authority = "body('Authority')"
    authority_id, valid_from, valid_until = (
        f"{authority}?['{field}']" for field in ("authority", "validFrom", "validUntil")
    )
    actions = {
        "Binding": protected(parse_connector_json("@" + trigger_binding, PROFILE)),
        "Distinct_lists": reject_unless(
            binding_valid,
            "InvalidScreeningBindings",
            "Binding",
        ),
        "Request_id": parse("@triggerBody()?['ID']", REVISION, "Distinct_lists"),
        "Read_request": read_item("requests", "body('Request_id')", "Request_id"),
        "Actor": parse_connector_text("@" + author, EMAIL, "Read_request"),
        "Initial_request": reject_unless(
            f"and({validation.email(ACTOR)},equals({REQUEST}?['ID'],body('Request_id')),"
            f"or(equals({REQUEST}?['ActionCode'],'{start_code}'),{is_review}),"
            f"equals({REQUEST}?['ActionCode'],triggerBody()?['ActionCode']),"
            f"equals({REQUEST}?['{{VersionNumber}}'],'1.0'),"
            "equals(triggerBody()?['{VersionNumber}'],'1.0'),"
            f"equals(toLower(coalesce({REQUEST}?['Editor']?['Email'],'')),{ACTOR}),"
            f"equals(toLower(coalesce(triggerBody()?['Author']?['Email'],'')),{ACTOR}))",
            "UnverifiedScreeningRequest",
            "Actor",
        ),
        "Case_reference": parse_connector_text(f"@{REQUEST}?['Title']", CASE_REFERENCE, "Initial_request"),
        "Confirm_case_reference": reject_unless(
            validation.reference(CASE_REF, ascii_uppercase, minimum=2, maximum=120),
            "InvalidScreeningCaseReference",
            "Case_reference",
        ),
        "Find_case": find("cases", "CaseReference", CASE_REF, "Confirm_case_reference"),
        "One_case": reject_unless(
            f"and({one('Find_case')},equals({row('Find_case')}?['CaseReference'],{CASE_REF}))",
            "NoUniqueScreeningCase",
            "Find_case",
        ),
        "Case_fields": protected(compose(case_fields(row("Find_case"), check), "One_case")),
        "Case": protected(parse_connector_json("@outputs('Case_fields')", CASE, "Case_fields")),
        "Confirm_case_scope": reject_unless(
            validation.all_of(
                validation.reference(f"{CASE_ROW}?['roleRef']"),
                validation.token(f"{CASE_ROW}?['service']"),
            ),
            "InvalidScreeningCaseScope",
            "Case",
        ),
        "Is_review": compose("@" + is_review, "Confirm_case_scope"),
        "Required_role": compose(f"@if(outputs('Is_review'),'{check['role']}','workforce')", "Is_review"),
        "Grant_key": protected(
            compose(
                f"@concat('grant/',string({CASE_ROW}?['id']),'/',outputs('Required_role'),'/',{ACTOR})",
                "Required_role",
            )
        ),
        "Find_grant": find("grants", "IntakeKey", "outputs('Grant_key')", "Grant_key"),
        "One_grant": reject_unless(
            f"and({one('Find_grant')},equals({grant}?['IntakeKey'],outputs('Grant_key')))",
            "ScreeningGrantUnavailable",
            "Find_grant",
        ),
        "Authority": protected(
            parse_connector_json(f"@json({grant}?['SourceSnapshot'])", AUTHORITY, "One_grant")
        ),
        "Now": compose("@utcNow()", "Authority"),
        "Confirm_authority": reject_unless(
            f"and(equals({authority}?['actor'],{ACTOR}),"
            f"equals({authority}?['role'],outputs('Required_role')),"
            f"equals({authority}?['applicationId'],{CASE_ROW}?['id']),"
            f"equals({authority}?['service'],{CASE_ROW}?['service']),"
            f"{validation.token(authority_id)},{validation.utc(valid_from)},{validation.utc(valid_until)},"
            f"lessOrEquals(ticks({valid_from}),ticks(outputs('Now'))),"
            f"less(ticks(outputs('Now')),ticks({valid_until})))",
            "ScreeningAuthorityNotEffective",
            "Now",
        ),
    }
    return trigger, actions


def insert_once(label, table, key, snapshot, fields, after=None):
    """Post a single attempt and reconcile its effect by the required unique key."""
    before, attempt, read = f"Find_{label}", f"Try_{label}", f"Confirm_{label}"
    post = f"Create_{label}"
    columns = {"Title": "@" + key, "IntakeKey": "@" + key, "SourceSnapshot": "@" + snapshot, **fields}
    # With dynamic list bindings, the connector expects a single Item body.
    request = api("PostItem", {**list_params(table), "item": columns})
    request["inputs"]["retryPolicy"] = {"type": "none"}
    return {
        before: find(table, "IntakeKey", key, after),
        attempt: branch(
            f"empty({rows(before)})",
            {
                post: protected(request),
                f"Resolve_attempt_{label}": step("Compose", {post: ALL}, inputs="Read the exact key."),
            },
            after=before,
        ),
        read: find(table, "IntakeKey", key, attempt),
    }


def same_receipt(label, key, snapshot):
    read = f"Confirm_{label}"
    retrieved = row(read)
    return (
        f"and({one(read)},equals({retrieved}?['IntakeKey'],{key}),"
        f"equals(json(coalesce({retrieved}?['SourceSnapshot'],'{{}}')),json({snapshot})))"
    )


def event_fields(kind, event_type):
    return {
        "ApplicationId": f"@{CASE_ROW}?['id']",
        "CaseReference": f"@{CASE_ROW}?['reference']",
        "CheckType": kind,
        "RoleRef": f"@{CASE_ROW}?['roleRef']",
        "ClaimsEdition": f"@{CASE_ROW}?['claimsEdition']",
        "EvidenceEdition": f"@{CASE_ROW}?['evidenceEdition']",
        "EventType": event_type,
        "RequestId": "@body('Request_id')",
        "RecordedAt": "@outputs('Now')",
    }


def commit(kind, check, event_type, after=None):
    label = event_type.capitalize()
    key = f"concat(outputs('Check_key'),'/{event_type}')"
    snapshot = f"string(outputs('{label}_snapshot'))"
    scope = {name: f"@{CASE_ROW}?['{name}']" for name in CASE["properties"]}
    fields = event_fields(kind, event_type)
    if event_type == "task":
        fields.update(
            WorkState="awaiting-review",
            OwnerRole=check["role"],
            NextStep=check["instruction"],
            SourceUrl=check["source"],
        )
        data = {"case": scope, "check": kind}
    else:
        is_clear = f"equals({OUTCOME},'{check['clear']}')"
        fields.update(
            Outcome="@" + OUTCOME,
            WorkState=f"@if({is_clear},'review-recorded','follow-up-required')",
            OwnerRole="Medical workforce",
            AuthorityRef="@body('Authority')?['authority']",
        )
        data = {
            "case": scope,
            "check": kind,
            "review": "@" + REVIEW,
            "reviewer": "@" + ACTOR,
        }
    return {
        f"{label}_snapshot": protected(compose(data, after)),
        f"Read_current_{label}": read_item("cases", CASE_ROW + "?['id']", f"{label}_snapshot"),
        f"Current_{label}": protected(
            compose(case_fields(f"body('Read_current_{label}')", check), f"Read_current_{label}")
        ),
        f"Commit_{label}": branch(
            f"equals(outputs('Current_{label}'),{CASE_ROW})",
            {
                **insert_once(label, "receipts", key, snapshot, fields),
                f"Check_{label}_receipt": branch(
                    same_receipt(label, key, snapshot),
                    {},
                    {f"Hold_{label}": issue("ReceiptConflictOrUnconfirmed")},
                    f"Confirm_{label}",
                ),
            },
            {f"Hold_changed_{label}": issue("CaseEditionChanged")},
            f"Current_{label}",
        ),
    }


def capture_rules(kind, check):
    count = f"length({FILES})"
    clear = f"equals({OUTCOME},'{check['clear']}')"
    reviewed = f"equals({REVIEW}?['reviewedAll'],true)"
    if kind == "ahpra":
        permitted = f"equals({REVIEW}?['copyAuthority'],true)"
        checks = ",".join(
            f"equals({REVIEW}?['{field}'],true)"
            for field in (
                "identityMatched",
                "registrationCurrent",
                "categoryMatches",
                "qualificationsMatch",
                "conditionsCompatible",
            )
        )
        return f"and(or(equals({count},0),{permitted}),or(not({clear}),and(equals({count},1),{reviewed},{checks})))"
    capture = f"{REVIEW}?['captureState']"
    full = f"and(equals({capture},'five-pages'),equals({count},5),empty({REVIEW}?['shortfallReason']))"
    shortfall = f"not(empty(trim({REVIEW}?['shortfallReason'])))"
    short = f"and(equals({capture},'natural-end'),greater({count},0),less({count},5),{shortfall})"
    partial = f"and(equals({capture},'blocked-or-partial'),{shortfall})"
    return (
        f"and(not(empty(trim({REVIEW}?['query']))),not(empty(trim({REVIEW}?['locale']))),"
        f"or({full},{short},{partial}),or(not({clear}),and({full},{reviewed})))"
    )


def distinct_files():
    return {
        f"Select_{field}": step(
            "Select", inputs={"from": "@" + FILES, "select": {field: f"@item()?['{field}']"}}
        )
        for field in ("page", "itemId")
    }


def file_metadata(kind):
    pdf = "items('Verify_files')"
    actual = "body('Read_pdf')"
    within_pages = f"equals({pdf}?['page'],1)"
    if kind == "google":
        within_pages = (
            f"or(not(equals({REVIEW}?['captureState'],'natural-end')),"
            f"lessOrEquals({pdf}?['page'],length({FILES})))"
        )
    matches = {
        "ID": f"{pdf}?['itemId']",
        "{VersionNumber}": f"{pdf}?['version']",
        "ApplicationId": f"{CASE_ROW}?['id']",
        "RoleRef": f"{CASE_ROW}?['roleRef']",
        "ClaimsEdition": f"{CASE_ROW}?['claimsEdition']",
        "EvidenceEdition": f"{CASE_ROW}?['evidenceEdition']",
        "CaptureRef": f"{REVIEW}?['captureRef']",
        "CheckType": f"'{kind}'",
        "ResultPage": f"{pdf}?['page']",
        "{IsFolder}": "false",
    }
    conditions = [
        validation.pdf_version(f"{pdf}?['version']"),
        *(f"equals({actual}?['{field}'],{value})" for field, value in matches.items()),
        f"endsWith(toLower(coalesce({actual}?['{{FilenameWithExtension}}'],'')),'.pdf')",
        f"not(empty({actual}?['{{Identifier}}']))",
        within_pages,
    ]
    return {
        "Read_pdf": read_item("library", pdf + "?['itemId']", None, "GetFileItem"),
        "Match_pdf": branch(
            "and(" + ",".join(conditions) + ")",
            {
                "Read_pdf_size": protected(
                    api(
                        "GetFileMetadata",
                        {"dataset": "@" + binding("site"), "id": f"@{actual}?['{{Identifier}}']"},
                    )
                ),
                "Confirm_pdf": read_item("library", pdf + "?['itemId']", "Read_pdf_size", "GetFileItem"),
                "Check_pdf_readback": branch(
                    "and(greater(coalesce(body('Read_pdf_size')?['Size'],0),0),"
                    f"equals(body('Confirm_pdf')?['{{VersionNumber}}'],{pdf}?['version']),"
                    f"equals(body('Confirm_pdf')?['{{Identifier}}'],{actual}?['{{Identifier}}']))",
                    {},
                    {"Changed_or_empty_pdf": issue("ScreeningEvidenceInvalid")},
                    "Confirm_pdf",
                ),
            },
            {"Mismatch_pdf": issue("ScreeningEvidenceInvalid")},
            "Read_pdf",
        ),
    }


def review(kind, check):
    key = "concat(outputs('Check_key'),'/task')"
    opened = row("Find_started_check")
    types = distinct_files()
    distinct = ",".join(
        f"equals(length(union(body('{name}'),json('[]'))),length({FILES}))" for name in types
    )
    checked_at = f"{REVIEW}?['checkedAt']"
    valid_text = validation.all_of(
        validation.reference(f"{REVIEW}?['captureRef']"),
        validation.utc(checked_at),
        f"not(empty(trim({REVIEW}?['reason'])))",
    )
    within_time = f"lessOrEquals(ticks({checked_at}),ticks(outputs('Now')))"
    return {
        "Find_started_check": find("receipts", "IntakeKey", key),
        "Review_opened_task": branch(
            f"not(and({one('Find_started_check')},equals({opened}?['IntakeKey'],{key}),"
            f"equals({opened}?['ApplicationId'],{CASE_ROW}?['id']),"
            f"equals({opened}?['EventType'],'task')))",
            {"Hold_missing_task": issue("ScreeningTaskMissingOrInvalid")},
            after="Find_started_check",
        ),
        "Check_capture": branch(
            f"empty({ISSUE})",
            {
                **types,
                "Review_capture": branch(
                    f"and({distinct},{valid_text},{within_time},{capture_rules(kind, check)})",
                    {"Verify_files": loop(FILES, file_metadata(kind))},
                    {"Hold_capture": issue("ScreeningCaptureIncompleteOrInvalid")},
                    {name: ["Succeeded"] for name in types},
                ),
            },
            after="Review_opened_task",
        ),
    }


def process(kind, check):
    shape = SCHEMA["requests"]["actions"]
    selected = {"anyOf": [shape[f"onboarding-{kind}-{action}"] for action in ("start", "review")]}
    same = ",".join(
        f"equals({PAYLOAD}?['{field}'],{CASE_ROW}?['{field}'])"
        for field in ("roleRef", "claimsEdition", "evidenceEdition")
    )
    role_ref = f"{PAYLOAD}?['roleRef']"
    return {
        "Payload": protected(
            parse_connector_json(f"@json(coalesce({REQUEST}?['ScreeningPayload'],''))", selected)
        ),
        "Requested_edition": step(
            "SetVariable",
            "Payload",
            inputs={
                "name": "RequestedEdition",
                "value": {
                    "roleRef": f"@if({validation.reference(role_ref)},{role_ref},'')",
                    **{field: f"@{PAYLOAD}?['{field}']" for field in ("claimsEdition", "evidenceEdition")},
                },
            },
        ),
        "Check_key": compose(
            f"@concat('onboarding/',string({CASE_ROW}?['id']),'/',toLower({CASE_ROW}?['roleRef']),'/',"
            f"string({CASE_ROW}?['claimsEdition']),'/{kind}/',string({CASE_ROW}?['evidenceEdition']))",
            "Requested_edition",
        ),
        "Match_case_edition": branch(
            f"not(and({same},equals(outputs('Is_review'),not(empty({REVIEW})))))",
            {"Hold_stale_request": issue("CaseEditionOrRequestTypeMismatch")},
            after="Check_key",
        ),
        "Review_evidence": branch(
            f"and(empty({ISSUE}),outputs('Is_review'))",
            review(kind, check),
            after="Match_case_edition",
        ),
        "Record_check": branch(
            f"empty({ISSUE})",
            {
                "Process_request_kind": branch(
                    "outputs('Is_review')", commit(kind, check, "review"), commit(kind, check, "task")
                ),
            },
            after="Review_evidence",
        ),
        "Route_reviewer_outcome": branch(
            f"and(empty({ISSUE}),outputs('Is_review'),not(equals({OUTCOME},'{check['clear']}')))",
            {"Request_follow_up": issue("ReviewerFollowUpRequired")},
            after="Record_check",
        ),
    }


def exception_queue(kind):
    key = f"concat('onboarding/',string({CASE_ROW}?['id']),'/{kind}/exception/',string(body('Request_id')))"
    snap = "string(outputs('Exception_identity'))"
    return {
        "Exception_identity": compose(
            {
                "caseId": f"@{CASE_ROW}?['id']",
                "check": kind,
                "requestId": "@body('Request_id')",
                "edition": "@variables('RequestedEdition')",
            }
        ),
        **insert_once(
            "Exception",
            "reviews",
            key,
            snap,
            {
                "ApplicationId": f"@{CASE_ROW}?['id']",
                "CaseReference": f"@{CASE_ROW}?['reference']",
                "WorkType": "clinician-onboarding-" + kind,
                "WorkState": "open",
                "OwnerRole": "Medical workforce",
                "NextStep": "@" + ISSUE,
            },
            "Exception_identity",
        ),
        "Check_queue_receipt": reject_unless(
            same_receipt("Exception", key, snap), "ScreeningExceptionUnconfirmed", "Confirm_Exception"
        ),
    }


def definition(kind):
    check = CHECKS[kind]
    trigger, actions = authorize(kind, check)
    actions.update(
        {
            "Initialize_issue": step(
                "InitializeVariable",
                "Confirm_authority",
                inputs={"variables": [{"name": "Issue", "type": "String", "value": ""}]},
            ),
            "Initialize_edition": step(
                "InitializeVariable",
                "Initialize_issue",
                inputs={"variables": [{"name": "RequestedEdition", "type": "Object", "value": {}}]},
            ),
            "Process": step("Scope", "Initialize_edition", actions=process(kind, check)),
            "Processing_failed": issue(
                "ScreeningProcessingUnconfirmed", {"Process": ["Failed", "TimedOut"]}
            ),
            "Route_exception": branch(
                f"not(empty({ISSUE}))",
                exception_queue(kind),
                after={"Process": ALL, "Processing_failed": HANDLED},
            ),
        }
    )
    return {
        "$schema": "https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2016-06-01/workflowdefinition.json#",
        "contentVersion": "1.0.0.0",
        "parameters": {
            "$authentication": {"type": "SecureObject", "defaultValue": {}},
            "$connections": {"type": "Object", "defaultValue": {}},
            PARAMETER: {"type": "String", "defaultValue": "", "metadata": {"schemaName": BINDING}},
        },
        "triggers": {"When_staff_request_is_created": trigger},
        "actions": actions,
        "outputs": {},
    }
