"""Guided staff entry for the existing, strictly typed screening request contract."""

from clinician_onboarding.contracts import CHECKS, FILE_VERSION, REFERENCE

from .case_views import RIGHT, data, go
from .forms import (
    HALF,
    button,
    field,
    header,
    input_value,
    label,
    matches,
    quoted,
    status,
)

AHPRA = (
    ("copyAuthority", "Authority to retain the register PDF"),
    ("identityMatched", "Identity matches the applicant"),
    ("registrationCurrent", "Registration is current"),
    ("categoryMatches", "Registration category matches the claim"),
    ("qualificationsMatch", "Qualifications match the claims"),
    ("conditionsCompatible", "Conditions are compatible with the role"),
)
OUTCOMES = {
    "ahpra": (
        ("verified-for-role", "Verified for role"),
        ("follow-up", "Follow-up"),
        ("unable-to-verify", "Unable to verify"),
    ),
    "google": (
        ("no-role-relevant-issue", "No role-relevant issue"),
        ("refer", "Refer"),
        ("incomplete", "Incomplete"),
    ),
}
EDITABLE = "!PilotBusy && !ScreeningUncertain && IsBlank(ScreeningReceipt)"
GOOGLE = 'ScreeningKind = "google"'
FILE_INPUTS = [f"Pdf{page}{part}" for page in range(1, 6) for part in ("Id", "Version")]


def flag(name):
    return "Review" + name[0].upper() + name[1:]


def select_action(kind, action):
    edition = CHECKS[kind]["edition"]
    base = (
        f'Set(ScreeningAction, "onboarding-{kind}-{action}"); Set(ScreeningKind, "{kind}"); '
        f"Set(ScreeningRole, WorkforceCase.OnboardingRoleRef); Set(ScreeningClaims, WorkforceCase.OnboardingClaimsEdition); "
        f'Set(ScreeningEdition, WorkforceCase.{edition}); Set(PilotStatus, ""); '
    )
    if action == "start":
        return base + 'Set(PilotStatus, "Ready to save a start request.")'
    resets = [f"Set({flag(name)}, false)" for name, _ in AHPRA]
    resets += [
        f"Reset({name})"
        for name in (
            "CaptureReference",
            *FILE_INPUTS,
            "SearchQuery",
            "SearchLocale",
            "Shortfall",
            "ReviewReason",
        )
    ]
    return base + "; ".join(
        [
            *resets,
            "Clear(ReviewPdfs)",
            "Set(ReviewAllPages, false)",
            'Set(CaptureState, "")',
            'Set(ReviewOutcome, "")',
            go("ReviewEvidence"),
        ]
    )


def pdf_input_rows():
    rows = ", ".join(
        f"{{page: {i}, entered: {input_value(f'Pdf{i}Id')}, version: {input_value(f'Pdf{i}Version')}}}"
        for i in range(1, 6)
    )
    return f"Filter(Table({rows}), ({GOOGLE} || page = 1) && (!IsBlank(entered) || !IsBlank(version)))"


def pdf_issue():
    item = matches("entered", "[1-9][0-9]{0,9}")
    version = matches("version", FILE_VERSION["pattern"].strip("^$"))
    capture = matches(input_value("CaptureReference"), REFERENCE["pattern"].strip("^$"))
    return f"""If(!{capture}, "Enter a capture reference using letters, numbers or hyphens.",
        CountIf(filled, !{item} || !{version}) > 0, "Enter a positive item ID and a saved version such as 1.0 for each PDF.",
        CountIf(filled, Value(entered) > 2147483647) > 0, "One item ID is too large.",
        CountRows(Distinct(filled, entered)) <> CountRows(filled), "Each saved PDF needs a different item ID.", "")"""


FILE_TABLE = "ForAll(filled As pdf, {page: pdf.page, itemId: Value(pdf.entered), version: pdf.version})"


def prepare_evidence():
    return f"""With({{filled: {pdf_input_rows()}}}, With({{issue: {pdf_issue()}}},
        If(!IsBlank(issue), Set(PilotStatus, issue),
            ClearCollect(ReviewPdfs, {FILE_TABLE}); Set(PilotStatus, "");
            If({GOOGLE}, {go("GoogleCapture")}, {go("AhpraReview")}))))"""


def google_issue():
    return f"""If(IsBlank({input_value("SearchQuery")}) || IsBlank({input_value("SearchLocale")}) || IsBlank(CaptureState),
        "Record the query, locale and how the search ended.",
        CaptureState = "five-pages" && (CountRows(ReviewPdfs) <> 5 || !IsBlank({input_value("Shortfall")})),
        "Five pages requires five saved PDFs and an empty shortfall reason.",
        CaptureState <> "five-pages" && IsBlank({input_value("Shortfall")}),
        "Record why fewer pages were available or capture was obstructed.",
        CaptureState = "natural-end" && (CountRows(ReviewPdfs) < 1 || CountRows(ReviewPdfs) > 4 || CountIf(ReviewPdfs, page > CountRows(ReviewPdfs)) > 0),
        "Natural end requires consecutive pages from page 1, ending before page 5.", "")"""


def google_next():
    return f"""With({{issue: {google_issue()}}}, If(!IsBlank(issue), Set(PilotStatus, issue),
        Set(PilotStatus, ""); {go("ReviewFinding")}))"""


def finding_issue():
    flags = " && ".join(flag(name) for name, _ in AHPRA)
    return f"""If(IsBlank(ReviewOutcome) || IsBlank({input_value("ReviewReason")}), "Select an outcome and give the reason.",
        ScreeningKind = "ahpra" && !ReviewCopyAuthority && CountRows(ReviewPdfs) > 0, "Remove the PDF or confirm copy authority.",
        ReviewOutcome = "verified-for-role" && !(ReviewAllPages && CountRows(ReviewPdfs) = 1 && {flags}),
        "Verification needs one reviewed PDF and all six confirmations.",
        ReviewOutcome = "no-role-relevant-issue" && !(ReviewAllPages && CaptureState = "five-pages" && CountRows(ReviewPdfs) = 5),
        "A clear Google result needs all five reviewed PDFs.", "")"""


def payload(kind, *, start=False):
    base = "roleRef: ScreeningRole, claimsEdition: ScreeningClaims, evidenceEdition: ScreeningEdition"
    if start:
        return f"JSON({{{base}}}, JSONFormat.Compact)"
    common = (
        f'captureRef: {input_value("CaptureReference")}, checkedAt: Left(Text(Now(), DateTimeFormat.UTC), 19) & "Z", '
        f"reason: {input_value('ReviewReason')}, reviewedAll: ReviewAllPages, outcome: ReviewOutcome, files: ReviewPdfs"
    )
    extra = (
        ", ".join(f"{key}: {flag(key)}" for key, _ in AHPRA)
        if kind == "ahpra"
        else f"query: {input_value('SearchQuery')}, locale: {input_value('SearchLocale')}, captureState: CaptureState, "
        f"shortfallReason: {input_value('Shortfall')}"
    )
    # Serialize each alternative independently. Power Fx unifies record types in If.
    return f"JSON({{{base}, review: {{{common}, {extra}}}}}, JSONFormat.Compact)"


CASE_CHANGED = (
    'IsBlank(currentCase.ID) || currentCase.RecordState <> "Open" || currentCase.OnboardingRoleRef <> ScreeningRole '
    '|| currentCase.OnboardingClaimsEdition <> ScreeningClaims || If(ScreeningKind = "ahpra", '
    "currentCase.OnboardingAhpraEdition, currentCase.OnboardingGoogleEdition) <> ScreeningEdition"
)


def save(connected, *, start):
    cases = data(connected, "Cases")
    kind_payload = (
        payload("ahpra", start=True)
        if start
        else f"If({GOOGLE}, {payload('google')}, {payload('ahpra')})"
    )
    uncertain = 'Set(ScreeningUncertain, true); Set(PilotStatus, "Save unconfirmed. Check the case request list before retrying.")'
    denied = 'Set(PilotStatus, "Could not re-read the case. Reopen the case and check your access.")'
    if connected:
        write = "Set(ScreeningReceipt, Patch(PilotRequests, Defaults(PilotRequests), request).ID)"
    else:
        write = "Set(ScreeningReceipt, CountRows(FictionalRequests) + 1); Collect(FictionalRequests, Patch(request, {ID: ScreeningReceipt}))"
    success = 'Set(PilotStatus, "Request " & Text(ScreeningReceipt) & " saved. Check the current receipt on the case.")'
    submit = f"""With({{request: {{Title: WorkforceCase.CaseReference, ActionCode: ScreeningAction,
        RequestReason: "Screening request", ScreeningPayload: {kind_payload}}}}},
        Set(PendingScreenRequest, request); IfError({write}, {uncertain}, If(IsBlank(ScreeningReceipt), {uncertain}, Set(PendingScreenRequest, Blank()); {success})))"""
    caseref = f"LookUp({cases}, ID = WorkforceCase.ID && CaseReference = WorkforceCase.CaseReference)"
    fresh = f'With({{currentCase: {caseref}}}, If({CASE_CHANGED}, Set(PilotStatus, "Case or evidence edition changed. Reopen the case and review the current evidence."), {submit}))'
    preflight = (
        f"IfError(Refresh({cases}), {denied}, {fresh}, {denied})"
        if connected
        else f"IfError({fresh}, {denied})"
    )
    execute = f"Set(PilotBusy, true); {preflight}; Set(PilotBusy, false)"
    if not start:
        execute = f"With({{issue: {finding_issue()}}}, If(!IsBlank(issue), Set(PilotStatus, issue), {execute}))"
    suffix = "-start" if start else "-review"
    return f'''If(!({EDITABLE}) || !EndsWith(Coalesce(ScreeningAction, ""), "{suffix}") || IsBlank(ScreeningRole)
        || IsBlank(ScreeningClaims) || IsBlank(ScreeningEdition), Set(PilotStatus, "Choose a check on a case with current editions."),
        {execute})'''


REQUEST_MISMATCH = """IsBlank(saved.ID) || saved.Title <> PendingScreenRequest.Title
                    || saved.ActionCode <> PendingScreenRequest.ActionCode
                    || Len(saved.ScreeningPayload) <> Len(PendingScreenRequest.ScreeningPayload)
                    || !(PendingScreenRequest.ScreeningPayload exactin saved.ScreeningPayload)"""


def reconcile_request(connected):
    requests = data(connected, "Requests")
    denied = 'Set(PilotStatus, "Request could not be read. Keep this save on hold.")'
    refresh = f"Refresh({requests}), {denied}, " if connected else ""
    valid = matches("submittedId", "[1-9][0-9]{0,9}")
    return f"""With({{submittedId: {input_value("UnconfirmedRequestId")}}},
        If(!{valid} || IfError(Value(submittedId), 2147483648) > 2147483647,
            Set(PilotStatus, "Enter the saved request item ID from the restricted list."),
            IfError({refresh}With({{saved: LookUp({requests}, ID = Value(submittedId))}},
                If({REQUEST_MISMATCH},
                    Set(PilotStatus, "The saved record does not match this request. Keep the save on hold."),
                    Set(ScreeningReceipt, saved.ID); Set(ScreeningUncertain, false); Set(PendingScreenRequest, Blank());
                    Set(PilotStatus, "Verified saved request " & Text(saved.ID) & ". Reopen screening to start another check."))), {denied})))"""


def toggle(title, variable, y):
    ctl = button(
        title, y, f"Set({variable}, !{variable})", active=variable, enabled=EDITABLE
    )
    ctl[1]["Text"] = f'If({variable}, "Yes   ", "No   ") & {quoted(title)}'
    return ctl


def screens(connected, evidence_view):
    start = header(
        "Screening request",
        "Start a check or record the review against the case’s current evidence edition.",
    )
    for i, kind in enumerate(("ahpra", "google")):
        for j, action in enumerate(("start", "review")):
            start["Choose" + kind.title() + action.title()] = button(
                f"{action.title()} {kind.title()} check",
                147 + (i * 2 + j) * 55,
                select_action(kind, action),
                active=f'ScreeningAction = "onboarding-{kind}-{action}"',
                visible="!ScreeningUncertain",
                enabled=EDITABLE,
            )
    start.update(
        field(
            "UnconfirmedRequestId",
            "Unconfirmed request · saved item ID",
            "Read the ID from your case request list",
            146,
            limit=10,
            visible="ScreeningUncertain",
        )
    )
    start["VerifySubmitted"] = button(
        "Verify saved request",
        232,
        reconcile_request(connected),
        visible="ScreeningUncertain",
    )
    start["RecoveryCase"] = label(
        '"Pending request  " & PendingScreenRequest.Title & "  •  " & PendingScreenRequest.ActionCode',
        291,
        visible="ScreeningUncertain",
        height=62,
    )
    start["ScreeningCase"] = label(
        'WorkforceCase.CaseReference & "  •  Role " & WorkforceCase.OnboardingRoleRef',
        382,
    )
    start["SaveStart"] = button(
        "Save start request",
        439,
        save(connected, start=True),
        enabled=EDITABLE + ' && EndsWith(Coalesce(ScreeningAction, ""), "-start")',
    )
    start["Status"] = status(496)
    start["ScreenBack"] = button("Back to case", 606, go("CaseDetails"))

    pdfs = header(
        "Review evidence",
        "Use the item ID and saved version shown in the restricted evidence library for each PDF.",
    )
    pdfs.update(
        field(
            "CaptureReference",
            "Capture reference",
            "Example: CAP-003",
            127,
            width=HALF,
            limit=48,
        )
    )
    if evidence_view:
        pdfs["OpenReviewEvidence"] = button(
            "Open evidence library",
            156,
            f"Launch({quoted(evidence_view)})",
            x=RIGHT,
            width=HALF,
        )
    else:
        pdfs["OfflineLibrary"] = label(
            quoted("Fictional exercise • use the saved PDF references"),
            149,
            height=50,
            x=RIGHT,
            width=HALF,
        )
    for page in range(1, 6):
        y = 211 + (page - 1) * 81
        visible = "true" if page == 1 else GOOGLE
        pdfs.update(
            field(
                f"Pdf{page}Id",
                f"Page {page} · SharePoint item ID",
                "e.g. 21",
                y,
                width=HALF,
                visible=visible,
                limit=10,
            )
        )
        pdfs.update(
            field(
                f"Pdf{page}Version",
                f"Page {page} · saved version",
                "e.g. 1.0",
                y,
                x=RIGHT,
                width=HALF,
                visible=visible,
                limit=19,
            )
        )
    pdfs["Status"] = status(612)
    pdfs["EvidenceBack"] = button(
        "Back to check", 681, go("ScreeningEntry"), width=HALF
    )
    pdfs["EvidenceNext"] = button(
        "Continue to review",
        681,
        prepare_evidence(),
        x=RIGHT,
        width=HALF,
        enabled=EDITABLE,
    )

    ahpra = header(
        "Ahpra register review",
        "Choose Yes for each fact confirmed from the saved register evidence. Record any discrepancy in your finding.",
    )
    for i, (key, title) in enumerate(AHPRA):
        ahpra["Confirm" + key.title()] = toggle(title, flag(key), 140 + i * 58)
    ahpra["AhpraHint"] = label(
        quoted("A verified outcome needs one reviewed PDF and six confirmations."),
        500,
        height=45,
    )
    ahpra["AhpraBack"] = button("Back to PDFs", 603, go("ReviewEvidence"), width=HALF)
    ahpra["AhpraNext"] = button(
        "Continue to finding",
        603,
        'Set(PilotStatus, ""); ' + go("ReviewFinding"),
        x=RIGHT,
        width=HALF,
    )

    google = header(
        "Google results capture",
        "Record the search as performed and how it ended. Use the finding screen to refer a concern or record an incomplete check.",
    )
    google.update(
        field("SearchQuery", "Query used", "Exact search terms", 124, limit=300)
    )
    google.update(
        field(
            "SearchLocale", "Search locale", "e.g. Australia · English", 204, limit=80
        )
    )
    for i, (key, name) in enumerate(
        (
            ("five-pages", "Five pages captured"),
            ("natural-end", "Results ended before five pages"),
            ("blocked-or-partial", "Blocked or partial capture"),
        )
    ):
        google["HowEnded" + str(i)] = button(
            name,
            289 + i * 49,
            f'Set(CaptureState, "{key}")',
            active=f'CaptureState = "{key}"',
        )
    google.update(
        field(
            "Shortfall",
            "Reason for short or obstructed capture",
            "Required for a short or partial search",
            439,
            multiline=True,
            limit=1000,
        )
    )
    google["Status"] = status(556)
    google["GoogleBack"] = button("Back to PDFs", 659, go("ReviewEvidence"), width=HALF)
    google["GoogleNext"] = button(
        "Continue to finding", 659, google_next(), x=RIGHT, width=HALF
    )

    finding = header(
        "Review finding",
        "Select the finding and record your reason. The service checks the saved versions and your reviewer grant.",
    )
    finding["ReviewContext"] = label(
        'WorkforceCase.CaseReference & "  •  " & ScreeningKind & "  •  Evidence edition " & Text(ScreeningEdition)',
        124,
    )
    for kind, choices in OUTCOMES.items():
        for i, (key, name) in enumerate(choices):
            finding["Outcome" + kind.title() + str(i)] = button(
                name,
                167 + i * 52,
                f'Set(ReviewOutcome, "{key}")',
                visible=f'ScreeningKind = "{kind}"',
                active=f'ReviewOutcome = "{key}"',
                enabled=EDITABLE,
            )
    finding["AllReviewed"] = toggle(
        "I reviewed every saved page", "ReviewAllPages", 330
    )
    finding.update(
        field(
            "ReviewReason",
            "Reason and relevant findings",
            "Explain the finding for this role.",
            389,
            multiline=True,
            limit=1000,
        )
    )
    finding["ReviewTimestamp"] = label(
        quoted("The request records the review time in UTC when saved."), 505
    )
    finding["SaveReview"] = button(
        "Save review request", 550, save(connected, start=False), enabled=EDITABLE
    )
    finding["Status"] = status(603)
    finding["FindingBack"] = button(
        "Back to review",
        683,
        f"If({GOOGLE}, {go('GoogleCapture')}, {go('AhpraReview')})",
        width=HALF,
    )
    finding["FindingCase"] = button(
        "Back to case", 683, go("CaseDetails"), x=RIGHT, width=HALF
    )
    return {
        "ScreeningEntry": start,
        "ReviewEvidence": pdfs,
        "AhpraReview": ahpra,
        "GoogleCapture": google,
        "ReviewFinding": finding,
    }
