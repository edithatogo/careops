"""Solution-aware JMO recruitment packets, delivery receipts and case milestones."""

import json
from dataclasses import dataclass

from . import casework as case
from .contracts import REVISION, TEXT, TOKEN, record
from .flows import (
    ALL,
    api,
    branch,
    checked_json,
    complete,
    compose,
    first_row,
    list_params,
    lookup,
    param,
    unique_write,
)
from .target import EXTRA_RESOURCES, RESOURCES


# All release actions hand a frozen packet to a person. A receipt records an independently
# observed action in its owning system. The flow itself has no communication connector.
@dataclass(frozen=True)
class Purpose:
    number: int
    title: str
    recipient: str
    variants: tuple
    completions: tuple = ()
    prerequisite: tuple = ()


PURPOSES = {
    "offer": Purpose(
        1,
        "Offer",
        "worker",
        ("permanent", "temporary", "casual"),
        ("accept", "decline"),
        ("checklist", "signed"),
    ),
    "checklist": Purpose(2, "Director checklist", "director", ("internal", "external"), ("sign", "return")),
    "contract": Purpose(2, "Contract handoff", "hr", ("contract",), ("finish",), ("offer", "accepted")),
    "orientation": Purpose(
        2, "Orientation handoff", "education", ("orientation",), ("finish",), ("offer", "accepted")
    ),
    "access": Purpose(
        2,
        "Clinical systems access handoff",
        "access-owner",
        ("access",),
        ("finish",),
        ("offer", "accepted"),
    ),
    "managerhandoff": Purpose(
        2,
        "Receiving manager handoff",
        "manager",
        ("contract-ready", "rotation-orientation"),
        ("confirm",),
        ("offer", "accepted"),
    ),
    "guidance": Purpose(
        3,
        "Campaign or alternative route advice",
        "worker",
        ("campaign-route", "alternative-route"),
        ("acknowledge",),
        ("eligibility", "referred"),
    ),
    "update": Purpose(3, "Case update", "worker", ("case-update",), ("acknowledge",)),
    "kit": Purpose(
        3,
        "Application kit",
        "worker",
        ("internal", "external"),
        ("acknowledge",),
        ("eligibility", "cleared"),
    ),
    "briefing": Purpose(
        3,
        "Pre-interview kit",
        "worker",
        ("internal", "external"),
        ("acknowledge",),
        ("eligibility", "cleared"),
    ),
    "acknowledgement": Purpose(3, "Submission acknowledgement", "worker", ("received",)),
    "allocation": Purpose(
        4, "Placement allocation", "worker", ("allocated", "waitlist"), ("accept", "decline")
    ),
    "interview": Purpose(
        5, "Interview invitation", "worker", ("teams", "in-person"), ("accept", "decline")
    ),
    "panelinvite": Purpose(
        5,
        "Panel interview invitation",
        "panel",
        ("teams", "in-person"),
        ("confirmseat",),
        ("interview", "delivered"),
    ),
    "questions": Purpose(
        5, "Interview questions", "worker", ("questions",), (), ("interview", "delivered")
    ),
    "coi": Purpose(
        6,
        "Panel conflict declaration",
        "panel",
        ("declaration",),
        ("clear", "disclose", "manage", "recuse"),
    ),
    "reference": Purpose(7, "Referee request", "referee", ("reference",), ("receive",)),
    "outcome": Purpose(
        9,
        "Interview outcome",
        "worker",
        ("progress", "non-progress", "delayed-progress", "delayed-non-progress"),
        ("acknowledge",),
    ),
}
TITLES = {
    1: "JMO offer and acceptance",
    2: "JMO director checklist and onboarding",
    3: "JMO screening, case workspace and application kit",
    4: "JMO placement preferences and allocation",
    5: "JMO interview invitation and questions",
    6: "JMO panel conflict declaration",
    7: "JMO first and second references",
    9: "JMO interview outcome and release",
}
# (permitted prior states, resulting state, actor role)
TRANSITIONS = {
    "prepare": (("new", "preview", "returned"), "preview", "workforce"),
    "claim": (("preview",), "claimed", "workforce"),
    "deliver": (("claimed", "uncertain"), "delivered", "workforce"),
    "uncertain": (("claimed",), "uncertain", "workforce"),
    "accept": (("delivered",), "accepted", "worker"),
    "decline": (("delivered",), "declined", "worker"),
    "acknowledge": (("delivered",), "acknowledged", "worker"),
    "sign": (("delivered",), "signed", "director"),
    "return": (("delivered",), "returned", "director"),
    "confirm": (("delivered",), "confirmed", "manager"),
    "confirmseat": (("delivered",), "confirmed", "panel"),
    "finish": (("delivered",), "completed", "workforce"),
    "receive": (("delivered",), "received", "workforce"),
    "clear": (("delivered",), "clear", "panel"),
    "disclose": (("delivered",), "disclosed", "panel"),
    "manage": (("disclosed",), "managed", "manager"),
    "recuse": (("disclosed",), "recused", "manager"),
}
# Confirming a case's suitability and creating its records workspace are internal steps.
ELIGIBILITY = {
    "eligibility-clear": (("new", "referred"), "cleared", "workforce"),
    "eligibility-refer": (("new", "referred"), "referred", "workforce"),
}
PREFER = "allocation-prefer"
RECEIPT_STEPS = {
    "confirm",
    "confirmseat",
    "deliver",
    "accept",
    "decline",
    "acknowledge",
    "sign",
    "return",
    "finish",
    "receive",
    "clear",
    "disclose",
    "manage",
    "recuse",
}
SIGNED_STEPS = {"sign", "clear", "disclose", "receive", "finish", "manage", "recuse"}
MATERIAL = record(
    edition=TOKEN,
    reference=case.KEY,
    subject=TEXT,
    text={"type": "string", "minLength": 1, "maxLength": 8000},
    minutes={"type": "integer", "minimum": 0, "maximum": 240},
)
AUDIENCE = record(role=TOKEN, address=case.EMAIL, edition=TOKEN)
SLOT = record(
    service=TOKEN,
    term=TOKEN,
    placement=TOKEN,
    accredited={"type": "boolean"},
    available={"type": "boolean"},
    edition=TOKEN,
)
BASE_FIELDS = {
    "caseReference": case.CASE_REFERENCE,
    "action": TOKEN,
    "reason": case.REASON,
    "expected": case.EXPECTED,
    "evidence": case.EVIDENCE,
    "slot": TOKEN,
}
COLUMNS = {
    "slot": "WorkSlot",
    "variant": "WorkVariant",
    "decision": "DecisionSequence",
    "dependency": "DependencySequence",
    "scheduled": "ScheduledUtc",
    "receipt": "ReceiptRef",
    "occurred": "OccurredUtc",
    "firstChoice": "FirstChoice",
    "secondChoice": "SecondChoice",
    "placement": "PlacementId",
    "capacity": "CapacitySequence",
    "due": "DueUtc",
}
CMD, APP_ID = case.CMD, case.CASE_ID
POL = "outputs('Policy')"
PURPOSE, VERB = f"{POL}?['purpose']", f"{POL}?['verb']"
PREV = "outputs('Previous_work')"
EV = case.EVIDENCE_INPUT
SERVICE, TERM, SLOT_ID = (f"{EV}?['service']", f"{EV}?['term']", f"{CMD}?['slot']")
PACKET = "outputs('Packet_to_record')"
OLD = "outputs('Prior_packet')"
PREPARING = f"equals({VERB},'prepare')"
CLAIMING = f"equals({VERB},'claim')"


def literal(value):
    return "json('" + json.dumps(value, separators=(",", ":")) + "')"


def work_stream(purpose, slot="'main'"):
    return f"concat('work/',string({APP_ID}),'/',{purpose},'/',{SERVICE},'/',{TERM},'/',{slot})"


def definitions(number):
    policies, shapes, schemas, roles = {}, {}, [], {}
    for purpose, spec in PURPOSES.items():
        if spec.number != number:
            continue
        transitions = {
            verb: TRANSITIONS[verb]
            for verb in ("prepare", "claim", "deliver", "uncertain", *spec.completions)
        }
        if purpose == "allocation":
            transitions["replan"] = (("claimed",), "preferred", "workforce")
            transitions["prefer"] = (("new", "preferred"), "preferred", "worker")
            transitions["prepare"] = (("preferred", "preview"), "preview", "workforce")
        for verb, (previous, state, role) in transitions.items():
            extra = {}
            if verb == "prepare":
                extra["variant"] = case.choices(*spec.variants)
                if spec.prerequisite or purpose == "allocation":
                    extra["dependency"] = REVISION
                if purpose in ("offer", "outcome"):
                    extra["decision"] = REVISION
                if purpose in ("kit", "briefing"):
                    extra["due"] = case.UTC
                if purpose in ("interview", "panelinvite", "questions", "outcome"):
                    extra["scheduled"] = case.UTC
                if purpose == "allocation":
                    extra.update(
                        placement={"anyOf": [TOKEN, {"type": "null"}]},
                        capacity={"anyOf": [REVISION, {"type": "null"}]},
                        dependency={"anyOf": [REVISION, {"type": "null"}]},
                        decision={"anyOf": [REVISION, {"type": "null"}]},
                    )
            if verb == "prefer":
                extra.update(firstChoice=TOKEN, secondChoice=TOKEN)
            if verb in RECEIPT_STEPS:
                extra.update(receipt=case.KEY, occurred=case.UTC)
            add_command(policies, shapes, schemas, roles, purpose, verb, previous, state, role, extra)
    if number == 3:
        for code, (previous, state, role) in ELIGIBILITY.items():
            _, verb = code.split("-")
            add_command(policies, shapes, schemas, roles, "eligibility", verb, previous, state, role, {})
    return policies, shapes, {"anyOf": schemas}, roles


def add_command(policies, shapes, schemas, roles, purpose, verb, previous, state, role, extra):
    code = purpose + "-" + verb
    policies[code] = {"purpose": purpose, "verb": verb, "previous": previous, "state": state, "role": role}
    roles[code] = role
    spec = record(**{**BASE_FIELDS, "action": case.choices(code), **extra})
    schemas.append(spec)
    saved = "body('Read_request')"
    cols = {**case.REQUEST_COLUMNS, **COLUMNS}
    shapes[code] = {
        k: {field: f"@{saved}?['{col}']" for field, col in case.EVIDENCE_COLUMNS.items()}
        if k == "evidence"
        else f"@{saved}?['{cols[k]}']"
        for k in spec["required"]
    }


def checked_event(label, key, expected, after=None):
    stored = f"outputs('{label}')"
    read = "Find_" + label
    return {
        read: lookup("CaseEvents", "@" + key, after),
        label: compose("@" + first_row(f"body('{read}')?['value']"), read),
        "Verify_" + label: case.reject_unless(
            f"and({case.exactly_one(read)},equals({stored}?['ApplicationId'],{APP_ID}),"
            f"equals({stored}?['Service'],{SERVICE}),equals({stored}?['Term'],{TERM}),{expected})",
            label + "Unconfirmed",
            label,
        ),
    }


def scoped_assets(label, key, schema, after=None):
    read = "Read_" + label
    return {
        read: lookup("RecruitmentResources", "@" + key, after),
        "One_" + label: case.reject_unless(case.exactly_one(read), label + "Unavailable", read),
        **checked_json(
            label,
            f"@json({first_row(f"body('{read}')?['value']")}?['SourceSnapshot'])",
            schema,
            "One_" + label,
        ),
    }


def dependencies(number):
    actions = {}
    branches = []
    for purpose, spec in PURPOSES.items():
        if spec.number != number or not spec.prerequisite and purpose != "allocation":
            continue
        previous, state = spec.prerequisite or ("offer", "accepted")
        label = "Dependency_" + purpose
        key = f"concat({work_stream(repr(previous))},'/',string(outputs('Dependency_sequence')))"
        gate = f"equals({PURPOSE},'{purpose}')"
        if purpose == "allocation":
            gate = "equals(outputs('Variant'),'allocated')"
        branches.append(
            (label, gate, checked_event(label, key, f"equals(outputs('{label}')?['State'],'{state}')"))
        )
    if number in (1, 9):
        decision = "outputs('Decision')"
        key = f"concat('decision/',string({APP_ID}),'/',{SERVICE},'/',{TERM},'/',string(outputs('Decision_sequence')))"
        required_state = (
            "'approved'"
            if number == 1
            else "if(contains(outputs('Variant'),'non-progress'),'declined','approved')"
        )
        expected = (
            f"and(equals({decision}?['State'],{required_state}),equals({decision}?['EvidenceReceiptId'],"
            "outputs('Registered')?['ID']))"
        )
        branches.append(("Decision", "equals(1,1)", checked_event("Decision", key, expected)))
    if number == 4:
        waitlist_key = f"concat('decision/',string({APP_ID}),'/',{SERVICE},'/',{TERM},'/',string(outputs('Decision_sequence')))"
        branches.append(
            (
                "Waitlist_decision",
                "equals(outputs('Variant'),'waitlist')",
                checked_event(
                    "Waitlist_decision",
                    waitlist_key,
                    "and(equals(outputs('Waitlist_decision')?['State'],'approved'),equals(outputs('Waitlist_decision')?['EvidenceReceiptId'],outputs('Registered')?['ID']))",
                ),
            )
        )
        prefix = f"concat('capacity/',string({APP_ID}),'/',{SERVICE},'/',{TERM},'/')"
        seq = "outputs('Capacity_sequence')"
        key = f"concat({prefix},string({seq}))"
        cap = checked_event("Capacity", key, "equals(outputs('Capacity')?['State'],'confirmed')")
        cap["Read_later_capacity"] = lookup(
            "CaseEvents", f"@concat({prefix},string(add({seq},1)))", "Verify_Capacity"
        )
        cap["Check_current_capacity"] = case.reject_unless(
            "empty(body('Read_later_capacity')?['value'])", "SupersededCapacity", "Read_later_capacity"
        )
        cap.update(
            scoped_assets(
                "Slot",
                f"concat('slot/',{SERVICE},'/',{TERM},'/',outputs('Placement'))",
                SLOT,
                "Check_current_capacity",
            )
        )
        cap["Check_slot"] = case.reject_unless(
            f"and(equals(body('Slot')?['service'],{SERVICE}),equals(body('Slot')?['term'],{TERM}),"
            "equals(body('Slot')?['placement'],outputs('Placement')),equals(body('Slot')?['available'],true),equals(body('Slot')?['accredited'],true))",
            "ClosedPlacement",
            "Check_Slot_text",
        )
        branches.append(("Placement_capacity", "equals(outputs('Variant'),'allocated')", cap))
    last = None
    for label, condition, content in branches:
        key = "Require_" + label
        actions[key] = branch(condition, content, after=last)
        last = key
    return actions


def prepare_packet(number):
    role_map = {purpose: s.recipient for purpose, s in PURPOSES.items() if s.number == number}
    audience = f"if(or(equals({PURPOSE},'coi'),equals({PURPOSE},'panelinvite'),equals({PURPOSE},'reference')),{SLOT_ID},outputs('Audience_roles')?[{PURPOSE}])"
    slot_checks = (
        f"if(equals({PURPOSE},'reference'),contains({literal(['first', 'second'])},{SLOT_ID}),"
        f"if(or(equals({PURPOSE},'coi'),equals({PURPOSE},'panelinvite')),startsWith({SLOT_ID},'panel-'),equals({SLOT_ID},'main')))"
    )
    actions = {
        "Audience_roles": compose(role_map),
        "Audience_key": compose("@" + audience, "Audience_roles"),
        "Check_recipient_slot": case.reject_unless(slot_checks, "RecipientSlotInvalid", "Audience_key"),
        **scoped_assets(
            "Audience",
            f"concat('route/',string({APP_ID}),'/',{SERVICE},'/',{TERM},'/',outputs('Audience_key'))",
            AUDIENCE,
            "Check_recipient_slot",
        ),
        "Check_audience_role": case.reject_unless(
            f"equals(body('Audience')?['role'],outputs('Audience_roles')?[{PURPOSE}])",
            "AudienceRoleMismatch",
            "Check_Audience_text",
        ),
        **scoped_assets(
            "Material",
            f"concat('material/',{PURPOSE},'/',outputs('Variant'))",
            MATERIAL,
            "Check_audience_role",
        ),
    }
    if number == 7:
        route = f"concat('route/',string({APP_ID}),'/',{SERVICE},'/',{TERM},'/first')"
        actions["Distinct_second_referee"] = branch(
            f"equals({SLOT_ID},'second')",
            {
                **scoped_assets("First_referee", route, AUDIENCE),
                "Check_referee_pair": case.reject_unless(
                    "and(equals(body('First_referee')?['role'],'referee'),not(equals(body('Audience')?['address'],body('First_referee')?['address'])))",
                    "RefereesMustDiffer",
                    "Check_First_referee_text",
                ),
            },
            after="Check_Material_text",
        )
    if number == 5:
        actions["Interview_length"] = case.reject_unless(
            f"or(equals({PURPOSE},'questions'),greater(body('Material')?['minutes'],0))",
            "InterviewDurationUnavailable",
            "Check_Material_text",
        )
        current = "json(outputs('Dependency_panelinvite')?['Packet'])"
        actions["Same_panel_schedule"] = case.reject_unless(
            f"if(equals({PURPOSE},'panelinvite'),and(equals(outputs('Scheduled'),{current}?['scheduled']),"
            f"equals(outputs('Variant'),{current}?['variant']),equals(body('Material')?['minutes'],{current}?['material']?['minutes'])),true)",
            "PanelScheduleChanged",
            "Interview_length",
        )

    def merged(field):
        return f"@replace(replace(replace(body('Material')?['{field}'],'[case]',{case.REFERENCE[1:]}),'[service]',{SERVICE}),'[term]',{TERM})"

    draft = {
        "caseReference": case.REFERENCE,
        "purpose": "@" + PURPOSE,
        "variant": "@outputs('Variant')",
        "service": "@" + SERVICE,
        "term": "@" + TERM,
        "audience": "@body('Audience')",
        "material": "@body('Material')",
        "subject": merged("subject"),
        "body": merged("text"),
        "dependency": "@outputs('Dependency_sequence')",
        "decision": "@outputs('Decision_sequence')",
        "capacity": "@outputs('Capacity_sequence')",
        "placement": "@outputs('Placement')",
        "scheduled": "@outputs('Scheduled')",
        "due": "@outputs('Due')",
    }
    if number == 4:
        draft.update(firstChoice=f"@{OLD}?['firstChoice']", secondChoice=f"@{OLD}?['secondChoice']")
    if number == 5:
        stamp = "outputs('Scheduled')"
        end = f"addMinutes({stamp},body('Material')?['minutes'],'yyyy-MM-ddTHH:mm:ssZ')"
        draft.update(
            startBrisbane=f"@convertTimeZone({stamp},'UTC','E. Australia Standard Time','yyyy-MM-dd HH:mm')",
            endUtc="@" + end,
            endBrisbane=f"@convertTimeZone({end},'UTC','E. Australia Standard Time','yyyy-MM-dd HH:mm')",
        )
    actions["Draft"] = compose(draft, list(actions)[-1])
    actions["Verify_release_edition"] = case.reject_unless(
        f"or({PREPARING},equals(outputs('Draft'),{OLD}))", "DraftChangedSincePreview", "Draft"
    )
    return actions


def case_workspace():
    # The root folder URL is read from the selected library, so renamed/localised libraries work.
    root = api(
        "HttpRequest",
        {
            "dataset": "@" + param("Site"),
            "parameters/method": "GET",
            "parameters/uri": f"@concat('_api/web/lists(guid''',{param('RecruitmentDocuments')},''')/RootFolder?$select=ServerRelativeUrl')",
            "parameters/headers": {"Accept": "application/json;odata=nometadata"},
        },
    )
    add = api(
        "CreateNewFolder",
        {**list_params("RecruitmentDocuments"), "parameters/path": case.REFERENCE},
        "Library_root",
    )
    add["inputs"]["retryPolicy"] = {"type": "none"}
    return {
        "Library_root": root,
        "Create_folder": add,
        "Workspace": api(
            "HttpRequest",
            {
                "dataset": "@" + param("Site"),
                "parameters/method": "GET",
                "parameters/uri": f"@concat('_api/web/lists(guid''',{param('RecruitmentDocuments')},''')/RootFolder/Folders(''',{case.REFERENCE[1:]},''')?$select=Name,ServerRelativeUrl,UniqueId')",
                "parameters/headers": {"Accept": "application/json;odata=nometadata"},
            },
            {"Create_folder": ALL},
        ),
        "Verify_workspace": case.reject_unless(
            f"and(equals(body('Workspace')?['Name'],{case.REFERENCE[1:]}),not(empty(body('Workspace')?['UniqueId'])),"
            f"equals(body('Workspace')?['ServerRelativeUrl'],concat(body('Library_root')?['ServerRelativeUrl'],'/',{case.REFERENCE[1:]})))",
            "WorkspaceUnconfirmed",
            "Workspace",
        ),
    }


def reservation_key():
    return f"concat('reservation/',{SERVICE},'/',{TERM},'/',outputs('Placement'))"


def allocation_receipt():
    key = "@" + reservation_key()
    conflict = case.queue_item(
        "slot_conflict",
        "placement-conflict",
        "@concat('placement-conflict/',outputs('Event_key_work'))",
        "Review the occupied placement and submit a revised allocation.",
        snapshot="@string(outputs('Snapshot_work'))",
    )
    return unique_write(
        "reservation",
        "CaseEvents",
        key,
        "@string(outputs('Reservation_details'))",
        {
            "ApplicationId": "@" + APP_ID,
            "CaseReference": case.REFERENCE,
            "Service": "@" + SERVICE,
            "Term": "@" + TERM,
            "State": "reserved",
            "Purpose": "allocation",
            "SubjectKey": "@outputs('Event_key_work')",
        },
        {"Receipt_allocated": case.receipt("work", "Recorded")},
        on_change=conflict,
        json_snapshot=True,
    )


def recruitment(number):
    policy, shapes, schema, roles = definitions(number)
    tables = ["Applications", "Reviews", "CaseRequests", "CaseGrants", "CaseEvents", *EXTRA_RESOURCES]
    trigger, actions = case.authorised_request(tables, shapes, schema, roles)
    registration = "first(body('Read_registration')?['value'])"
    binding = [
        f"and(not(empty({param(k)})),equals({registration}?['{k}Id'],{param(k)}))" for k in EXTRA_RESOURCES
    ]
    binding.append(f"not(equals({param(EXTRA_RESOURCES[0])},{param(EXTRA_RESOURCES[1])}))")
    safe_scope = (
        f"and(equals(body('Authority')?['service'],{SERVICE}),"
        f"if(equals({PURPOSE},'reference'),contains({literal(['first', 'second'])},{SLOT_ID}),"
        f"if(or(equals({PURPOSE},'coi'),equals({PURPOSE},'panelinvite')),startsWith({SLOT_ID},'panel-'),equals({SLOT_ID},'main'))))"
    )
    registered = "outputs('Registered')"
    evidence = ",".join(
        f"equals({registered}?['{column}'],{EV}?['{field}'])"
        for field, column in case.EVIDENCE_COLUMNS.items()
    )
    actions.update(
        {
            "Recruitment_binding": case.reject_unless(
                "and(" + ",".join(binding) + ")", "RecruitmentBindingMismatch", "Confirm_authority"
            ),
            "Policies": compose(policy, "Recruitment_binding"),
            "Policy": compose(f"@outputs('Policies')?[{case.ACTION}]", "Policies"),
            "Scoped_actor": case.reject_unless(safe_scope, "IncorrectRecruitmentScope", "Policy"),
            **checked_event(
                "Registered",
                case.evidence_key()[1:],
                f"and(equals({registered}?['State'],'evidence-registered'),{evidence})",
                "Scoped_actor",
            ),
            **case.event_sequence("work", "@" + work_stream(PURPOSE, SLOT_ID), "Verify_Registered"),
            "Prior_packet": compose(f"@json(coalesce({PREV}?['Packet'],'{{}}'))", "Event_key_work"),
            "Allowed_transition": case.reject_unless(
                f"contains({POL}?['previous'],coalesce({PREV}?['State'],'new'))",
                "InvalidRecruitmentTransition",
                "Prior_packet",
            ),
            "Confirm_recipient": case.reject_unless(
                f"if(and(or(contains({literal(['worker', 'panel', 'director'])},{case.ROLE}),equals({VERB},'confirm')),not(equals({VERB},'prefer'))),"
                f"equals({OLD}?['audience']?['address'],{case.ACTOR}),true)",
                "DifferentAssignedRecipient",
                "Allowed_transition",
            ),
            "Check_packet_evidence": case.reject_unless(
                f"if(contains({literal(['claim', 'deliver', 'uncertain'])},{VERB}),equals({PREV}?['EvidenceReceiptId'],{registered}?['ID']),true)",
                "PacketEvidenceChanged",
                "Confirm_recipient",
            ),
            "Verify_receipt": case.reject_unless(
                f"if(empty({CMD}?['occurred']),true,lessOrEquals(ticks({CMD}?['occurred']),ticks(outputs('At_request'))))",
                "FutureReceipt",
                "Check_packet_evidence",
            ),
            "Verify_signed_evidence": case.reject_unless(
                f"if(and(not(equals({PURPOSE},'eligibility')),contains({literal(sorted(SIGNED_STEPS))},{VERB})),"
                f"not(equals({PREV}?['EvidenceReceiptId'],{registered}?['ID'])),true)",
                "CompletionEvidenceRequired",
                "Verify_receipt",
            ),
        }
    )
    last = "Verify_signed_evidence"
    for name, field in (
        ("Variant", "variant"),
        ("Decision_sequence", "decision"),
        ("Dependency_sequence", "dependency"),
        ("Capacity_sequence", "capacity"),
        ("Placement", "placement"),
        ("Scheduled", "scheduled"),
        ("Due", "due"),
    ):
        actions[name] = compose(f"@coalesce({CMD}?['{field}'],{OLD}?['{field}'])", last)
        last = name
    if number == 3:
        actions["Kit_deadline"] = case.reject_unless(
            f"if(and({PREPARING},contains({literal(['kit', 'briefing'])},{PURPOSE})),greater(ticks(outputs('Due')),ticks(outputs('At_request'))),true)",
            "KitDeadlineElapsed",
            last,
        )
        last = "Kit_deadline"
    preview = f"or({PREPARING},{CLAIMING})"
    deps = dependencies(number)
    actions["Check_dependencies"] = branch(preview, deps, after=last) if deps else compose(True, last)
    actions["Make_packet"] = branch(preview, prepare_packet(number), after="Check_dependencies")
    last = "Make_packet"
    if number in (5, 9):
        due = f"or(equals({PURPOSE},'questions'),startsWith(coalesce(outputs('Variant'),''),'delayed-'))"
        actions["Check_release_time"] = case.reject_unless(
            f"if(and({CLAIMING},{due}),lessOrEquals(ticks(outputs('Scheduled')),ticks(outputs('At_request'))),true)",
            "ScheduledReleaseNotDue",
            last,
        )
        last = "Check_release_time"
    packet_expr = f"if({preview},outputs('Draft'),{OLD})"
    if number == 3:
        actions["Create_case_workspace"] = branch(
            "equals(body('Request')?['action'],'eligibility-clear')", case_workspace(), after=last
        )
        last = "Create_case_workspace"
        packet_expr = f"if(equals({case.ACTION},'eligibility-clear'),body('Workspace'),{packet_expr})"
    if number == 4:
        preference = f"equals({VERB},'prefer')"
        actions["Check_preferences"] = case.reject_unless(
            f"or(not({preference}),not(equals({CMD}?['firstChoice'],{CMD}?['secondChoice'])))",
            "DuplicatePlacementPreference",
            last,
        )
        actions["Preferences_submitted"] = compose(
            {"firstChoice": f"@{CMD}?['firstChoice']", "secondChoice": f"@{CMD}?['secondChoice']"},
            "Check_preferences",
        )
        actions["Valid_replan"] = case.reject_unless(
            f"or(not(equals({VERB},'replan')),equals(outputs('Variant'),'allocated'))",
            "ReplanNeedsOccupiedSlot",
            "Preferences_submitted",
        )
        actions["Reservation_details"] = compose(
            {
                "applicationId": "@" + APP_ID,
                "placement": "@outputs('Placement')",
                "service": "@" + SERVICE,
                "term": "@" + TERM,
            },
            "Valid_replan",
        )
        settle = f"and(equals(outputs('Variant'),'allocated'),contains({literal(['deliver', 'accept', 'decline', 'replan'])},{VERB}))"
        owner = first_row("body('Find_reservation')?['value']")
        actions["Check_reservation_owner"] = branch(
            settle,
            {
                "Find_reservation": lookup("CaseEvents", "@" + reservation_key()),
                "Slot_owner": case.reject_unless(
                    f"and({case.exactly_one('Find_reservation')},equals({owner}?['State'],'reserved'),"
                    f"if(equals({VERB},'replan'),not(equals({owner}?['ApplicationId'],{APP_ID})),equals({owner}?['ApplicationId'],{APP_ID})))",
                    "PlacementOwnershipUnconfirmed",
                    "Find_reservation",
                ),
            },
            after="Reservation_details",
        )
        last = "Check_reservation_owner"
        packet_expr = f"if({preference},outputs('Preferences_submitted'),{packet_expr})"
    actions["Packet_to_record"] = compose("@" + packet_expr, last)
    follow = {
        "Queue_exception": branch(
            f"contains({literal(['uncertain', 'refer', 'return', 'disclose', 'decline'])},{VERB})",
            case.queue_item(
                "recruitment_exception",
                "recruitment-exception",
                "@concat('exception/',outputs('Event_key_work'))",
                "Review the recorded reason and evidence on this case before continuing.",
                snapshot="@string(outputs('Snapshot_work'))",
            ),
            {"Receipt_work": case.receipt("work", "Recorded")},
        )
    }
    if number == 4:
        follow = {
            "Claim_placement": branch(
                f"and({CLAIMING},equals(outputs('Variant'),'allocated'))", allocation_receipt(), follow
            )
        }
    state = f"{POL}?['state']"
    if number == 4:
        state = f"if(and(equals(outputs('Variant'),'waitlist'),equals({VERB},'accept')),'waitlist-acknowledged',{state})"
    actions.update(
        case.event_write(
            "work",
            "@outputs('Event_key_work')",
            {
                **case.sequence_fields("work"),
                **case.evidence_fields(),
                "EvidenceReceiptId": f"@{registered}?['ID']",
                "State": "@" + state,
                "Purpose": "@" + PURPOSE,
                "WorkSlot": "@" + SLOT_ID,
                "Packet": "@string(" + PACKET + ")",
                "ReceiptRef": f"@{CMD}?['receipt']",
                "OccurredUtc": f"@{CMD}?['occurred']",
            },
            "Packet_to_record",
            snapshot_extra={"request": "@" + CMD},
            follow_up=follow,
        )
    )
    complete(actions, "Resolve_work")
    return trigger, actions, ["Site", "IntakeProfile", *RESOURCES]
