"""SharePoint-created, repeat-safe staff intake candidate."""

from clinician_onboarding import validation
from clinician_onboarding.flow import (
    parse_connector_json,
    parse_connector_text,
    protected,
)
from intake.casework import EMAIL, REVIEW_OWNER, reject_unless
from intake.contracts import ANSWERS, REVISION, WORKER_NEXT, record
from intake.flows import (
    api,
    append,
    branch,
    compose,
    first_row,
    step,
    stop,
    unique_write,
)
from workflow_support import identifier

BINDING = "CanvasStaffIntake"
PARAMETER = f"{BINDING} (jmow_{BINDING})"
TITLE = "JMO staff Canvas intake"
FLOW_ID = identifier("JMORecruitmentBootstrap", "canvas-staff-intake")
RESOURCES = ("staging", "applications", "receipts", "reviews")
RECEIPT_COLUMNS = {
    "SourceSnapshot": "Note",
    "RequestId": "Number",
    "ApplicationId": "Number",
    "CaseReference": "Text",
}
RECEIPT_SNAPSHOT_OPTIONS = {"ReadOnlyField": False, "RichText": False, "AppendOnly": False}
PROFILE = record(
    site={"type": "string"},
    source={"type": "string"},
    mapEdition=REVISION,
    uniqueKeysVerified={"type": "boolean", "enum": [True]},
    submitters={"type": "array", "minItems": 1, "maxItems": 30, "items": EMAIL},
    **{resource: {"type": "string"} for resource in RESOURCES},
)
REQUEST = "body('Read_staging')"
ACTOR = "body('Actor')?['value']"
DRAFT = "body('Draft_key')?['value']"
CASE_REFERENCE = "outputs('Case_reference')"
REQUEST_ID = "body('Request_id')"
SNAPSHOT = "@string(outputs('Original_submission'))"


def params(resource, profile="body('Binding')"):
    return {"dataset": f"@{profile}?['site']", "table": f"@{profile}?['{resource}']"}


def write(*args, **kwargs):
    return unique_write(*args, **kwargs, parameters=params, item_body=True)


def author(row, field):
    return f"toLower(coalesce({row}?['{field}']?['Email'],''))"


def receipt_actions(case):
    result = {
        "applicationId": f"@{case}?['ID']",
        "caseReference": f"@{CASE_REFERENCE}",
        "requestId": f"@{REQUEST_ID}",
    }
    saved = first_row("outputs('Rows_intake_receipt')")
    accepted = {
        "Receipt_reference": compose(result),
        **write(
            "intake_receipt",
            "receipts",
            "@" + DRAFT,
            "@string(outputs('Receipt_reference'))",
            {
                "ApplicationId": result["applicationId"],
                "CaseReference": result["caseReference"],
                "RequestId": result["requestId"],
            },
            {"Accepted": append("Results", {**result, "disposition": "accepted"})},
            after="Receipt_reference",
            json_snapshot=True,
            checks=(
                f"equals({saved}?['RequestId'],{REQUEST_ID})",
                f"equals({saved}?['CaseReference'],{CASE_REFERENCE})",
            ),
        ),
    }
    return {
        "Application_is_open": branch(
            f"equals({case}?['RecordState'],'Open')",
            accepted,
            {"Closed": append("Results", {**result, "disposition": "closed"})},
        )
    }


def discrepancy(case):
    key = f"@concat('canvas-intake-review/',skip({DRAFT},7))"
    # A corrupted case reference needs recovery, not a review against a different case.
    return {
        "Check_existing_reference": reject_unless(
            f"equals({case}?['CaseReference'],{CASE_REFERENCE})",
            "ConflictingCanvasCaseReference",
            None,
        ),
        **write(
            "changed_submission",
            "reviews",
            key,
            "Canvas source submission differs",
            {
                "ApplicationId": f"@{case}?['ID']",
                "CaseReference": f"@{CASE_REFERENCE}",
                "WorkState": "open",
                "WorkType": "canvas-intake-discrepancy",
                "OwnerRole": REVIEW_OWNER,
                "NextStep": "Reconcile the Canvas intake with the original source and existing case.",
            },
            {
                "Held": append(
                    "Results",
                    {
                        "disposition": "held",
                        "reviewId": "@first(outputs('Rows_changed_submission'))?['ID']",
                    },
                )
            },
            after="Check_existing_reference",
        ),
    }


def intake():
    profile = f"json(parameters('{PARAMETER}'))"
    trigger = api("GetOnNewItems", params("staging", profile))
    trigger.pop("runAfter")
    trigger.update(
        recurrence={"frequency": "Minute", "interval": 1},
        splitOn="@triggerOutputs()?['body/value']",
        runtimeConfiguration={"secureData": {"properties": ["outputs"]}},
    )
    lists = [f"body('Binding')?['{resource}']" for resource in RESOURCES]
    valid_bindings = validation.all_of(
        validation.site("body('Binding')?['site']"),
        validation.token("body('Binding')?['source']"),
        *(validation.guid(resource) for resource in lists),
        f"equals(length(union(createArray({','.join(lists)}),json('[]'))),{len(lists)})",
    )
    definitions = {
        key: f"@{REQUEST}?['{field}']"
        for key, field in (
            ("contact", "Contact"),
            ("service", "Service"),
            ("term", "Term"),
            ("supervision", "Supervision"),
        )
    }
    observed = "body('Answers')"
    actions = {
        "Binding": protected(parse_connector_json("@" + profile, PROFILE)),
        "Verified_binding": reject_unless(
            valid_bindings, "InvalidCanvasIntakeBinding", "Binding"
        ),
        "Request_id": parse_connector_json(
            "@triggerBody()?['ID']", REVISION, "Verified_binding"
        ),
        "Read_staging": protected(
            api("GetItem", {**params("staging"), "id": f"@{REQUEST_ID}"}, "Request_id")
        ),
        "Actor": parse_connector_text(
            "@" + author(REQUEST, "Author"), EMAIL, "Read_staging"
        ),
        "Draft_key": parse_connector_text(
            f"@{REQUEST}?['IntakeKey']", {"type": "string"}, "Actor"
        ),
        "Verified_source": reject_unless(
            validation.all_of(
                validation.email(ACTOR),
                f"contains(body('Binding')?['submitters'],{ACTOR})",
                f"equals({REQUEST}?['ID'],{REQUEST_ID})",
                f"equals({author(REQUEST, 'Editor')},{ACTOR})",
                f"equals({author('triggerBody()', 'Author')},{ACTOR})",
                f"startsWith({DRAFT},'canvas/')",
                validation.guid(f"skip({DRAFT},7)"),
                f"equals({DRAFT},triggerBody()?['IntakeKey'])",
                f"equals({REQUEST}?['Title'],{DRAFT})",
                f"equals({REQUEST}?['{{VersionNumber}}'],'1.0')",
                "equals(triggerBody()?['{VersionNumber}'],'1.0')",
            ),
            "UnverifiedCanvasStagingRow",
            "Draft_key",
        ),
        "Answers": protected(
            parse_connector_json(definitions, ANSWERS, "Verified_source")
        ),
        "Verified_answers": reject_unless(
            validation.all_of(
                validation.email(f"{observed}?['contact']"),
                validation.token(f"{observed}?['service']"),
                validation.token(f"{observed}?['term']"),
                *(
                    f"equals({REQUEST}?['{name}'],triggerBody()?['{name}'])"
                    for name in ("Contact", "Service", "Term", "Supervision")
                ),
            ),
            "InvalidCanvasAnswers",
            "Answers",
        ),
        "Original_submission": protected(
            compose(
                {
                    "source": "@body('Binding')?['source']",
                    "mapEdition": "@body('Binding')?['mapEdition']",
                    "actor": "@" + ACTOR,
                    "answers": "@" + observed,
                },
                "Verified_answers",
            )
        ),
        "Init_issues": step(
            "InitializeVariable",
            "Original_submission",
            inputs={"variables": [{"name": "Issues", "type": "array", "value": []}]},
        ),
        "Init_results": step(
            "InitializeVariable",
            "Init_issues",
            inputs={"variables": [{"name": "Results", "type": "array", "value": []}]},
        ),
        "Init_readback": step(
            "InitializeVariable",
            "Init_results",
            inputs={
                "variables": [
                    {
                        "name": "Readback",
                        "type": "object",
                        "value": {"rows": [], "failed": False},
                    }
                ]
            },
        ),
        "Case_reference": compose(
            f"@concat('JMO-CANVAS-',skip({DRAFT},7))", "Init_readback"
        ),
    }
    stored = first_row("outputs('Rows_application')")
    actions.update(
        write(
            "application",
            "applications",
            "@" + DRAFT,
            SNAPSHOT,
            {
                "RecordState": "Open",
                "CaseReference": "@" + CASE_REFERENCE,
                "Service": f"@{observed}?['service']",
                "Term": f"@{observed}?['term']",
                "WorkerNextStep": WORKER_NEXT,
            },
            receipt_actions(stored),
            discrepancy(stored),
            after="Case_reference",
            json_snapshot=True,
            checks=(f"equals({stored}?['CaseReference'],{CASE_REFERENCE})",),
        )
    )
    actions["Queue_unconfirmed_intake"] = branch(
        "not(empty(variables('Issues')))",
        write(
            "recovery",
            "reviews",
            f"@concat('canvas-intake-recovery/',skip({DRAFT},7))",
            "Canvas intake or receipt needs readback",
            {
                "CaseReference": "@" + CASE_REFERENCE,
                "WorkState": "open",
                "WorkType": "canvas-intake-recovery",
                "OwnerRole": REVIEW_OWNER,
                "NextStep": "Read the exact staging key and case before replaying the same submission.",
            },
            {},
        ),
        after="Resolve_application",
    )
    actions["Finish"] = branch(
        "and(empty(variables('Issues')),not(empty(variables('Results'))))",
        {"Verified_outcome": compose("@variables('Results')")},
        {"Needs_recovery": stop("CanvasIntakeUnresolved")},
        "Queue_unconfirmed_intake",
    )
    protect_intake_data(actions)
    return trigger, actions, [BINDING]


def protect_intake_data(actions):
    """Keep intake answers and connector rows out of run-history details."""
    for action in actions.values():
        if action["type"] in {
            "OpenApiConnection",
            "Compose",
            "ParseJson",
            "SetVariable",
            "AppendToArrayVariable",
        }:
            protected(action)
        if "actions" in action:
            protect_intake_data(action["actions"])
        if "else" in action:
            protect_intake_data(action["else"]["actions"])
