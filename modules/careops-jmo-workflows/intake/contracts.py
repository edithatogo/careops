"""Provider-independent schema shared by the packaged flows and fictional checks."""

TOKEN = {"type": "string", "pattern": "^[a-z0-9][a-z0-9-]{0,39}$"}
TEXT = {"type": "string", "minLength": 1, "maxLength": 254}
SUPERVISION = {"type": "string", "enum": ["requested", "not-requested"]}


def record(**fields):
    return {"type": "object", "properties": fields, "required": list(fields), "additionalProperties": False}


def array(item, maximum):
    return {"type": "array", "items": item, "minItems": 1, "maxItems": maximum}


QUESTIONS = record(contact=TEXT, service=TEXT, term=TEXT, supervision=TEXT)
PROFILE = record(
    namespace={
        "type": "string",
        "pattern": "^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$",
    },
    formId=TEXT,
    referencePrefix={"type": "string", "pattern": "^[A-Z][A-Z0-9]{1,9}$"},
    mapEdition=TOKEN,
    facility=TOKEN,
    service=TOKEN,
    issuer=TOKEN,
    campaign=TOKEN,
    round=TOKEN,
    publisher=TEXT,
    questions=QUESTIONS,
)
ANSWERS = record(contact=TEXT, service=TOKEN, term=TOKEN, supervision=SUPERVISION)
PREFERENCE = record(id=TOKEN, service=TOKEN, term=TOKEN, supervision=SUPERVISION)
APPLICATION = record(
    id=TOKEN, workerRef=TOKEN, revision={"type": "integer", "enum": [1]}, preferences=array(PREFERENCE, 5)
)
REVISION = {"type": "integer", "minimum": 1, "maximum": 2147483647}
MATCH = record(responseId=REVISION, approval=TOKEN)
REVISION_COMMON = {"id": TOKEN, "workerRef": TOKEN, "revision": REVISION}


def campaign_record(state, preferences):
    application = record(
        **REVISION_COMMON, state={"type": "string", "enum": [state]}, preferences=preferences
    )
    application["properties"]["match"] = MATCH
    return application


def batch(contract, application):
    return record(
        contract={"type": "string", "enum": [contract]},
        batchId=TOKEN,
        issuer=TOKEN,
        campaign=TOKEN,
        facility=TOKEN,
        round=TOKEN,
        expectedCount={"type": "integer", "minimum": 1, "maximum": 20},
        applications=array(application, 20),
    )


BATCH = {
    "anyOf": [
        batch("jmo-initial/1", APPLICATION),
        batch(
            "jmo-campaign/2",
            {
                "anyOf": [
                    campaign_record("active", array(PREFERENCE, 5)),
                    campaign_record("withdrawn", {"type": "array", "maxItems": 0}),
                ]
            },
        ),
    ]
}

KEY_FIELD = {
    "InternalName": "IntakeKey",
    "TypeAsString": "Text",
    "Required": True,
    "Indexed": True,
    "EnforceUniqueValues": True,
}
LIST_FIELDS = {
    "Applications": {
        "RecordState": "Text",
        "CaseReference": "Text",
        "Service": "Text",
        "Term": "Text",
        "WorkerNextStep": "Text",
    },
    "Reviews": {
        "ApplicationId": "Number",
        "NextStep": "Text",
        "CaseReference": "Text",
        "WorkType": "Text",
        "WorkState": "Text",
        "OwnerRole": "Text",
        "Resolution": "Note",
        "ResolvedBy": "Text",
        "ResolutionAuthority": "Text",
    },
    "SupervisorTasks": {
        "ApplicationId": "Number",
        "CaseReference": "Text",
        "Service": "Text",
        "Term": "Text",
        "NextStep": "Text",
        "CampaignKey": "Text",
        "CampaignRevision": "Number",
    },
    "Batches": {},
    "Preferences": {
        "ApplicationId": "Number",
        "Service": "Text",
        "Term": "Text",
        "CampaignKey": "Text",
        "CampaignRevision": "Number",
    },
    "ConfirmedMatches": {"CanonicalKey": "Text"},
    "CampaignRecords": {
        "CanonicalKey": "Text",
        "CurrentRevision": "Number",
        "CampaignState": "Text",
        "ApplicationId": "Number",
        "CurrentReceipt": "Text",
        "CurrentPreferences": "Note",
    },
    "CaseRequests": {
        "ActionCode": "Text",
        "RequestReason": "Note",
        "ExpectedSequence": "Number",
        "TaskKey": "Text",
        "ReviewKey": "Text",
        "RelatedKey": "Text",
        "CampaignKey": "Text",
        "OtherCaseRef": "Text",
        "NewRevision": "Number",
        "EvidenceEdition": "Text",
        "EvidenceRef": "Text",
        "EvidenceHash": "Text",
        "Service": "Text",
        "Term": "Text",
        "Recommendation": "Text",
        "WorkSlot": "Text",
        "WorkVariant": "Text",
        "DecisionSequence": "Number",
        "PlacementId": "Text",
        "CapacitySequence": "Number",
        "DependencySequence": "Number",
        "ScheduledUtc": "Text",
        "DueUtc": "Text",
        "ReceiptRef": "Text",
        "OccurredUtc": "Text",
        "FirstChoice": "Text",
        "SecondChoice": "Text",
    },
    "RecruitmentResources": {},
    "CaseGrants": {},
    "CaseEvents": {
        "ApplicationId": "Number",
        "CaseReference": "Text",
        "Stream": "Text",
        "Sequence": "Number",
        "State": "Text",
        "Actor": "Text",
        "AuthorityRef": "Text",
        "Reason": "Note",
        "EvidenceEdition": "Text",
        "EvidenceRef": "Text",
        "EvidenceHash": "Text",
        "EvidenceReceiptId": "Number",
        "Recommendation": "Text",
        "PreviousEventId": "Number",
        "Service": "Text",
        "Term": "Text",
        "SubjectKey": "Text",
        "RelatedCaseId": "Number",
        "CampaignRevision": "Number",
        "RequestedRevision": "Number",
        "Purpose": "Text",
        "WorkSlot": "Text",
        "Packet": "Note",
        "ReceiptRef": "Text",
        "OccurredUtc": "Text",
    },
}
UNIQUE_FIELDS = ("IntakeKey", "SourceFormId", "ReferencePrefix", "CanonicalKey")
FORMS_PENDING = "awaiting-forms-response"
WORKER_NEXT = (
    "For a correction, quote this case reference to medical workforce. You can keep using the same case."
)
SUPERVISOR_NEXT = (
    "Confirm supervision capacity for this service and term, or return the request to medical workforce."
)


def list_columns(table):
    extra = (
        {"SourceFormId": "Text", "ReferencePrefix": "Text"}
        if table == "SourceBindings"
        else LIST_FIELDS[table]
    )
    fields = {"Title": "Text", **extra}
    if table != "CaseRequests":
        fields |= {"IntakeKey": "Text", "SourceSnapshot": "Note"}
    return [
        {"name": name, "type": kind, "uniqueKey": name in UNIQUE_FIELDS} for name, kind in fields.items()
    ]
