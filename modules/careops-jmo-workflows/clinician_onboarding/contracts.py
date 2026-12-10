"""Input and SharePoint column contracts for the two screening flows."""

import json

from intake.casework import CASE_REFERENCE, GRANT, REASON, UTC, choices
from intake.contracts import REVISION, record

BINDING = "jmow_ClinicianOnboarding"
PARAMETER = f"Clinician onboarding ({BINDING})"
LISTS = ("requests", "cases", "grants", "receipts", "reviews", "library")
GUID = {"type": "string", "pattern": "^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$"}
REFERENCE = {"type": "string", "pattern": "^[A-Za-z0-9][A-Za-z0-9-]{0,47}$"}
PROFILE = record(
    site={"type": "string", "pattern": r"^https://[a-zA-Z0-9.-]+(/[a-zA-Z0-9_/-]+)?$"},
    uniqueKeysVerified={"type": "boolean", "enum": [True]},
    **dict.fromkeys(LISTS, GUID),
)
BASE_REQUEST = {"roleRef": REFERENCE, "claimsEdition": REVISION, "evidenceEdition": REVISION}
FILE_VERSION = {"type": "string", "pattern": r"^[1-9][0-9]{0,8}\.[0-9]{1,9}$"}
PDF = record(page={"type": "integer", "minimum": 1, "maximum": 5}, itemId=REVISION, version=FILE_VERSION)
REVIEW = {
    "captureRef": REFERENCE,
    "checkedAt": UTC,
    "reason": REASON,
    "reviewedAll": {"type": "boolean"},
}

CHECKS = {
    "ahpra": {
        "title": "JMO Ahpra registration verification",
        "role": "registration-reviewer",
        "edition": "OnboardingAhpraEdition",
        "clear": "verified-for-role",
        "source": "https://www.ahpra.gov.au/Registration/Registers-of-Practitioners.aspx",
        "instruction": "Match identity, review status, category, qualifications and conditions. File the PDF where authorised.",
        "schema": record(
            **REVIEW,
            outcome=choices("verified-for-role", "follow-up", "unable-to-verify"),
            files={"type": "array", "maxItems": 1, "items": PDF},
            copyAuthority={"type": "boolean"},
            identityMatched={"type": "boolean"},
            registrationCurrent={"type": "boolean"},
            categoryMatches={"type": "boolean"},
            qualificationsMatch={"type": "boolean"},
            conditionsCompatible={"type": "boolean"},
        ),
    },
    "google": {
        "title": "JMO Google results review",
        "role": "screening-reviewer",
        "edition": "OnboardingGoogleEdition",
        "clear": "no-role-relevant-issue",
        "source": "https://www.google.com/",
        "instruction": "Capture Google results pages 1–5 and review each PDF. Refer incomplete searches and material leads.",
        "schema": record(
            **REVIEW,
            outcome=choices("no-role-relevant-issue", "refer", "incomplete"),
            files={"type": "array", "maxItems": 5, "items": PDF},
            query={"type": "string", "minLength": 1, "maxLength": 300, "pattern": r"\S"},
            locale={"type": "string", "minLength": 1, "maxLength": 80, "pattern": r"\S"},
            captureState=choices("five-pages", "natural-end", "blocked-or-partial"),
            shortfallReason={"type": "string", "maxLength": 1000},
        ),
    },
}
AUTHORITY = {
    **GRANT,
    "properties": {
        **GRANT["properties"],
        "role": choices("workforce", *(check["role"] for check in CHECKS.values())),
    },
}

CASE = record(
    id=REVISION,
    reference=CASE_REFERENCE,
    service=GRANT["properties"]["service"],
    state=choices("Open"),
    roleRef=REFERENCE,
    claimsEdition=REVISION,
    evidenceEdition=REVISION,
)

RECEIPT_COLUMNS = {
    "IntakeKey": "Text (required, indexed, unique)",
    "SourceSnapshot": "Note (plain text)",
    "ApplicationId": "Number (integer)",
    "CaseReference": "Text (indexed)",
    "CheckType": "Text",
    "RoleRef": "Text",
    "ClaimsEdition": "Number (integer)",
    "EvidenceEdition": "Number (integer)",
    "EventType": "Text",
    "WorkState": "Text",
    "Outcome": "Text",
    "OwnerRole": "Text",
    "AuthorityRef": "Text",
    "NextStep": "Text",
    "SourceUrl": "Text",
    "RequestId": "Number (integer)",
    "RecordedAt": "Text",
}

LIBRARY_COLUMNS = {
    "ApplicationId": "Number (integer)",
    "RoleRef": "Text",
    "ClaimsEdition": "Number (integer)",
    "EvidenceEdition": "Number (integer)",
    "CheckType": "Text",
    "CaptureRef": "Text",
    "ResultPage": "Number (integer)",
}

SCHEMA = {
    "version": "1",
    "bindingSchema": PROFILE,
    "requests": {
        "reuse": "JMO CaseRequests where the restricted access scope fits",
        "columns": {
            "Title": "Case reference",
            "ActionCode": "Text",
            "ScreeningPayload": "Note (plain text)",
        },
        "systemFields": ["ID", "Author.Email", "Editor.Email", "{VersionNumber}"],
        "actions": {
            f"onboarding-{kind}-{action}": record(
                **BASE_REQUEST, **({"review": config["schema"]} if action == "review" else {})
            )
            for kind, config in CHECKS.items()
            for action in ("start", "review")
        },
    },
    "cases": {
        "reuse": "JMO Applications",
        "columns": {
            "CaseReference": "Text (indexed)",
            "RecordState": "Text",
            "Service": "Text",
            "OnboardingRoleRef": "Text",
            "OnboardingClaimsEdition": "Number (integer)",
            **{check["edition"]: "Number (integer)" for check in CHECKS.values()},
        },
    },
    "grants": {
        "reuse": "JMO CaseGrants",
        "key": "grant/{applicationId}/{role}/{actor}",
        "sourceSnapshotSchema": AUTHORITY,
    },
    "receipts": {"versioning": True, "columns": RECEIPT_COLUMNS},
    "reviews": {
        "reuse": "JMO Reviews",
        "key": "onboarding/{applicationId}/{checkType}/exception/{requestId}",
    },
    "library": {
        "versioning": True,
        "columns": LIBRARY_COLUMNS,
        "systemFields": ["ID", "{VersionNumber}", "{Identifier}", "{FilenameWithExtension}", "{IsFolder}"],
    },
}


def check_key(case, kind, event):
    """Return the receipt key for one current case edition."""
    return (
        f"onboarding/{case['ID']}/{case['OnboardingRoleRef'].lower()}/"
        f"{case['OnboardingClaimsEdition']}/{kind}/{case[CHECKS[kind]['edition']]}/{event}"
    )


def current_reviews(case, receipts, exceptions):
    """Read the current review pair and open referrals for the exact case editions."""
    if case["RecordState"] != "Open":
        return {"status": "Case closed", "checks": {}}
    checks = {}
    for kind, config in CHECKS.items():
        scope = {
            "roleRef": case["OnboardingRoleRef"],
            "claimsEdition": case["OnboardingClaimsEdition"],
            "evidenceEdition": case[config["edition"]],
        }
        outstanding = any(
            row["ApplicationId"] == case["ID"]
            and row["WorkType"] == "clinician-onboarding-" + kind
            and row["WorkState"] == "open"
            and json.loads(row["SourceSnapshot"]).get("edition") == scope
            for row in exceptions
        )
        key = check_key(case, kind, "review")
        matches = [row for row in receipts if row["IntakeKey"] == key]
        if len(matches) != 1:
            checks[kind] = {"status": "Follow-up required" if outstanding else "Awaiting review"}
            continue
        row = matches[0]
        checks[kind] = {
            "status": "Review recorded"
            if row["Outcome"] == config["clear"] and not outstanding
            else "Follow-up required",
            "receiptId": row["ID"],
        }
    statuses = {item["status"] for item in checks.values()}
    if statuses == {"Review recorded"}:
        status = "Ready for workforce review"
    elif "Follow-up required" in statuses:
        status = "Follow-up required"
    else:
        status = "Awaiting review"
    return {"status": status, "checks": checks}
