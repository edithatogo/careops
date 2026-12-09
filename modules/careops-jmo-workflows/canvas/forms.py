"""Control properties and Power Fx for the two JMO fictional pilot forms."""

from collections.abc import Iterable

from intake.casework import EVIDENCE_COLUMNS, REQUEST_COLUMNS, REQUESTS

INK = "RGBA(20,41,53,1)"
MUTED = "RGBA(68,89,101,1)"
BACKGROUND = "RGBA(244,249,251,1)"
WHITE = "RGBA(255,255,255,1)"
TEAL = "RGBA(0,90,91,1)"
BORDER = "RGBA(97,126,137,1)"
LEFT = "Max(24, (Parent.Width - 704) / 2)"
WIDTH = "Min(704, Parent.Width - 48)"
HALF = f"({WIDTH} - 16) / 2"

ROLE_NAMES = {
    "worker": "Worker",
    "supervisor": "Clinical supervisor",
    "workforce": "Medical workforce",
    "custodian": "Campaign custodian",
    "manager": "Hiring manager",
    "delegate": "Appointment delegate",
}
ACTION_NAMES = {
    "worker-correction": "Request a correction",
    "supervisor-confirm": "Confirm capacity",
    "supervisor-return": "Return capacity request",
    "workforce-close": "Close an exception",
    "workforce-open": "Raise an exception",
    "evidence-register": "Register an evidence edition",
    "custodian-acknowledge": "Acknowledge an exception",
    "custodian-record-match": "Record a confirmed match",
    "custodian-authorise-reopen": "Authorise reopening",
    "manager-recommend": "Record a recommendation",
    "delegate-approve": "Approve",
    "delegate-decline": "Decline",
    "delegate-return": "Return to manager",
}
DETAIL_NAMES = {
    "expected": ("Expected sequence or revision", "0"),
    "taskKey": ("Capacity task reference", "task/fictional-01"),
    "reviewKey": ("Exception reference", "review/fictional-01"),
    "relatedKey": ("Related record reference", "record/fictional-01"),
    "campaignKey": ("Campaign record key", "campaign/fictional-01"),
    "otherCase": ("Other fictional case reference", "JMO-FICT-1002"),
    "newRevision": ("Authorised new revision", "2"),
    "recommendation": ("Recommendation", "recommend or do-not-recommend"),
}
EVIDENCE_NAMES = {
    "edition": ("Evidence edition", "edition-1"),
    "reference": ("Evidence reference", "evidence/fictional-01"),
    "sha256": ("Evidence SHA-256", "64 lowercase hexadecimal characters"),
    "service": ("Service", "river"),
    "term": ("Term", "term-1"),
}
INTAKE_COLUMNS = ("Title", "IntakeKey", "Contact", "Service", "Term", "Supervision")


def quoted(value: str) -> str:
    return '"' + value.replace('"', '""') + '"'


def switch(value: str, branches: Iterable[tuple[str, str]], default: str) -> str:
    pairs = (f"{quoted(key)}, {formula}" for key, formula in branches)
    return f"Switch({value}, " + ", ".join([*pairs, default]) + ")"


def label(text, y, *, size=14, height=34, color=INK, x=LEFT, width=WIDTH, visible="true"):
    return "label", dict(
        Text=text, X=x, Y=str(y), Width=width, Height=str(height), Size=str(size),
        Color=color, Visible=visible, Wrap="true", AutoHeight="false",
    )


def button(text, y, action, *, x=LEFT, width=WIDTH, visible="true", active=None, enabled="true"):
    return "button", dict(
        Text=quoted(text), X=x, Y=str(y), Width=width, Height="44", Size="13",
        BorderColor=TEAL, BorderThickness="1", Visible=visible, TabIndex="0",
        DisplayMode=f"If({enabled}, DisplayMode.Edit, DisplayMode.Disabled)",
        Fill=TEAL if active is None else f"If({active}, {TEAL}, {WHITE})",
        Color=WHITE if active is None else f"If({active}, {WHITE}, {TEAL})",
        HoverFill=TEAL, HoverColor=WHITE, PressedFill=TEAL, PressedColor=WHITE,
        FocusedBorderColor=INK, FocusedBorderThickness="3",
        RadiusTopLeft="6", RadiusTopRight="6", RadiusBottomLeft="6", RadiusBottomRight="6",
        OnSelect=action,
    )


def field(name, title, hint, y, *, x=LEFT, width=WIDTH, visible="true", multiline=False, default='""', limit=255):
    return {
        name + "Label": label(quoted(title), y, size=13, height=27, x=x, width=width, visible=visible),
        name: ("text", dict(
            X=x, Y=f"{y} + 29", Width=width, Height="76" if multiline else "44", Size="14",
            AccessibleLabel=quoted(title), HintText=quoted(hint), MaxLength=str(limit),
            Default=default, Visible=visible, Fill=WHITE, Color=INK, BorderColor=BORDER,
            FocusedBorderColor=TEAL, FocusedBorderThickness="3", TabIndex="0",
            Mode="TextMode.MultiLine" if multiline else "TextMode.SingleLine",
        )),
    }


def header(heading, detail):
    return {
        "Heading": label(quoted(heading), 19, height=50, size=26),
        "Instructions": label(quoted(detail), 72, size=14, height=57, color=MUTED),
    }


def input_value(name):
    return f"TrimEnds({name}.Text)"


def matches(value, pattern):
    # Power Fx requires the trailing literal hyphen in a regex character class to be escaped.
    power_fx_pattern = pattern.replace("-]", r"\-]")
    return f"IsMatch({value}, {quoted(power_fx_pattern)}, MatchOptions.Complete)"


def status(y=628):
    control, properties = label("PilotStatus", y, height=59, color=TEAL)
    return control, {**properties, "Live": "Live.Polite"}


def start_intake():
    return (
        'Set(IntakeKey, "canvas/" & Lower(Text(GUID()))); '
        'Set(IntakeService, Blank()); Set(IntakeTerm, Blank()); Set(IntakeSupervision, Blank()); '
        'Set(IntakeExample, false); Reset(Contact); Set(PilotStatus, ""); Set(IntakeReceipt, Blank())'
    )


def intake_submit(connected):
    payload = '{Title: IntakeKey, IntakeKey: IntakeKey, Contact: contact, Service: IntakeService, Term: IntakeTerm, Supervision: IntakeSupervision}'
    source = "PilotIntakes" if connected else "FictionalIntakes"
    write = (
        f"Set(SavedIntake, Patch(PilotIntakes, Defaults(PilotIntakes), {payload}))"
        if connected else
        f"Collect(FictionalIntakes, Patch({payload}, {{ID: CountRows(FictionalIntakes) + 1}})); "
        "Set(SavedIntake, LookUp(FictionalIntakes, IntakeKey = activeKey))"
    )
    valid_email = matches("contact", "[a-z0-9._+-]{1,100}@example[.]invalid")
    scope = "SharePoint pilot" if connected else "this session"
    return f'''With({{contact: Lower({input_value("Contact")}), activeKey: IntakeKey}},
    If(!{valid_email}, Set(PilotStatus, "Enter a fictional address ending in @example.invalid."),
        IsBlank(IntakeService) || IsBlank(IntakeTerm) || IsBlank(IntakeSupervision),
        Set(PilotStatus, "Select a service, a term and a supervision answer."),
        Set(PilotBusy, true);
        IfError(
            Set(SavedIntake, LookUp({source}, IntakeKey = activeKey));
            If(IsBlank(SavedIntake.ID), {write});
            If(IsBlank(SavedIntake.ID),
                Set(PilotStatus, "The receipt could not be verified. Check this submission again."),
                SavedIntake.Contact = contact && SavedIntake.Service = IntakeService &&
                SavedIntake.Term = IntakeTerm && SavedIntake.Supervision = IntakeSupervision,
                Set(IntakeReceipt, SavedIntake.ID);
                Set(PilotStatus, "Saved in {scope}. Intake receipt " & Text(IntakeReceipt) & "."),
                Set(PilotStatus, "This receipt already has different answers. The first answers were kept.")),
            Set(PilotStatus, "The receipt could not be verified. Check this same submission again."));
        Set(PilotBusy, false)))
'''


def intake_screen(connected):
    controls = header(
        "Local application intake",
        "Fictional pilot. Use a sample address and select your preferred service and term.",
    )
    controls.update(field(
        "Contact", "Contact email", "applicant@example.invalid", 139, limit=116,
        default='If(IntakeExample, "applicant@example.invalid", "")',
    ))
    for state, prompt, y, options in [
        ("IntakeService", "Service preference", 223, [("River", "river"), ("Coast", "coast")]),
        ("IntakeTerm", "Term preference", 313, [("Term 1", "term-1"), ("Term 2", "term-2")]),
        ("IntakeSupervision", "Do you need clinical supervision?", 403, [("Requested", "requested"), ("Not requested", "not-requested")]),
    ]:
        controls[state + "Label"] = label(quoted(prompt), y, size=13, height=33)
        for i, (title, value) in enumerate(options):
            choose = f"Set({state}, {quoted(value)})"
            controls[state + str(i)] = button(
                title, y + 33, choose, active=f"{state} = {quoted(value)}", width=HALF,
                x=LEFT if i == 0 else f"{LEFT} + {HALF} + 16", enabled="!PilotBusy",
            )
    controls.update({
        "SaveIntake": button("Save fictional intake", 520, intake_submit(connected), enabled="!PilotBusy"),
        "LoadSample": button("Use sample answers", 578,
            'Set(IntakeExample, true); Reset(Contact); Set(IntakeService, "river"); Set(IntakeTerm, "term-1"); Set(IntakeSupervision, "requested")',
            width=HALF, visible="IsBlank(IntakeReceipt)", active="false", enabled="!PilotBusy"),
        "NewIntake": button("Clear form for a new intake", 578, start_intake(),
            width=HALF, x=f"{LEFT} + {HALF} + 16", active="false", enabled="!PilotBusy"),
        "Receipt": status(638),
    })
    return {"Intake": controls}


def detail_input(name):
    return input_value("Edit" + name)


def detail_value(name):
    value = detail_input(name)
    return f"IfError(Value({value}), -1)" if name in {"expected", "newRevision"} else value


def in_contract(value, schema):
    if "enum" in schema:
        return f"{value} in [{', '.join(quoted(v) for v in schema['enum'])}]"
    if schema["type"] == "integer":
        lower = schema["minimum"]
        upper = schema["maximum"]
        return f"{matches(value, '[0-9]{1,10}')} && {lower} <= IfError(Value({value}), -1) && IfError(Value({value}), -1) <= {upper}"
    if "pattern" in schema:
        return matches(value, schema["pattern"].removeprefix("^").removesuffix("$"))
    raise ValueError("Unsupported Canvas input schema")


def field_rules(actions, *, evidence):
    checks = []
    for action, (_, fields) in actions.items():
        if evidence:
            selected = fields.get("evidence", {}).get("properties", {})
        else:
            selected = {name: schema for name, schema in fields.items() if name != "evidence"}
        rules = [in_contract(detail_input(name), schema) for name, schema in selected.items()]
        checks.append((action, " && ".join(rules) or "true"))
    return switch("RequestAction", checks, "false")


def request_payload(extra):
    output = {"Title": "TrimEnds(CaseReference.Text)", "ActionCode": "RequestAction", "RequestReason": "TrimEnds(Reason.Text)"}
    for name in extra:
        if name == "evidence":
            output.update({column: detail_input(key) for key, column in EVIDENCE_COLUMNS.items()})
        else:
            output[REQUEST_COLUMNS[name]] = detail_value(name)
    return "{" + ", ".join(f"{name}: {value}" for name, value in output.items()) + "}"


def request_submit(connected):
    def submit(extra):
        payload = request_payload(extra)
        if connected:
            return f"Set(RequestReceipt, Patch(PilotRequests, Defaults(PilotRequests), {payload}).ID)"
        return (
            "Set(RequestReceipt, CountRows(FictionalRequests) + 1); "
            f"Collect(FictionalRequests, Patch({payload}, {{ID: RequestReceipt}}))"
        )

    send = switch("RequestAction", ((action, submit(extra)) for action, (_, extra) in REQUESTS.items()), "Blank()")
    scope = "SharePoint pilot" if connected else "this session"
    return f'''If(IsBlank(RequestReceipt) && !RequestSaveUncertain,
    Set(PilotBusy, true);
    IfError(
        {send};
        If(IsBlank(RequestReceipt),
            Set(RequestSaveUncertain, true);
            Set(PilotStatus, "Save could not be verified. Check your request before starting again."),
            Set(PilotStatus, "Saved in {scope}. Request receipt " & Text(RequestReceipt) & ". Awaiting workforce review.")),
        Set(RequestSaveUncertain, true);
        Set(PilotStatus, "Save could not be verified. Check your request before starting again."));
    Set(PilotBusy, false))
'''


def staff_screens(connected, *, workforce=False):
    assert set(ACTION_NAMES) == set(REQUESTS)
    assert set(ROLE_NAMES) == {role for role, _ in REQUESTS.values()}
    choose = header(
        "Staff case requests",
        "Choose the role and action you want to rehearse. Use the case reference from your fictional packet.",
    )
    for i, (role, title) in enumerate(ROLE_NAMES.items()):
        choose["Role" + str(i)] = button(
            title, 148 + i // 2 * 56, f'Set(RequestRole, {quoted(role)}); Set(RequestAction, Blank()); Set(PilotStatus, "")',
            width=HALF, x=LEFT if i % 2 == 0 else f"{LEFT} + {HALF} + 16",
            active=f"RequestRole = {quoted(role)}",
        )
    choose["ActionLabel"] = label(quoted("What do you need to do?"), 331, visible="!IsBlank(RequestRole)")
    for i, role in enumerate(ROLE_NAMES):
        for j, action in enumerate(key for key, (required, _) in REQUESTS.items() if required == role):
            choose[f"Action{i}_{j}"] = button(
                ACTION_NAMES[action], 370 + j // 2 * 56, f"Set(RequestAction, {quoted(action)})",
                width=HALF, x=LEFT if j % 2 == 0 else f"{LEFT} + {HALF} + 16",
                visible=f"RequestRole = {quoted(role)}", active=f"RequestAction = {quoted(action)}",
            )
    choose["StartRequest"] = button(
        "Continue", 499,
        'Set(PilotStatus, ""); Navigate(RequestDetails, ScreenTransition.None)',
        enabled="!IsBlank(RequestAction)",
    )

    details = header("Request details", "Use fictional details only. The reason travels with the case reference.")
    details["SelectedAction"] = label(
        switch("RequestAction", ((k, quoted(v)) for k, v in ACTION_NAMES.items()), '""'), 128,
        size=15, color=TEAL,
    )
    details.update(field(
        "CaseReference", "Case reference", "JMO-FICT-1001", 163,
        limit=120 if workforce else 13,
        default='Coalesce(WorkforceCase.CaseReference, "")' if workforce else '""',
    ))
    details.update(field("Reason", "Reason for the request", "Briefly explain the correction or decision.", 246, multiline=True, limit=1000))
    for name, (title, hint) in DETAIL_NAMES.items():
        slots = [
            (action, str(keys.index(name)))
            for action, (_, extra) in REQUESTS.items()
            for keys in [[key for key in extra if key != "evidence"]]
            if name in keys
        ]
        pos = switch("RequestAction", slots, "-1")
        details.update(field(
            "Edit" + name, title, hint, f"366 + RoundDown({pos} / 2, 0) * 82",
            width=HALF, x=f"If(Mod({pos}, 2) = 0, {LEFT}, {LEFT} + {HALF} + 16)",
            visible=f"{pos} >= 0", limit=240,
        ))
        if name == "expected":
            caption = f'If(RequestAction = "workforce-close", "Major List version you reviewed", {quoted(title)})'
            details["EditexpectedLabel"][1]["Text"] = caption
            details["Editexpected"][1].update(
                AccessibleLabel=caption,
                HintText='If(RequestAction = "workforce-close", "Enter 2 for version 2.0", "0")',
            )
    evidence_actions = "RequestAction in [" + ", ".join(quoted(a) for a, (_, cols) in REQUESTS.items() if "evidence" in cols) + "]"
    details_valid = field_rules(REQUESTS, evidence=False)
    case_pattern = matches(
        input_value("CaseReference"), "[A-Z][A-Za-z0-9-]{1,119}" if workforce else "JMO-FICT-[0-9]{4}",
    )
    case_prompt = "Enter the case reference from Case details." if workforce else (
        "Use a fictional case reference such as JMO-FICT-1001."
    )
    submit = request_submit(connected)
    validate_details = f'''If(!{case_pattern}, Set(PilotStatus, {quoted(case_prompt)}),
        IsBlank({input_value("Reason")}), Set(PilotStatus, "Enter a reason for the request."),
        !({details_valid}), Set(PilotStatus, "Check the required references, sequence or recommendation."),
        {evidence_actions}, Set(PilotStatus, ""); Navigate(RequestEvidence, ScreenTransition.None),
        {submit})
'''
    editable = "!PilotBusy && IsBlank(RequestReceipt) && !RequestSaveUncertain"
    details["ContinueToEvidence"] = button(
        "Continue to evidence", 555, validate_details, visible=evidence_actions, enabled=editable,
    )
    details["SaveRequest"] = button(
        "Save fictional request", 555, validate_details, visible=f"!({evidence_actions})", enabled=editable,
    )
    details["BackToAction"] = button(
        "Back to role and action", 610, 'Set(PilotStatus, ""); Navigate(RequestType, ScreenTransition.None)',
        width=HALF, active="false", enabled=editable,
    )
    details["Receipt"] = status(666)

    evidence = header("Evidence edition", "Copy the exact identifiers from the fictional evidence packet.")
    for i, (name, (title, hint)) in enumerate(EVIDENCE_NAMES.items()):
        evidence.update(field(
            "Edit" + name, title, hint, 142 + i * 79,
            limit=64 if name == "sha256" else 160,
        ))
    validate_evidence = (
        f'If(!({field_rules(REQUESTS, evidence=True)}), '
        f'Set(PilotStatus, "Enter the edition, reference, 64-character hash, service and term."), {submit})'
    )
    evidence["SaveRequest"] = button("Save fictional request", 555, validate_evidence, enabled=editable)
    evidence["BackToDetails"] = button(
        "Back to request details", 610, 'Set(PilotStatus, ""); Navigate(RequestDetails, ScreenTransition.None)',
        width=HALF, active="false", enabled=editable,
    )
    evidence["Receipt"] = status(666)
    reset = "; ".join(
        f"Reset({name})" for name in (
            "CaseReference", "Reason", *("Edit" + key for key in DETAIL_NAMES),
            *("Edit" + key for key in EVIDENCE_NAMES),
        )
    ) + '; Set(RequestRole, Blank()); Set(RequestAction, Blank()); Set(RequestReceipt, Blank()); Set(PilotStatus, ""); Navigate(RequestType, ScreenTransition.None)'
    for controls in (details, evidence):
        controls["NewRequest"] = button(
            "Start another request", 610, reset, x=f"{LEFT} + {HALF} + 16", width=HALF,
            visible="!IsBlank(RequestReceipt)", active="false", enabled="!PilotBusy",
        )
    return {"RequestType": choose, "RequestDetails": details, "RequestEvidence": evidence}
