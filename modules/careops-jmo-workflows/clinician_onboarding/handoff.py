"""Staff requests, current-case readback and the SharePoint binding worksheet."""

import argparse
import json
import re
from pathlib import Path

from fastjsonschema import JsonSchemaException
from fastjsonschema import compile as compile_schema

from intake.casework import REQUEST as CASEWORK_REQUEST
from workflow_support import digest, save_json

from .contracts import CASE, CHECKS, GUID, PROFILE, SCHEMA, check_key, current_reviews

RESOURCE_MAP = {
    "requests": ("CaseRequests", "JMO Pilot CaseRequests"),
    "cases": ("Applications", "JMO Pilot Applications"),
    "grants": ("CaseGrants", "JMO Pilot CaseGrants"),
    "receipts": (None, "JMO Pilot Screening Receipts"),
    "reviews": ("Reviews", "JMO Pilot Reviews"),
    "library": (None, "JMO Pilot Screening Evidence"),
}
OWNERS = {
    "approveReviewerGrant": "Medical Workforce lead",
    "maintainReviewerGrant": "Clinical Hub site custodian",
    "advanceEvidenceEdition": "JMO workforce case custodian",
    "closeException": "Workforce officer with an effective case grant",
}
CHECK_TITLES = {"ahpra": "Ahpra registration", "google": "Google results"}
ACTION_INDEX = {
    f"onboarding-{kind}-{event}": (kind, event) for kind in CHECKS for event in ("start", "review")
}
VALIDATE_REQUEST = {
    action: compile_schema(shape, use_default=False)
    for action, shape in SCHEMA["requests"]["actions"].items()
}
VALIDATE_CASE = compile_schema(CASE, use_default=False)
VALIDATE_CLOSURE = compile_schema(CASEWORK_REQUEST, use_default=False)
VALIDATE_SITE = compile_schema(PROFILE["properties"]["site"], use_default=False)
VALIDATE_GUID = compile_schema(GUID, use_default=False)

ISSUE_LABELS = {
    "ScreeningCaptureIncompleteOrInvalid": "Capture incomplete or inconsistent",
    "ScreeningEvidenceInvalid": "PDF details or version changed",
    "ScreeningTaskMissingOrInvalid": "Current review task missing",
    "ScreeningProcessingUnconfirmed": "Workflow could not confirm the review",
    "ReceiptConflictOrUnconfirmed": "Review receipt differs or could not be confirmed",
    "CaseEditionChanged": "Case edition changed during review",
    "CaseEditionOrRequestTypeMismatch": "Request does not match the current case edition",
    "ReviewerFollowUpRequired": "Reviewer referred the finding",
}


class HandoffError(ValueError):
    """A request needs correction or a fresh readback."""


def edition(case, kind):
    return {
        "roleRef": case["OnboardingRoleRef"],
        "claimsEdition": case["OnboardingClaimsEdition"],
        "evidenceEdition": case[CHECKS[kind]["edition"]],
    }


def case_scope(case, kind):
    return {
        "id": case["ID"],
        "reference": case["CaseReference"],
        "service": case["Service"],
        "state": case["RecordState"],
        **edition(case, kind),
    }


def screening_request(case, action, expected, review=None):
    """Construct the exact SharePoint create fields from freshly read case data."""
    if action not in ACTION_INDEX:
        raise HandoffError("Select one of the four screening request types.")
    kind, event = ACTION_INDEX[action]
    scope = case_scope(case, kind)
    if scope != expected:
        raise HandoffError("The case or evidence edition changed. Refresh the case and review it again.")
    payload = edition(case, kind)
    if event == "review":
        payload["review"] = review
    elif review is not None:
        raise HandoffError("Open the task before submitting review details.")
    try:
        VALIDATE_CASE(scope)
        VALIDATE_REQUEST[action](payload)
    except JsonSchemaException as exc:
        field = ".".join(exc.path[1:]) or "request"
        raise HandoffError(f"Check the required value for {field}.") from exc
    return {
        "Title": scope["reference"],
        "ActionCode": action,
        "ScreeningPayload": json.dumps(payload, ensure_ascii=False, separators=(",", ":")),
    }


def snapshot(row):
    try:
        data = json.loads(row.get("SourceSnapshot", ""))
    except TypeError, ValueError:
        return {}
    return data if isinstance(data, dict) else {}


def belongs_to(case, row):
    return row.get("ApplicationId") == case["ID"] and row.get("CaseReference") == case["CaseReference"]


def screening_exception(case, row):
    return belongs_to(case, row) and any(
        row.get("WorkType") == "clinician-onboarding-" + kind for kind in CHECKS
    )


def closure_request(case, row, expected_version, reason):
    """Carry the displayed major SharePoint List version in the saved closure request."""
    if not screening_exception(case, row) or row.get("WorkState") != "open":
        raise HandoffError("Select an open screening exception for this case.")
    version = re.fullmatch(r"([1-9][0-9]{0,9})\.0", expected_version or "")
    if not version or row.get("{VersionNumber}") != expected_version:
        raise HandoffError("The exception changed. Refresh it before closing.")
    values = {
        "caseReference": case["CaseReference"],
        "action": "workforce-close",
        "reason": reason,
        "reviewKey": row.get("IntakeKey"),
        "expected": int(version[1]),
    }
    try:
        VALIDATE_CLOSURE(values)
    except JsonSchemaException as exc:
        raise HandoffError("Enter a closure reason for the exact screening exception.") from exc
    return {
        "Title": values["caseReference"],
        "ActionCode": values["action"],
        "ReviewKey": values["reviewKey"],
        "ExpectedSequence": values["expected"],
        "RequestReason": reason,
    }


def evidence_items(case, kind, files):
    context = edition(case, kind)
    return [
        file
        for file in files
        if file.get("ApplicationId") == case["ID"]
        and file.get("CheckType") == kind
        and file.get("RoleRef") == context["roleRef"]
        and file.get("ClaimsEdition") == context["claimsEdition"]
        and file.get("EvidenceEdition") == context["evidenceEdition"]
        and file.get("{IsFolder}") is False
        and str(file.get("{FilenameWithExtension}", "")).lower().endswith(".pdf")
    ]


def present_file(file):
    return {
        "id": file["ID"],
        "page": file["ResultPage"],
        "version": file["{VersionNumber}"],
        "name": file["{FilenameWithExtension}"],
        "capture": file["CaptureRef"],
    }


def evidence_matches(case, kind, receipt, files):
    data = snapshot(receipt)
    if data.get("case") != case_scope(case, kind) or data.get("check") != kind:
        return False
    review = data.get("review")
    if not isinstance(review, dict) or review.get("outcome") != receipt.get("Outcome"):
        return False
    try:
        VALIDATE_REQUEST[f"onboarding-{kind}-review"]({**edition(case, kind), "review": review})
    except JsonSchemaException:
        return False
    library = {item["ID"]: item for item in evidence_items(case, kind, files)}
    return all(
        (file := library.get(expected["itemId"])) is not None
        and file["{VersionNumber}"] == expected["version"]
        and file["ResultPage"] == expected["page"]
        and file["CaptureRef"] == review["captureRef"]
        for expected in review["files"]
    )


def workforce_view(case, receipts, exceptions, library):
    """Present the two current results and every open screening exception for the case."""
    scoped_receipts = [row for row in receipts if belongs_to(case, row)]
    open_rows = [
        row for row in exceptions if screening_exception(case, row) and row.get("WorkState") == "open"
    ]
    parsed = {row["ID"]: snapshot(row) for row in open_rows}
    view = current_reviews(case, scoped_receipts, [row for row in open_rows if parsed[row["ID"]]])
    view["case"] = {
        "id": case["ID"],
        "reference": case["CaseReference"],
        "roleRef": case["OnboardingRoleRef"],
    }
    view["exceptions"] = []
    for row in open_rows:
        kind = row["WorkType"].removeprefix("clinician-onboarding-")
        scope = parsed[row["ID"]].get("edition")
        view["exceptions"].append(
            {
                "id": row["ID"],
                "kind": kind,
                "reason": ISSUE_LABELS.get(row.get("NextStep"), "Workforce follow-up"),
                "owner": row.get("OwnerRole", OWNERS["closeException"]),
                "edition": "Current"
                if scope == edition(case, kind)
                else "Earlier"
                if scope
                else "Unconfirmed",
                "version": row.get("{VersionNumber}"),
            }
        )
    if case["RecordState"] != "Open":
        return view
    for kind, result in view["checks"].items():
        tasks = [
            row
            for row in scoped_receipts
            if row["IntakeKey"] == check_key(case, kind, "task") and row.get("EventType") == "task"
        ]
        result["title"] = CHECK_TITLES[kind]
        result["scope"] = case_scope(case, kind)
        result["taskId"] = tasks[0]["ID"] if len(tasks) == 1 else None
        result["evidenceChanged"] = False
        if result.get("receiptId") is not None:
            row = next(row for row in scoped_receipts if row["ID"] == result["receiptId"])
            data = snapshot(row)
            review = data.get("review")
            if isinstance(review, dict):
                result["reviewReceipt"] = {
                    "outcome": row.get("Outcome"),
                    "reason": review.get("reason"),
                    "checkedAt": review.get("checkedAt"),
                    "reviewer": data.get("reviewer"),
                    "files": review.get("files", []),
                }
            result["evidenceChanged"] = not evidence_matches(case, kind, row, library)
            if result["evidenceChanged"]:
                result["status"] = "Evidence changed"
        if any(item["kind"] == kind and item["edition"] == "Unconfirmed" for item in view["exceptions"]):
            result["status"] = "Follow-up required"
    if any(row["status"] in ("Evidence changed", "Follow-up required") for row in view["checks"].values()):
        view["status"] = "Follow-up required"
    return view


def evidence_advance(case, kind, expected, view):
    """Prepare a one-field update for a custodian after a current PDF version changes."""
    if kind not in CHECKS or case_scope(case, kind) != expected:
        raise HandoffError("The case edition changed. Refresh before advancing the evidence.")
    if not view["checks"].get(kind, {}).get("evidenceChanged"):
        raise HandoffError("Review the saved PDF versions before advancing the evidence edition.")
    field = CHECKS[kind]["edition"]
    if case[field] >= 2147483647:
        raise HandoffError("The evidence edition is outside the allowed range.")
    return {field: case[field] + 1}


def expected_fields(resource):
    return {
        "requests": SCHEMA["requests"]["columns"],
        "cases": SCHEMA["cases"]["columns"],
        "grants": {"IntakeKey": "Text (required, indexed, unique)", "SourceSnapshot": "Note (plain text)"},
        "receipts": SCHEMA["receipts"]["columns"],
        "reviews": {
            "IntakeKey": "Text (required, indexed, unique)",
            "SourceSnapshot": "Note (plain text)",
            "ApplicationId": "Number (integer)",
            "CaseReference": "Text (indexed)",
            "WorkType": "Text",
            "WorkState": "Text",
            "OwnerRole": "Text",
            "NextStep": "Text",
            "Resolution": "Note (plain text)",
            "ResolvedBy": "Text",
            "ResolutionAuthority": "Text",
        },
        "library": SCHEMA["library"]["columns"],
    }[resource]


def resource_map(capture):
    """Match four saved list readbacks to the exact retained site and GUIDs."""
    binding_file = capture / "workflow-binding.json"
    binding = json.loads(binding_file.read_bytes())
    site = VALIDATE_SITE(binding["site"])
    readback_file = capture / "direct-access.json"
    readback = json.loads(readback_file.read_bytes())
    if readback["site"] != site:
        raise HandoffError("The saved access readback belongs to another site.")
    mapping = {}
    for role, (name, title) in RESOURCE_MAP.items():
        fields = expected_fields(role)
        if name is None:
            mapping[role] = {
                "title": title,
                "id": None,
                "state": "Pilot resource to confirm",
                "fields": fields,
            }
            continue
        location = capture / f"list-{name}.json"
        saved = json.loads(location.read_bytes())
        meta = saved["metadata"]
        ident = VALIDATE_GUID(binding["resources"][name])
        if (
            saved["key"] != name
            or saved["site"] != site
            or meta["Id"] != ident
            or meta["Title"] != title
            or not meta["EnableVersioning"]
            or not meta["HasUniqueRoleAssignments"]
            or readback["ownerDirect"][name]["metadata"]["Id"] != ident
        ):
            raise HandoffError(f"Saved identity, versioning or access boundary differs for {name}.")
        gaps = {}
        for field, requirement in fields.items():
            observed = saved["fields"].get(field)
            if observed is None:
                gaps[field] = "Add " + requirement
            elif field != "Title" and (
                observed["TypeAsString"] != requirement.split(" ", 1)[0]
                or ("indexed" in requirement and observed.get("Indexed") is not True)
                or ("unique" in requirement and observed.get("EnforceUniqueValues") is not True)
                or ("required" in requirement and observed.get("Required") is not True)
            ):
                gaps[field] = "Verify or reconcile " + requirement
        mapping[role] = {
            "title": title,
            "id": ident,
            "state": "Candidate from saved readback",
            "savedAccess": {"readSecurity": meta["ReadSecurity"], "writeSecurity": meta["WriteSecurity"]},
            "evidence": {"location": str(location), "sha256": digest(location.read_bytes())},
            "changes": gaps,
        }
    existing = [resource["id"] for resource in mapping.values() if resource["id"]]
    if len(set(existing)) != len(existing):
        raise HandoffError("Saved SharePoint list identities must be distinct.")
    return {
        "site": site,
        "bindingEvidence": {"location": str(binding_file), "sha256": digest(binding_file.read_bytes())},
        "directReadback": {
            "location": str(readback_file),
            "sha256": digest(readback_file.read_bytes()),
            "observedAt": readback["verifiedAt"],
            "scope": "Saved site custodian control",
        },
        "resources": mapping,
        "owners": OWNERS,
        "pilotSettingsTemplate": {
            "site": site,
            **{key: value["id"] for key, value in mapping.items()},
            "uniqueKeysVerified": False,
        },
        "nativeAcceptance": "Fresh field and permission readback, two bindings and approved test identities pending",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--capture", type=Path, required=True, help="Frozen private SharePoint readback directory"
    )
    parser.add_argument("--out", type=Path, required=True, help="New private output directory")
    args = parser.parse_args()
    result = resource_map(args.capture.resolve())
    args.out.mkdir(mode=0o700)
    save_json(args.out / "resource-map.json", result)
    print(args.out / "resource-map.json")
