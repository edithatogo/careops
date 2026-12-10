"""Build the solution flow for authorised, repeat-safe case handoffs."""

import json

from .contracts import REVISION, TOKEN, record
from .flows import (
    ALL,
    api,
    append,
    branch,
    checked_json,
    common,
    complete,
    compose,
    etag_available,
    first_row,
    list_params,
    lookup,
    merge_item,
    parse,
    problem,
    read_item,
    reject_unless,
    row_id,
    step,
    unique_write,
)
from .target import INTAKE_RESOURCES

CASE_REFERENCE = {"type": "string", "pattern": "^[A-Z][A-Za-z0-9-]{1,119}$"}
KEY = {"type": "string", "pattern": "^[a-z0-9][a-z0-9/-]{1,239}$"}
EMAIL = {"type": "string", "pattern": "^[a-z0-9._+-]{1,100}@[a-z0-9.-]{1,100}$"}
UTC = {"type": "string", "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$"}
EXPECTED = {"type": "integer", "minimum": 0, "maximum": 2147483646}
REASON = {"type": "string", "minLength": 1, "maxLength": 1000, "pattern": r"\S"}
EVIDENCE = record(
    edition=TOKEN,
    reference={"type": "string", "pattern": "^[a-z0-9][a-z0-9/-]{1,159}$"},
    sha256={"type": "string", "pattern": "^[a-f0-9]{64}$"},
    service=TOKEN,
    term=TOKEN,
)


def choices(*items):
    return {"type": "string", "enum": list(items)}


REQUESTS = {
    "worker-correction": ("worker", {}),
    "supervisor-confirm": ("supervisor", {"expected": EXPECTED, "taskKey": KEY}),
    "supervisor-return": ("supervisor", {"expected": EXPECTED, "taskKey": KEY}),
    "workforce-close": ("workforce", {"reviewKey": KEY, "expected": REVISION}),
    "workforce-open": ("workforce", {"relatedKey": KEY}),
    "evidence-register": ("workforce", {"evidence": EVIDENCE}),
    "custodian-acknowledge": ("custodian", {"campaignKey": KEY, "reviewKey": KEY}),
    "custodian-record-match": (
        "custodian",
        {"campaignKey": KEY, "reviewKey": KEY, "otherCase": CASE_REFERENCE, "evidence": EVIDENCE},
    ),
    "custodian-authorise-reopen": (
        "custodian",
        {"campaignKey": KEY, "expected": REVISION, "newRevision": REVISION, "evidence": EVIDENCE},
    ),
    "manager-recommend": (
        "manager",
        {
            "expected": EXPECTED,
            "evidence": EVIDENCE,
            "recommendation": choices("recommend", "do-not-recommend"),
        },
    ),
    **{
        "delegate-" + outcome: ("delegate", {"expected": EXPECTED, "evidence": EVIDENCE})
        for outcome in ("approve", "decline", "return")
    },
}
REQUEST = {
    "anyOf": [
        record(caseReference=CASE_REFERENCE, action=choices(action), reason=REASON, **extra)
        for action, (_, extra) in REQUESTS.items()
    ]
}
GRANT = record(
    actor=EMAIL,
    role=choices(*(sorted({role for role, _ in REQUESTS.values()} | {"panel", "director", "hr"}))),
    applicationId=REVISION,
    authority=TOKEN,
    service=TOKEN,
    validFrom=UTC,
    validUntil=UTC,
)

CMD = "body('Request')"
ACTION = f"{CMD}?['action']"
APP = "outputs('Application')"
CASE_ID = f"{APP}?['ID']"
REFERENCE = f"@{APP}?['CaseReference']"
ACTOR = "body('Request_actor')?['email']"
REQUEST_ID = "body('Read_command_id')?['value']"
AUTHORITY = "body('Authority')?['authority']"
ROLE = "outputs('Request_role')"
REVIEW_OWNER = "Medical workforce"
EVIDENCE_INPUT = f"{CMD}?['evidence']"
EVIDENCE_COLUMNS = {
    "edition": "EvidenceEdition",
    "reference": "EvidenceRef",
    "sha256": "EvidenceHash",
    "service": "Service",
    "term": "Term",
}
REQUEST_COLUMNS = {
    "caseReference": "Title",
    "action": "ActionCode",
    "reason": "RequestReason",
    "expected": "ExpectedSequence",
    "taskKey": "TaskKey",
    "reviewKey": "ReviewKey",
    "campaignKey": "CampaignKey",
    "otherCase": "OtherCaseRef",
    "newRevision": "NewRevision",
    "recommendation": "Recommendation",
    "relatedKey": "RelatedKey",
}


def exactly_one(action):
    return f"equals(length(body('{action}')?['value']),1)"


def find_application(reference, after=None):
    return api(
        "GetItems",
        {
            **list_params("Applications"),
            "$filter": f"@concat('CaseReference eq ''',{reference},'''')",
            "$top": 2,
        },
        after,
    )


def evidence_fields():
    return {column: f"@{EVIDENCE_INPUT}?['{field}']" for field, column in EVIDENCE_COLUMNS.items()}


def request_shapes():
    saved = "body('Read_request')"
    evidence = {field: f"@{saved}?['{column}']" for field, column in EVIDENCE_COLUMNS.items()}
    base = {
        field: f"@{saved}?['{REQUEST_COLUMNS[field]}']" for field in ("caseReference", "action", "reason")
    }
    return {
        action: {
            **base,
            **{
                field: evidence if field == "evidence" else f"@{saved}?['{REQUEST_COLUMNS[field]}']"
                for field in extra
            },
        }
        for action, (_, extra) in REQUESTS.items()
    }


def evidence_key():
    return f"@concat('evidence/',string({CASE_ID}),'/',{EVIDENCE_INPUT}?['edition'])"


def register_evidence():
    return {
        "Allowed_evidence_service": reject_unless(
            f"equals(body('Authority')?['service'],{EVIDENCE_INPUT}?['service'])",
            "EvidenceServiceUnconfirmed",
            None,
        ),
        **event_write(
            "evidence",
            evidence_key(),
            {"State": "evidence-registered", **evidence_fields()},
            "Allowed_evidence_service",
        ),
    }


def queue_item(label, kind, key, description, after=None, *, snapshot=None):
    if snapshot is None:
        snapshot = "@string(body('Request'))"
    return unique_write(
        label,
        "Reviews",
        key,
        snapshot,
        {
            "ApplicationId": "@" + CASE_ID,
            "CaseReference": REFERENCE,
            "WorkType": kind,
            "WorkState": "open",
            "OwnerRole": REVIEW_OWNER,
            "NextStep": description,
        },
        {"Receipt_" + label: receipt(label, "Queued", "reviewId")},
        after=after,
        json_snapshot=True,
    )


def receipt(label, state, field="eventId"):
    return append(
        "Results",
        {
            "applicationId": "@" + CASE_ID,
            "caseReference": REFERENCE,
            field: "@" + row_id(label),
            "disposition": state,
        },
    )


def event_snapshot(fields, cmd=None):
    return {
        "actor": "@" + ACTOR,
        "authority": "@" + AUTHORITY,
        "authorityRecordId": f"@{first_row("body('Read_grant')?['value']")}?['ID']",
        "authorityValidFrom": "@body('Authority')?['validFrom']",
        "authorityValidUntil": "@body('Authority')?['validUntil']",
        "action": "@" + ACTION,
        "reason": f"@{CMD}?['reason']",
        **fields,
        **(cmd or {}),
    }


def event_write(label, key, fields, after, *, snapshot_extra=None, follow_up=None, checks=()):
    source = "Snapshot_" + label
    basic = {
        "ApplicationId": "@" + CASE_ID,
        "CaseReference": REFERENCE,
        "Actor": "@" + ACTOR,
        "AuthorityRef": "@" + AUTHORITY,
        "Reason": f"@{CMD}?['reason']",
        **fields,
    }
    after_create = follow_up or {"Receipt_" + label: receipt(label, "Recorded")}
    return {
        source: compose(event_snapshot(basic, snapshot_extra), after),
        **unique_write(
            label,
            "CaseEvents",
            key,
            f"@string(outputs('{source}'))",
            basic,
            after_create,
            after=source,
            json_snapshot=True,
            checks=checks,
        ),
    }


def event_sequence(label, stream, after):
    """Only a matching previous slot can advance. Unique next slots arbitrate racing requests."""
    prefix = f"outputs('Stream_{label}')"
    expected = f"{CMD}?['expected']"
    earlier = f"outputs('Previous_{label}')"
    return {
        "Stream_" + label: compose(stream, after),
        "Read_previous_" + label: lookup(
            "CaseEvents",
            f"@concat({prefix},'/',string({expected}))",
            "Stream_" + label,
        ),
        "Previous_" + label: compose(
            f"@{first_row(f"body('Read_previous_{label}')?['value']")}", "Read_previous_" + label
        ),
        "Check_previous_" + label: reject_unless(
            f"if(equals({expected},0),empty(body('Read_previous_{label}')?['value']),"
            f"and({exactly_one('Read_previous_' + label)},equals({earlier}?['ApplicationId'],{CASE_ID}),"
            f"equals({earlier}?['Stream'],{prefix}),equals({earlier}?['Sequence'],{expected})))",
            "Sequence_" + label,
            "Previous_" + label,
        ),
        "Event_key_" + label: compose(
            f"@concat({prefix},'/',string(add({expected},1)))",
            "Check_previous_" + label,
        ),
    }


def sequence_fields(label):
    return {
        "Stream": f"@outputs('Stream_{label}')",
        "Sequence": f"@add({CMD}?['expected'],1)",
        "PreviousEventId": f"@coalesce(outputs('Previous_{label}')?['ID'],0)",
    }


def supervisor_actions():
    command = f"{CMD}?['taskKey']"
    task = "outputs('Capacity_task')"
    campaign = "outputs('Task_campaign')"
    key = "outputs('Task_campaign_key')"
    source_key = f"first(split({command},'/pref/'))"
    service, term = f"{task}?['Service']", f"{task}?['Term']"
    is_return = f"equals({ACTION},'supervisor-return')"

    # A campaign response must refer to work in the currently published preference set.
    pref_suffix = f"if(equals({campaign}?['CurrentRevision'],1),'',concat('/r/',string({campaign}?['CurrentRevision'])))"
    preference_current = (
        f"and(equals({command},concat('supervisor/',{key},'/pref/',item()?['id'],{pref_suffix})),"
        f"equals(item()?['service'],{service}),equals(item()?['term'],{term}),"
        "equals(item()?['supervision'],'requested'))"
    )
    check_campaign = {
        "Read_task_campaign": lookup("CampaignRecords", "@" + key),
        "Task_campaign": compose(
            f"@{first_row("body('Read_task_campaign')?['value']")}", "Read_task_campaign"
        ),
        "Published_preference": step(
            "Query",
            "Task_campaign",
            inputs={
                "from": f"@json(coalesce({campaign}?['CurrentPreferences'],'[]'))",
                "where": "@" + preference_current,
            },
        ),
        "Check_campaign_task": reject_unless(
            f"and({exactly_one('Read_task_campaign')},equals({campaign}?['ApplicationId'],{CASE_ID}),"
            f"equals({campaign}?['CanonicalKey'],{APP}?['IntakeKey']),equals({campaign}?['CampaignState'],'active'),"
            f"equals(coalesce({task}?['CampaignKey'],{key}),{key}),"
            f"equals(coalesce({task}?['CampaignRevision'],1),{campaign}?['CurrentRevision']),"
            "equals(length(body('Published_preference')),1))",
            "CampaignTaskSuperseded",
            "Published_preference",
        ),
    }
    actions = {
        "Read_capacity_task": lookup("SupervisorTasks", "@" + command),
        "Capacity_task": compose(
            f"@{first_row("body('Read_capacity_task')?['value']")}", "Read_capacity_task"
        ),
        "Scope_capacity_task": reject_unless(
            f"and({exactly_one('Read_capacity_task')},equals({task}?['ApplicationId'],{CASE_ID}),"
            f"equals({task}?['IntakeKey'],{command}),equals({service},body('Authority')?['service']),"
            f"equals({task}?['CaseReference'],{REFERENCE[1:]}))",
            "TaskOrServiceUnconfirmed",
            "Capacity_task",
        ),
        "Task_campaign_key": compose(
            f"@substring({source_key},11)",
            "Scope_capacity_task",
        ),
        "Check_task_source": branch(
            f"startsWith({command},'supervisor/campaign/')",
            check_campaign,
            {
                "Check_forms_task": reject_unless(
                    f"and(equals({command},concat('supervisor/',{APP}?['IntakeKey'])),"
                    f"empty({task}?['CampaignKey']),equals({task}?['CampaignRevision'],null))",
                    "FormsTaskUnconfirmed",
                    None,
                )
            },
            "Task_campaign_key",
        ),
        **event_sequence(
            "capacity",
            f"@concat('capacity/',string({CASE_ID}),'/',{service},'/',{term})",
            "Check_task_source",
        ),
    }
    key_event = "@outputs('Event_key_capacity')"
    fields = {
        **sequence_fields("capacity"),
        "State": f"@if({is_return},'returned','confirmed')",
        "Service": "@" + service,
        "Term": "@" + term,
    }
    actions.update(
        event_write(
            "capacity",
            key_event,
            fields,
            "Event_key_capacity",
            follow_up={
                "Queue_capacity_return": branch(
                    is_return,
                    queue_item(
                        "capacity_return",
                        "supervisor-return",
                        f"@concat('return/',{key_event[1:]})",
                        "Resolve the supervisor's return reason with the service.",
                        snapshot="@outputs('Snapshot_capacity_json')",
                    ),
                    {"Receipt_capacity": receipt("capacity", "Recorded")},
                )
            },
        )
    )
    # The queue stores the same immutable event description regardless of which matching source was used.
    returned = actions["Resolve_capacity"]["actions"]["Queue_capacity_return"]["actions"]
    returned["Snapshot_capacity_json"] = compose("@string(outputs('Snapshot_capacity'))")
    returned["Create_capacity_return"]["runAfter"] = {"Snapshot_capacity_json": ["Succeeded"]}
    return actions


def decision_actions():
    prior = "outputs('Previous_decision')"
    evidence = EVIDENCE_INPUT
    registered = "outputs('Evidence_registration')"
    manager = f"equals({ROLE},'manager')"
    states = {
        "manager-recommend": "recommended",
        "delegate-return": "returned",
        "delegate-approve": "approved",
        "delegate-decline": "declined",
    }
    decision_fields = {
        **sequence_fields("decision"),
        "State": f"@outputs('Decision_states')?[{ACTION}]",
        **evidence_fields(),
        "EvidenceReceiptId": f"@{registered}?['ID']",
        "Recommendation": f"@if({manager},{CMD}?['recommendation'],{prior}?['Recommendation'])",
    }
    request_is_current = (
        f"if({manager},or(equals({CMD}?['expected'],0),equals({prior}?['State'],'returned')),"
        f"and(equals({prior}?['State'],'recommended'),not(equals({prior}?['Actor'],{ACTOR})),"
        f"equals({prior}?['EvidenceReceiptId'],{registered}?['ID']),"
        f"equals({prior}?['EvidenceEdition'],{evidence}?['edition']),equals({prior}?['EvidenceRef'],{evidence}?['reference']),"
        f"equals({prior}?['EvidenceHash'],{evidence}?['sha256'])))"
    )
    key = "@outputs('Event_key_decision')"
    return {
        "Decision_states": compose(states),
        "Read_evidence_registration": lookup("CaseEvents", evidence_key(), "Decision_states"),
        "Evidence_registration": compose(
            f"@{first_row("body('Read_evidence_registration')?['value']")}",
            "Read_evidence_registration",
        ),
        "Check_evidence_registration": reject_unless(
            f"and({exactly_one('Read_evidence_registration')},equals({registered}?['State'],'evidence-registered'),"
            f"equals({registered}?['ApplicationId'],{CASE_ID}),"
            f"equals({registered}?['EvidenceEdition'],{evidence}?['edition']),"
            f"equals({registered}?['EvidenceRef'],{evidence}?['reference']),"
            f"equals({registered}?['EvidenceHash'],{evidence}?['sha256']),"
            f"equals({registered}?['Service'],{evidence}?['service']),equals({registered}?['Term'],{evidence}?['term']),"
            f"equals(body('Authority')?['service'],{evidence}?['service']))",
            "EvidenceEditionUnconfirmed",
            "Evidence_registration",
        ),
        **event_sequence(
            "decision",
            f"@concat('decision/',string({CASE_ID}),'/',{evidence}?['service'],'/',{evidence}?['term'])",
            "Check_evidence_registration",
        ),
        "Check_packet": reject_unless(
            request_is_current, "PacketEvidenceOrAuthority", "Event_key_decision"
        ),
        **event_write(
            "decision",
            key,
            decision_fields,
            "Check_packet",
            follow_up={
                "Queue_packet_return": branch(
                    f"equals({ACTION},'delegate-return')",
                    queue_item(
                        "packet_return",
                        "delegate-return",
                        f"@concat('return/',{key[1:]})",
                        "Return the recommendation to the manager for the recorded reason.",
                        snapshot="@string(outputs('Snapshot_decision'))",
                    ),
                    {"Receipt_decision": receipt("decision", "Recorded")},
                )
            },
        ),
    }


def close_review_actions():
    observed = "body('Read_review_version')?['d']"
    final = "body('Confirm_review_closure')?['d']"
    review_key = f"@{CMD}?['reviewKey']"
    matched = f"and(equals({observed}?['ApplicationId'],{CASE_ID}),equals({observed}?['IntakeKey'],{review_key[1:]}))"
    review_id = f"{first_row("body('Review_to_close')?['value']")}?['ID']"
    changes = {
        "WorkState": "closed",
        "Resolution": f"@{CMD}?['reason']",
        "ResolvedBy": "@" + ACTOR,
        "ResolutionAuthority": "@" + AUTHORITY,
    }
    # Compare the officer's displayed major List version before using the earlier REST read's ETag.
    # A change after either read fails the comparison or the conditional write.
    seen_version = f"equals(body('Read_displayed_review_version')?['{{VersionNumber}}'],concat(string({CMD}?['expected']),'.0'))"
    merge = merge_item("Reviews", review_id, observed, changes, "review")
    merge["Check_close_write"] = compose("Read back the review closure.", {"Merge_review": ALL})
    return {
        "Review_to_close": lookup("Reviews", review_key),
        "Check_one_review": reject_unless(
            exactly_one("Review_to_close"), "ExceptionUnconfirmed", "Review_to_close"
        ),
        "Read_review_version": read_item("Reviews", review_id, "Check_one_review"),
        "Read_displayed_review_version": api(
            "GetItem", {**list_params("Reviews"), "id": "@" + review_id}, "Read_review_version"
        ),
        "Close_review": branch(
            f"and({matched},equals({observed}?['WorkState'],'open'),{seen_version},{etag_available(observed)})",
            merge,
            after="Read_displayed_review_version",
        ),
        "Confirm_review_closure": read_item("Reviews", review_id, "Close_review"),
        "Verify_review_closure": branch(
            f"and(equals({final}?['ApplicationId'],{CASE_ID}),equals({final}?['IntakeKey'],{review_key[1:]}),"
            f"equals({final}?['WorkState'],'closed'),equals({final}?['Resolution'],{CMD}?['reason']),"
            f"equals({final}?['ResolvedBy'],{ACTOR}),equals({final}?['ResolutionAuthority'],{AUTHORITY}))",
            {
                "Review_closed": append(
                    "Results",
                    {
                        "applicationId": "@" + CASE_ID,
                        "caseReference": REFERENCE,
                        "disposition": "Closed",
                        "reviewId": "@" + review_id,
                    },
                )
            },
            {"Closure_unconfirmed": problem("Review closure differs or is unconfirmed", review_key)},
            "Confirm_review_closure",
        ),
    }


def custodian_actions():
    """Capture exact, scoped authority while the live campaign procedure is agreed."""
    campaign_key = f"{CMD}?['campaignKey']"
    review_key = f"{CMD}?['reviewKey']"
    campaign = "outputs('Custodian_campaign')"
    other = "outputs('Other_match_case')"
    campaign_application = f"{campaign}?['ApplicationId']"
    same_case = f"equals({campaign_application},{CASE_ID})"
    is_ack = f"equals({ACTION},'custodian-acknowledge')"
    reopening = f"equals({ACTION},'custodian-authorise-reopen')"
    review = first_row("body('Read_campaign_exception')?['value']")
    ack_key = f"@concat('ack/',{review_key})"
    ack = first_row("body('Read_match_acknowledgement')?['value']")
    stored_match = first_row("outputs('Rows_late_match')")
    reference = f"{CMD}?['otherCase']"
    allowed = f"equals(body('Authority')?['service'],{EVIDENCE_INPUT}?['service'])"
    subject = {"SubjectKey": "@" + campaign_key}
    require_review = {
        "Read_campaign_exception": lookup("Reviews", "@" + review_key),
        "Check_campaign_exception": reject_unless(
            f"and({exactly_one('Read_campaign_exception')},equals({review}?['IntakeKey'],{review_key}),"
            f"equals({review_key},concat('match/',{campaign_key})))",
            "CampaignExceptionUnconfirmed",
            "Read_campaign_exception",
        ),
        "Acknowledge_or_match": branch(
            is_ack,
            {
                "Check_ack_case": reject_unless(same_case, "CampaignCaseUnconfirmed", None),
                **event_write(
                    "acknowledgement",
                    ack_key,
                    {**subject, "State": "acknowledged"},
                    "Check_ack_case",
                    snapshot_extra={"reviewId": f"@{review}?['ID']", "reviewKey": "@" + review_key},
                ),
            },
            {
                "Read_match_acknowledgement": lookup("CaseEvents", ack_key),
                "Check_match_acknowledgement": reject_unless(
                    f"and({exactly_one('Read_match_acknowledgement')},equals({ack}?['State'],'acknowledged'),"
                    f"equals({ack}?['SubjectKey'],{campaign_key}),equals({ack}?['ApplicationId'],{campaign_application}),"
                    f"equals(json(coalesce({ack}?['SourceSnapshot'],'{{}}'))?['reviewId'],{review}?['ID']))",
                    "MatchAcknowledgementRequired",
                    "Read_match_acknowledgement",
                ),
                "Read_other_match_case": find_application(reference, "Check_match_acknowledgement"),
                "Other_match_case": compose(
                    f"@{first_row("body('Read_other_match_case')?['value']")}", "Read_other_match_case"
                ),
                "Check_both_admitted_cases": reject_unless(
                    f"and({exactly_one('Read_other_match_case')},not(equals({other}?['ID'],{CASE_ID})),"
                    f"equals({other}?['CaseReference'],{reference}),{allowed},"
                    f"or(and({same_case},equals({APP}?['IntakeKey'],{campaign_key}),startsWith(coalesce({other}?['IntakeKey'],''),'forms/')),"
                    f"and(equals({campaign_application},{other}?['ID']),equals({other}?['IntakeKey'],{campaign_key}),startsWith(coalesce({APP}?['IntakeKey'],''),'forms/'))))",
                    "LateMatchScopeUnconfirmed",
                    "Other_match_case",
                ),
                **event_write(
                    "late_match",
                    f"@concat('match-decision/',{campaign_key})",
                    {
                        **subject,
                        **evidence_fields(),
                        "State": "match-recorded",
                        "RelatedCaseId": f"@{other}?['ID']",
                    },
                    "Check_both_admitted_cases",
                    snapshot_extra={"reviewId": f"@{review}?['ID']", "reviewKey": "@" + review_key},
                    # Both receipts are appended to the same CaseEvents list.
                    checks=(f"greater(coalesce({stored_match}?['ID'],0),{ack}?['ID'])",),
                ),
            },
            "Check_campaign_exception",
        ),
    }
    verify_reopen = {
        "Check_withdrawn_revision": reject_unless(
            f"and({same_case},{allowed},equals({campaign}?['CampaignState'],'withdrawn'),"
            f"equals({campaign}?['CurrentRevision'],{CMD}?['expected']),greater({CMD}?['newRevision'],{CMD}?['expected']))",
            "CampaignReopeningScopeUnconfirmed",
            None,
        ),
        **event_write(
            "reopening",
            f"@concat('reopening/',{campaign_key},'/',string({CMD}?['newRevision']))",
            {
                **subject,
                **evidence_fields(),
                "State": "reopening-authorised",
                "CampaignRevision": f"@{CMD}?['expected']",
                "RequestedRevision": f"@{CMD}?['newRevision']",
            },
            "Check_withdrawn_revision",
        ),
    }
    return {
        "Read_custodian_campaign": lookup("CampaignRecords", "@" + campaign_key),
        "Custodian_campaign": compose(
            f"@{first_row("body('Read_custodian_campaign')?['value']")}", "Read_custodian_campaign"
        ),
        "Check_custodian_campaign": reject_unless(
            f"and({exactly_one('Read_custodian_campaign')},equals({campaign}?['IntakeKey'],{campaign_key}),"
            f"startsWith({campaign_key},concat('campaign/',body('Profile')?['issuer'],'/',body('Profile')?['campaign'],'/')))",
            "CustodianCampaignUnconfirmed",
            "Custodian_campaign",
        ),
        "Campaign_governance": branch(reopening, verify_reopen, require_review, "Check_custodian_campaign"),
    }


def authorised_request(tables, shapes, schema, roles):
    """Read back one created item and verify its case, source author and effective role."""
    actions = common(tables)
    trigger = api("GetOnNewItems", list_params("CaseRequests"))
    trigger.pop("runAfter")
    trigger.update(
        recurrence={"frequency": "Minute", "interval": 1}, splitOn="@triggerOutputs()?['body/value']"
    )
    allowed_codes = "json('" + json.dumps(list(roles), separators=(",", ":")) + "')"
    trigger["conditions"] = [{"expression": f"@contains({allowed_codes},triggerBody()?['ActionCode'])"}]
    stored = "body('Read_request')"
    latest_author = f"toLower(coalesce({stored}?['Author']?['Email'],''))"
    grant = first_row("body('Read_grant')?['value']")
    case_lookup = find_application(f"{CMD}?['caseReference']", "Check_Request_text")
    actions.update(
        {
            "Read_command_id": parse(
                {"value": "@triggerBody()?['ID']"}, record(value=REVISION), "Approved_binding"
            ),
            "Read_request": api(
                "GetItem",
                {**list_params("CaseRequests"), "id": "@" + REQUEST_ID},
                "Read_command_id",
            ),
            **checked_json(
                "Request_actor", {"email": "@" + latest_author}, record(email=EMAIL), "Read_request"
            ),
            "Confirm_command": reject_unless(
                f"and(empty(variables('Issues')),equals({stored}?['ID'],{REQUEST_ID}),"
                f"equals({stored}?['ActionCode'],triggerBody()?['ActionCode']),"
                f"equals({stored}?['{{VersionNumber}}'],'1.0'),equals(triggerBody()?['{{VersionNumber}}'],'1.0'),"
                f"equals(toLower(coalesce(triggerBody()?['Author']?['Email'],'')),{ACTOR}),"
                f"equals(toLower(coalesce({stored}?['Editor']?['Email'],'')),{ACTOR}))",
                "UnverifiedRequestAuthorOrVersion",
                "Check_Request_actor_text",
            ),
            "Request_shapes": compose(shapes, "Confirm_command"),
            **checked_json(
                "Request", f"@outputs('Request_shapes')?[{stored}?['ActionCode']]", schema, "Request_shapes"
            ),
            "Find_application": case_lookup,
            "Application": compose(
                f"@{first_row("body('Find_application')?['value']")}", "Find_application"
            ),
            "Check_application": reject_unless(
                f"and({exactly_one('Find_application')},equals({APP}?['CaseReference'],{CMD}?['caseReference']),"
                f"equals({stored}?['Title'],{CMD}?['caseReference']),"
                f"or(equals({APP}?['RecordState'],'Open'),equals({ACTION},'workforce-close')))",
                "CaseUnavailable",
                "Application",
            ),
            "Roles": compose(roles, "Check_application"),
            "Request_role": compose(f"@outputs('Roles')?[{ACTION}]", "Roles"),
            "Grant_key": compose(
                f"@concat('grant/',string({CASE_ID}),'/',{ROLE},'/',{ACTOR})", "Request_role"
            ),
            "Read_grant": lookup("CaseGrants", "@outputs('Grant_key')", "Grant_key"),
            "Check_grant_key": reject_unless(
                f"and({exactly_one('Read_grant')},equals({grant}?['IntakeKey'],outputs('Grant_key')))",
                "CaseGrantUnavailable",
                "Read_grant",
            ),
            **checked_json("Authority", f"@json({grant}?['SourceSnapshot'])", GRANT, "Check_grant_key"),
            "At_request": compose("@utcNow()", "Check_Authority_text"),
            "Confirm_authority": reject_unless(
                f"and(equals(body('Authority')?['actor'],{ACTOR}),equals(body('Authority')?['role'],{ROLE}),"
                f"equals(body('Authority')?['applicationId'],{CASE_ID}),"
                "lessOrEquals(ticks(body('Authority')?['validFrom']),ticks(outputs('At_request'))),"
                "less(ticks(outputs('At_request')),ticks(body('Authority')?['validUntil'])))",
                "AuthorityNotEffective",
                "At_request",
            ),
        }
    )
    return trigger, actions


def casework():
    trigger, actions = authorised_request(
        [
            "Applications",
            "Reviews",
            "SupervisorTasks",
            "CampaignRecords",
            "CaseRequests",
            "CaseGrants",
            "CaseEvents",
        ],
        request_shapes(),
        REQUEST,
        {action: role for action, (role, _) in REQUESTS.items()},
    )
    actions.update(
        {
            "Worker_correction": branch(
                f"equals({ROLE},'worker')",
                queue_item(
                    "worker_correction",
                    "worker-correction",
                    f"@concat('worker-correction/',string({CASE_ID}),'/request/',string({REQUEST_ID}))",
                    "Verify the worker's correction and record the disposition on the original case.",
                ),
                after="Confirm_authority",
            ),
            "Supervisor_response": branch(
                f"equals({ROLE},'supervisor')", supervisor_actions(), after="Worker_correction"
            ),
            "Workforce_resolution": branch(
                f"equals({ACTION},'workforce-close')", close_review_actions(), after="Supervisor_response"
            ),
            "Workforce_exception": branch(
                f"equals({ACTION},'workforce-open')",
                queue_item(
                    "workforce_exception",
                    "workforce-exception",
                    f"@concat('workforce-exception/',string({CASE_ID}),'/request/',string({REQUEST_ID}))",
                    "Reconcile the recorded exception against its source.",
                ),
                after="Workforce_resolution",
            ),
            "Workforce_evidence": branch(
                f"equals({ACTION},'evidence-register')",
                register_evidence(),
                after="Workforce_exception",
            ),
            "Manager_or_delegate": branch(
                f"or(equals({ROLE},'manager'),equals({ROLE},'delegate'))",
                decision_actions(),
                after="Workforce_evidence",
            ),
            "Custodian_response": branch(
                f"equals({ROLE},'custodian')",
                custodian_actions(),
                after="Manager_or_delegate",
            ),
        }
    )
    complete(actions, "Custodian_response")
    return trigger, actions, ["Site", "IntakeProfile", *INTAKE_RESOURCES]
