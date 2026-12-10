"""Screens for the local staff Canvas candidate."""

from . import case_views, screening_form
from .forms import (
    HALF,
    button,
    field,
    header,
    input_value,
    intake_screen,
    label,
    matches,
    quoted,
    staff_screens,
    status,
)

READ_SOURCES = {
    "Applications": (
        "PilotCases",
        {
            *case_views.ASSIGNMENT_COLUMNS,
            *case_views.SYSTEM_CASE_COLUMNS,
            "CaseReference",
            "RecordState",
            "Service",
            "Term",
            "WorkerNextStep",
            "OnboardingRoleRef",
            "OnboardingClaimsEdition",
            "OnboardingAhpraEdition",
            "OnboardingGoogleEdition",
        },
    ),
    "CanvasIntakeReceipts": (
        "PilotIntakeReceipts",
        {"IntakeKey", "RequestId", "CaseReference", "ApplicationId"},
    ),
    "Reviews": (
        "PilotReviews",
        {"CaseReference", "WorkState", "NextStep", "OwnerRole", "IntakeKey", "WorkType"},
    ),
    "ScreeningReceipts": ("PilotScreeningReceipts", {"IntakeKey", "Outcome"}),
}
CASE_PATTERN = "[A-Z][A-Za-z0-9-]{1,119}"
DRAFT_PATTERN = "canvas/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
EXAMPLE_KEY = "canvas/57cfac3b-18c7-4cba-82b8-bfb995f8f575"
EXAMPLE_CASE = "JMO-CANVAS-57cfac3b-18c7-4cba-82b8-bfb995f8f575"


def source(connected, name):
    return ("Pilot" if connected else "Fictional") + name


def navigate(screen):
    return f"Navigate({screen}, ScreenTransition.None)"


def read_case(connected, reference, application_id=None):
    cases = source(connected, "Cases")
    screening = source(connected, "ScreeningReceipts")
    failed = 'Set(WorkforceCase, Blank()); Set(PilotStatus, "The case or its receipts could not be verified.")'
    refresh = f"Refresh({cases}), {failed}, Refresh({screening}), {failed}, " if connected else ""
    scope = f"lookupCase: {reference}"
    predicate = "CaseReference = lookupCase"
    if application_id:
        scope += f", lookupId: {application_id}"
        predicate += " && ID = lookupId"

    def review(kind, edition):
        return (
            f"If(IsBlank(WorkforceCase.OnboardingRoleRef) || IsBlank(WorkforceCase.{edition}), Blank(), "
            f'With({{receiptKey: "onboarding/" & Text(WorkforceCase.ID, "0", "en-US") & "/" & '
            f'Lower(WorkforceCase.OnboardingRoleRef) & "/" & Text(WorkforceCase.OnboardingClaimsEdition, "0", "en-US") & '
            f'"/{kind}/" & Text(WorkforceCase.{edition}, "0", "en-US") & "/review"}}, '
            f"LookUp({screening}, IntakeKey = receiptKey, Outcome)))"
        )

    return f"""With({{{scope}}},
    If(!{matches("lookupCase", CASE_PATTERN)}, Set(PilotStatus, "Enter a case reference."),
        Set(WorkforceCase, Blank()); Set(WorkforceAhpra, Blank()); Set(WorkforceGoogle, Blank());
        IfError({refresh}Set(WorkforceCase, LookUp({cases}, {predicate})), {failed},
            If(IsBlank(WorkforceCase.ID), Set(PilotStatus, "Case unavailable in your access scope."),
                IfError(Set(WorkforceAhpra, {review("ahpra", "OnboardingAhpraEdition")}), {failed},
                    Set(WorkforceGoogle, {review("google", "OnboardingGoogleEdition")}), {failed},
                    Set(PilotStatus, ""); {navigate("CaseDetails")})))))"""


def intake_receipt_matches(cases):
    return (
        "receipt.RequestId = requestId && receipt.ApplicationId > 0 && "
        "receipt.CaseReference = expectedReference && "
        f"LookUp({cases}, ID = receipt.ApplicationId && CaseReference = expectedReference, ID) = receipt.ApplicationId"
    )


def check_receipt(connected):
    staging, receipts, cases = (
        source(connected, dataset) for dataset in ("Intakes", "IntakeReceipts", "Cases")
    )
    failed = 'Set(PilotStatus, "The application receipt could not be verified.")'
    refresh = "".join(f"Refresh({table}), {failed}, " for table in (staging, receipts, cases)) if connected else ""
    return f"""With({{lookupKey: {input_value("SavedDraftKey")}}},
    Set(VerifiedIntakeReceipt, Blank());
    If(!{matches("lookupKey", DRAFT_PATTERN)}, Set(PilotStatus, "Enter the saved intake key."),
        IfError({refresh}With({{requestId: LookUp({staging}, IntakeKey = lookupKey, ID)}},
            If(IsBlank(requestId), Set(PilotStatus, "Intake receipt unavailable in your access scope."),
                With({{receipt: LookUp({receipts}, IntakeKey = lookupKey),
                       expectedReference: "JMO-CANVAS-" & Right(lookupKey, 36)}},
                    If(IsBlank(receipt.ID),
                        Set(PilotStatus, "Intake is saved. Application receipt is pending. Workforce can review a hold."),
                        {intake_receipt_matches(cases)},
                        Set(VerifiedIntakeReceipt, receipt);
                        Set(PilotStatus, "Verified application " & receipt.CaseReference & "."),
                        Set(PilotStatus, "Intake is saved. Workforce needs to reconcile the application receipt."))))),
            {failed})))"""


def screens(connected, assigned_view="", evidence_view=""):
    home = header(
        "My work", "Open your assigned cases, find an application or check a saved intake."
    )
    home["MyAssignedCases"] = button("My assigned cases", 138, case_views.open_list(connected, True))
    home.update(
        field(
            "WorkReference",
            "Case reference",
            "Enter the application reference",
            196,
            limit=120,
        )
    )
    home["OpenCase"] = button(
        "Open case", 284, read_case(connected, input_value("WorkReference"))
    )
    home["NewApplication"] = button(
        "New application", 345, 'Set(PilotStatus, ""); ' + navigate("Intake")
    )
    home["FindReceipt"] = button(
        "Find a saved intake",
        403,
        'Set(VerifiedIntakeReceipt, Blank()); Set(PilotStatus, ""); '
        + navigate("IntakeReadback"),
    )
    if assigned_view:
        home["AssignedSelectionSheets"] = button(
            "My outstanding selection sheets", 461, f"Launch({quoted(assigned_view)})"
        )
    else:
        home["SelectionSheetsHelp"] = label(
            quoted("The assigned selection-sheet view is set by the site custodian."),
            466,
        )
    home["Status"] = status(534)

    intake = intake_screen(connected)["Intake"]
    intake["Receipt"] = label(
        'If(IsBlank(IntakeReceipt), PilotStatus, PilotStatus & " Key " & IntakeKey)',
        645,
        height=60,
    )
    intake["MyWork"] = button("Back to My work", 709, navigate("MyWork"))
    readback = header(
        "Intake and application receipts",
        "A saved intake is confirmed as a case after reconciliation.",
    )
    readback.update(
        field(
            "SavedDraftKey",
            "Saved intake key",
            "canvas/…",
            154,
            default='Coalesce(IntakeKey, "")',
            limit=43,
        )
    )
    readback["CheckReceipt"] = button(
        "Check application receipt", 248, check_receipt(connected)
    )
    receipt_ready = (
        "!IsBlank(VerifiedIntakeReceipt.ID) && "
        f"VerifiedIntakeReceipt.IntakeKey = {input_value('SavedDraftKey')}"
    )
    open_case = read_case(
        connected, "VerifiedIntakeReceipt.CaseReference", "VerifiedIntakeReceipt.ApplicationId"
    )
    readback["OpenAccepted"] = button(
        "Open verified case",
        312,
        f'If({receipt_ready}, {open_case}, Set(PilotStatus, "Check this saved intake key before opening a case."))',
        enabled=receipt_ready,
    )
    readback["Status"] = status(377)
    readback["MyWork"] = button("Back to My work", 455, navigate("MyWork"))

    case = header(
        "Case details", "Read current evidence and open a permitted case action."
    )
    details = (
        'WorkforceCase.CaseReference & " · " & WorkforceCase.RecordState',
        '"Service " & WorkforceCase.Service & " · Term " & WorkforceCase.Term',
        'Coalesce(WorkforceCase.WorkerNextStep, "Check the assigned worklist.")',
        '"Ahpra  " & Coalesce(WorkforceAhpra, "Current review pending")',
        '"Google  " & Coalesce(WorkforceGoogle, "Current review pending")',
        '"Assigned officer  " & Coalesce(WorkforceCase.AssignedOfficerEmail, "Unassigned")',
    )
    for index, text in enumerate(details):
        case[f"Detail{index}"] = label(text, 124 + index * 44, height=42)
    case["CaseRequest"] = button("Open a case action", 411, "Reset(CaseReference); " + navigate("RequestType"),
        width=HALF, enabled='WorkforceCase.RecordState = "Open"')
    case["ScreeningRequest"] = button("Open a screening request", 411,
        'Set(ScreeningAction, Blank()); Set(ScreeningReceipt, Blank()); '
        'Set(PilotStatus, If(ScreeningUncertain, "Verify the previous saved request before continuing.", "")); ' + navigate("ScreeningEntry"), x=case_views.RIGHT, width=HALF,
        enabled='WorkforceCase.RecordState = "Open"')
    case["AllExceptions"] = button("Open exceptions", 467, case_views.open_list(connected, False), width=HALF)
    case["RefreshCase"] = button("Refresh case and receipts", 467, read_case(connected, "WorkforceCase.CaseReference", "WorkforceCase.ID"),
                                 x=case_views.RIGHT, width=HALF)
    if evidence_view:
        case["EvidenceLibrary"] = button("Open restricted evidence library", 523, f"Launch({quoted(evidence_view)})")
    case["Status"] = status(580)
    case["MyWork"] = button("Back to My work", 661, navigate("MyWork"))
    legacy = staff_screens(connected, workforce=True)
    legacy["RequestType"]["MyWork"] = button("Back to My work", 571, navigate("MyWork"))
    return {
        "MyWork": home,
        "Intake": intake,
        "IntakeReadback": readback,
        "CaseDetails": case,
        **case_views.lists(connected, read_case),
        **screening_form.screens(connected, evidence_view),
        **legacy,
    }


def sample_state():
    """Seed fixed fictional receipts for the unbound app's readback exercise."""
    return f'''Clear(FictionalRequests);
        ClearCollect(FictionalIntakes, {{ID: 1, Title: "{EXAMPLE_KEY}", IntakeKey: "{EXAMPLE_KEY}",
            Contact: "applicant@example.invalid", Service: "river", Term: "term-1", Supervision: "requested"}});
        ClearCollect(FictionalIntakeReceipts, {{ID: 1, IntakeKey: "{EXAMPLE_KEY}", RequestId: 1, ApplicationId: 2,
            CaseReference: "{EXAMPLE_CASE}"}});
        ClearCollect(FictionalCases, {{ID: 2, CaseReference: "{EXAMPLE_CASE}", RecordState: "Open",
            AssignedOfficerEmail: "{case_views.STAFF_ACTOR}", WorkPriority: "Routine", WorkDueDate: Date(2026,12,7),
            Created: DateAdd(Date(2026,11,29), 8, TimeUnit.Hours),
            Service: "river", Term: "term-1", WorkerNextStep: "Review the outstanding screening evidence.",
            OnboardingRoleRef: "fictional-role", OnboardingClaimsEdition: 1, OnboardingAhpraEdition: 1,
            OnboardingGoogleEdition: 1}},
            {{ID: 4, CaseReference: "JMO-FICT-1004", RecordState: "Open", Service: "coast", Term: "term-2",
            AssignedOfficerEmail: "{case_views.STAFF_ACTOR}", WorkPriority: "High", WorkDueDate: Date(2026,12,3),
            Created: DateAdd(Date(2026,12,1), 7, TimeUnit.Hours),
            WorkerNextStep: "Confirm supervised capacity.", OnboardingRoleRef: "fictional-role", OnboardingClaimsEdition: 1,
            OnboardingAhpraEdition: 2, OnboardingGoogleEdition: 1}},
            {{ID: 5, CaseReference: "JMO-FICT-1005", RecordState: "Open", Service: "river",
            AssignedOfficerEmail: "other@example.invalid", WorkerNextStep: "Review the application."}});
        ClearCollect(FictionalScreeningReceipts, {{IntakeKey: "onboarding/2/fictional-role/1/ahpra/1/review",
            Outcome: "verified-for-role"}});
        ClearCollect(FictionalReviews, {{ID: 3, CaseReference: "{EXAMPLE_CASE}", WorkState: "open",
            IntakeKey: "review/fictional-google", WorkType: "screening", OwnerRole: "Workforce", NextStep: "Review the Google capture."}},
            {{ID: 6, CaseReference: "{EXAMPLE_CASE}", IntakeKey: "review/fictional-capacity", WorkType: "capacity",
             WorkState: "open", OwnerRole: "Supervisor", NextStep: "Confirm term capacity."}},
            {{ID: 7, CaseReference: "{EXAMPLE_CASE}", IntakeKey: "review/fictional-closed", WorkType: "capacity",
             WorkState: "closed", OwnerRole: "Workforce", NextStep: "Resolved."}});'''
