"""In-app staff worklists. Keep SharePoint rows on the delegated gallery source."""

from .forms import (
    HALF,
    LEFT,
    WIDTH,
    button,
    field,
    header,
    input_value,
    label,
    quoted,
    status,
)

RIGHT = f"{LEFT} + {HALF} + 16"
ASSIGNMENT_COLUMNS = {
    "AssignedOfficerEmail": "Text",
    "WorkDueDate": "DateTime",
    "WorkPriority": "Text",
}
SYSTEM_CASE_COLUMNS = {"Created": "DateTime"}
INDEXED = {
    "Applications": {"CaseReference", "Service", "AssignedOfficerEmail"},
    "Reviews": {"CaseReference"},
}
STAFF_ACTOR = "workforce@example.invalid"


def data(connected, name):
    return ("Pilot" if connected else "Fictional") + name


def go(name):
    return f"Navigate({name}, ScreenTransition.None)"


def queue_query(cases, *, probe=False):
    # A single table expression lets a connected gallery request the next page.
    # The optional-filter flags are app scalars, never functions over a list column.
    predicate = (
        'QueueActorAvailable && AssignedOfficerEmail = QueueActor && RecordState = "Open" '
        "&& (QueueAllServices || Service = QueueService) "
        "&& (QueueAllPrefixes || StartsWith(CaseReference, QueuePrefix))"
    )
    if probe:
        return f"LookUp({cases}, {predicate}, ID)"
    return f'SortByColumns(Filter({cases}, {predicate}), "CaseReference", SortOrder.Ascending)'


def refresh_queue_actor(connected):
    actor = 'IfError(Lower(TrimEnds(User().Email)), "")' if connected else quoted(STAFF_ACTOR)
    return f"Set(QueueActor, {actor}); Set(QueueActorAvailable, !IsBlank(QueueActor)); "


def prepare_list(connected, queue):
    dataset = data(connected, "Cases" if queue else "Reviews")
    failed = 'Set(ListRead, "failed")'
    guard = "!IsBlank(QueueActor)" if queue else "!IsBlank(WorkforceCase.ID)"
    probe = (
        queue_query(dataset, probe=True)
        if queue
        else (
            f'LookUp({dataset}, WorkforceCase.ID > 0 && CaseReference = WorkforceCase.CaseReference && WorkState = "open", ID)'
        )
    )
    refresh = f"Refresh({dataset}), {failed}, " if connected else ""
    return (
        (refresh_queue_actor(connected) if queue else "")
        + f'If({guard}, Set(ListRead, "loading"); IfError({refresh}'
        f'Set(ListRead, If(IsBlank({probe}), "empty", "ready")), {failed}), Set(ListRead, "unavailable"))'
    )


def open_list(connected, queue):
    reset = (
        'Set(QueuePrefix, ""); Set(QueueService, ""); Set(QueueAllPrefixes, true); Set(QueueAllServices, true); Reset(QueueRefInput); Reset(QueueServiceInput); '
        if queue
        else ""
    )
    return (
        'Set(PilotStatus, ""); Set(ListRead, "loading"); '
        + reset
        + go("AssignedCases" if queue else "CaseExceptions")
        + "; "
        + prepare_list(connected, queue)
    )


def gallery(name, rows, summary, action, *, y, height, row_height, caption):
    summary_ctl = label(
        summary,
        4,
        height=row_height - 8,
        size=13,
        x="8",
        width="Max(1, Parent.TemplateWidth - 114)",
    )
    summary_ctl[1].update(VerticalAlign="VerticalAlign.Top", Overflow="Overflow.Scroll")
    open_ctl = button(
        caption,
        "(Parent.TemplateHeight - 44) / 2",
        action,
        x="Parent.TemplateWidth - 100",
        width="94",
    )
    open_ctl[1]["AccessibleLabel"] = quoted(caption + " ") + " & (" + summary + ")"
    return (
        "gallery.galleryVertical",
        {
            "X": LEFT,
            "Y": str(y),
            "Width": WIDTH,
            "Height": str(height),
            "Items": rows,
            "AccessibleLabel": quoted(
                "Assigned applications"
                if name == "AssignedGallery"
                else "Open case exceptions"
            ),
            "ItemAccessibleLabel": summary,
            "TabIndex": "0",
            "Layout": "Layout.Vertical",
            "TemplateSize": str(row_height),
            "TemplatePadding": "2",
            "ShowScrollbar": "true",
            "Visible": 'ListRead = "ready"',
        },
        {name + "Row": summary_ctl, name + "Open": open_ctl},
    )


def state_text(noun):
    return (
        'Switch(ListRead, "failed", "Could not read this list. Check access and refresh.", '
        '"unavailable", "The signed-in identity or selected case is unavailable.", '
        f'"empty", "No accessible {noun} match.", "loading", "Reading records…", "")'
    )


def lists(connected, read_case):
    queue = header(
        "Assigned cases",
        "Open applications assigned to your signed-in account. Search by case prefix or exact service.",
    )
    queue.update(
        field(
            "QueueRefInput",
            "Case reference starts with",
            "JMO-",
            127,
            width=HALF,
            limit=120,
        )
    )
    queue.update(
        field(
            "QueueServiceInput",
            "Service (optional)",
            "Exact service",
            127,
            x=RIGHT,
            width=HALF,
        )
    )
    queue["ApplyFilters"] = button(
        "Apply filters / refresh",
        211,
        f"Set(QueuePrefix, {input_value('QueueRefInput')}); Set(QueueService, {input_value('QueueServiceInput')}); "
        + "Set(QueueAllPrefixes, IsBlank(QueuePrefix)); Set(QueueAllServices, IsBlank(QueueService)); "
        + prepare_list(connected, True),
    )
    queue["QueueRead"] = label(state_text("assigned cases"), 264, height=41)
    age = (
        'With({asAt: Now()}, If(IsBlank(ThisItem.Created) || ThisItem.Created > asAt, "Age unavailable", '
        'With({daysOpen: RoundDown(DateDiff(ThisItem.Created, asAt, TimeUnit.Milliseconds) / 86400000, 0)}, '
        '"Age " & Text(daysOpen, "0") & If(daysOpen = 1, " day", " days"))))'
    )
    summary = (
        'ThisItem.CaseReference & " • " & ThisItem.Service & Char(10) & '
        'Coalesce(ThisItem.WorkPriority, "Priority unset") & " • " & '
        'If(IsBlank(ThisItem.WorkDueDate), "No due date", Text(ThisItem.WorkDueDate, "dd mmm yyyy")) & '
        f'" • " & {age} & Char(10) & Coalesce(ThisItem.WorkerNextStep, "Next step pending")'
    )
    queue["AssignedGallery"] = gallery(
        "AssignedGallery",
        queue_query(data(connected, "Cases")),
        summary,
        read_case(connected, "ThisItem.CaseReference", "ThisItem.ID"),
        y=308,
        height=291,
        row_height=84,
        caption="Open case",
    )
    queue["Status"] = status(600)
    queue["QueueBack"] = button("Back to My work", 672, go("MyWork"))

    exceptions = header(
        "Open exceptions",
        "Every accessible open exception for the selected application appears here.",
    )
    exceptions["ExceptionCase"] = label("WorkforceCase.CaseReference", 125, height=32)
    exceptions["RefreshExceptions"] = button(
        "Refresh exceptions", 167, prepare_list(connected, False)
    )
    exceptions["ExceptionStatus"] = label(state_text("open exceptions"), 221, height=38)
    summary = (
        'ThisItem.IntakeKey & " • " & Coalesce(ThisItem.WorkType, "Review") & Char(10) & '
        'Coalesce(ThisItem.OwnerRole, "Owner pending") & " • " & Coalesce(ThisItem.NextStep, "Review the record.")'
    )
    exceptions["ExceptionsGallery"] = gallery(
        "ExceptionsGallery",
        f'SortByColumns(Filter({data(connected, "Reviews")}, WorkforceCase.ID > 0 && CaseReference = WorkforceCase.CaseReference && WorkState = "open"), "ID", SortOrder.Ascending)',
        summary,
        "Set(SelectedException, ThisItem); " + go("ExceptionDetail"),
        y=269,
        height=365,
        row_height=92,
        caption="Details",
    )
    exceptions["ReturnCase"] = button("Back to case", 664, go("CaseDetails"))
    detail = header(
        "Exception details",
        "Review the saved owner and next step. Closure is a separate case action.",
    )
    for i, (key, title) in enumerate(
        (
            ("CaseReference", "Case"),
            ("IntakeKey", "Exception"),
            ("WorkType", "Type"),
            ("WorkState", "State"),
            ("OwnerRole", "Owner"),
            ("NextStep", "Next step"),
        )
    ):
        detail["Exception" + key] = label(
            f'{quoted(title + "  ")} & Coalesce(SelectedException.{key}, "Unspecified")',
            125 + i * 65,
            height=62,
        )
    detail["ReopenExceptionList"] = button(
        "Back to open exceptions", 603, open_list(connected, False)
    )
    return {
        "AssignedCases": queue,
        "CaseExceptions": exceptions,
        "ExceptionDetail": detail,
    }
