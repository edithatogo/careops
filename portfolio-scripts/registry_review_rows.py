# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Stage aggregate review rows in memory. No connector, delivery or file writes."""
import json
from urllib.parse import urlsplit

from registry_review_history import append_event, plan_requests
from registry_review_preview import _date, _key


def _note(value):
    text = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    if len(text.encode("utf-16-le")) > 63999 * 2:
        raise ValueError("Review note exceeds the List field limit")
    return text


def _link(value):
    if value is not None:
        link = urlsplit(value)
        if (link.scheme != "https" or not link.hostname or link.username is not None
                or link.password is not None or link.query or link.fragment or "\\" in value
                or len(value.encode("utf-16-le")) > 510):
            raise ValueError("Use a direct HTTPS record link without credentials or query parameters")
    return value


def _subject(row, groups):
    pid = _key(row["ParticipationID"], "ParticipationID")
    group = groups.get(pid, {})
    return {"participationId": pid, "registryKey": row["RegistrySourceID"], "siteKey": row["FacilityCode"],
            "areaKey": group.get("areaKey"), "contactRefs": group.get("contactRefs", [])}


def _request(request):
    return {"Title": request["requestKey"], "RequestKey": request["requestKey"], "RequestState": "draft",
            "AsOfDate": request["asOf"], "ResponseDue": None, "AreaKey": request["areaKey"],
            "ContactRefs": _note(request["contactRefs"]), "SubjectRefs": _note(request["subjects"]),
            "Purpose": request["purpose"], "SystemReview": request["systemQuestion"],
            "ReviewQuestions": _note({k: request[k] for k in ("minorQuestions", "majorQuestions",
                                                              "majorScope", "roles")})}


def stage_requests(participation, verified_groups, history, observed_requests, as_of):
    """Compare only the typed request fields, retaining prior drafts and lifecycle changes."""
    if not isinstance(verified_groups, dict) or not isinstance(observed_requests, list):
        raise ValueError("Explicit groups and complete request observation required")
    subjects = [_subject(row, verified_groups) for row in participation]
    if verified_groups.keys() - {s["participationId"] for s in subjects}:
        raise ValueError("Unmatched group assignment")
    prior = {}
    for row in observed_requests:
        key = _key(row["RequestKey"], "RequestKey")
        if key in prior:
            raise ValueError("Duplicate observed request")
        prior[key] = row
    plan = plan_requests(subjects, history, [], as_of)
    staged = []
    for request in plan["requests"]:
        candidate = _request(request)
        key = candidate["RequestKey"]
        if key not in prior:
            staged.append(candidate)
        elif all(k in prior[key] and prior[key][k] == v for k, v in candidate.items()):
            plan["replayed"].append(key)
        else:
            plan["holds"].append({"requestKey": key, "reason": "observed_request_differs"})
    return {**plan, "requests": staged}


def stage_response(participation, request, history, event, as_of):
    """Project an explicit linked response to a new history row without editing a request."""
    mapping = {"eventKey": "ReviewEventKey", "requestKey": "RequestKey",
               "participationId": "ParticipationID", "registryKey": "RegistrySourceID",
               "siteKey": "FacilityCode", "reviewType": "ReviewType", "responseState": "ResponseState",
               "responseDue": "ResponseDue", "responseDate": "ResponseDate", "completionDate": "CompletionDate",
               "reviewerRef": "ReviewerRef", "responseSource": "ResponseSource", "reportState": "ReportState",
               "reportLink": "ReportLink", "evidenceLink": "EvidenceLink", "registryItemLink": "RegistryItemLink"}
    if set(event) - mapping.keys():
        raise ValueError("Unmapped response fields require separate review")
    _, added = append_event(history, event, as_of)
    for key in ("participationId", "registryKey", "siteKey"):
        if participation[mapping[key]] != event[key]:
            raise ValueError("Participation identity mismatch")
    if (_key(event.get("requestKey"), "requestKey") != request["RequestKey"]
            or event.get("responseDue") != request["ResponseDue"]):
        raise ValueError("Request or deadline mismatch")
    subjects = json.loads(request["SubjectRefs"])
    selected = [s for s in subjects if s["participationId"] == event["participationId"]]
    if (len(selected) != 1 or selected[0]["registryKey"] != event["registryKey"]
            or selected[0]["siteKey"] != event["siteKey"] or selected[0][event["reviewType"] + "Due"] is not True):
        raise ValueError("Response outside the requested scope")
    start = _date(request["AsOfDate"], "AsOfDate")
    response = _date(event.get("responseDate"), "responseDate", optional=True)
    completed = _date(event.get("completionDate"), "completionDate", optional=True)
    due = _date(request["ResponseDue"], "ResponseDue", optional=True)
    if (start > _date(as_of, "asOf") or (due and due < start) or (response and response < start)
            or (completed and (not response or completed < response))):
        raise ValueError("Inconsistent response chronology")
    if added and request["RequestState"] != "open":
        raise ValueError("New response requires an explicitly open request")
    row = {field: event.get(key) for key, field in mapping.items()}
    for key in ("RegistryItemLink", "ReportLink", "EvidenceLink"):
        _link(row[key])
    row.update(Title=event["eventKey"], ServiceCode=_key(participation["ServiceCode"], "ServiceCode", optional=True))
    return {"history": [row] if added else [], "replayed": not added, "native_write": False, "email_send": False}
