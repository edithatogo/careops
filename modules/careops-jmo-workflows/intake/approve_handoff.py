"""Map a saved JMO recommendation to the CareOps Approve contract and reconcile its response offline."""

import argparse
import hmac
import json
import re
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qsl, unquote, urlsplit


def instant(value):
    when = datetime.fromisoformat(value)
    if when.tzinfo is None:
        raise ValueError("Use a timestamp with a timezone")
    return when


def revision(row):
    seq = row.get("Sequence")
    fields = ("ApplicationId", "CaseReference", "Stream", "Sequence", "EvidenceRef", "EvidenceEdition", "EvidenceHash")
    if (type(seq) is not int or seq < 1 or not all(row.get(k) for k in fields)
            or row["Stream"] != f"decision/{row['ApplicationId']}/{row.get('Service')}/{row.get('Term')}"
            or row.get("IntakeKey") != f"{row['Stream']}/{seq}"
            or not re.fullmatch(r"[0-9a-fA-F]{64}", row["EvidenceHash"])):
        raise ValueError("Select an exact saved decision and evidence revision")
    return {k: row[k] for k in fields}


def identity(value):
    if (not isinstance(value, dict) or set(value) != {"displayName", "email"}
            or not isinstance(value["displayName"], str) or not 1 <= len(value["displayName"].strip()) <= 200
            or not isinstance(value["email"], str) or len(value["email"]) > 320
            or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", value["email"])):
        raise ValueError("Provide the verified display name and email of the assigned identity")
    return value


def effective(route, at):
    return instant(route["validFrom"]) <= instant(at) < instant(route["validUntil"])


def request(row, route, requester, submitted_at, source, secret, supporting_url, prior=None):
    url = urlsplit(supporting_url)
    site = urlsplit(route["packetSite"])
    if (url.scheme != "https" or site.scheme != "https" or not url.hostname or url.netloc != site.netloc
            or url.username or url.password or not unquote(url.path).startswith(unquote(site.path).rstrip("/") + "/")
            or ".." in unquote(url.path).split("/") or url.fragment or len(supporting_url) > 2048
            or any(k.casefold() in {"authkey", "access_token", "guestaccesstoken", "sharingtoken"}
                   for k, _ in parse_qsl(url.query))):
        raise ValueError("Use a permissioned item link on the route's named packet site")
    scope = revision(row)
    submitter, delegate = identity(requester), identity(route["delegate"])
    if (len(secret) < 32 or not re.fullmatch(r"[a-z0-9-]{1,40}", source)
            or row.get("State") != "recommended" or not row.get("AuthorityRef")
            or str(row.get("Actor", "")).casefold() != submitter["email"].casefold()
            or submitter["email"].casefold() == delegate["email"].casefold()
            or not all(route.get(k) for k in ("version", "authorityRef")) or len(route["version"]) > 100
            or (route.get("service"), route.get("term")) != (row.get("Service"), row.get("Term"))
            or not effective(route, submitted_at)
            or (row.get("Created") and instant(row["Created"]) > instant(submitted_at))):
        raise ValueError("A current recommendation and an applicable delegated route are required")
    material = json.dumps([source, scope, "delegate"], sort_keys=True, separators=(",", ":")).encode()
    provider_id = "CA-" + hmac.digest(secret, material, "sha256").hex().upper()
    provider = {"requestId": provider_id, "title": "Appointment recommendation",
                "description": "Review the current recommendation in the restricted workforce case.",
                "supportingUrl": supporting_url, "requester": submitter, "assignedApprover": delegate,
                "submittedAt": submitted_at, "status": "Submitted", "approverConfigurationVersion": route["version"]}
    mapping = {"request": provider, "revision": scope, "route": route}
    if prior is not None:
        # The caller keeps the issued mapping. Reopening the same revision preserves the
        # original submission timestamp and route rather than issuing a second request.
        original_request = prior["request"]
        if (prior.get("revision") != scope or prior.get("route") != route
                or (provider | {"submittedAt": original_request["submittedAt"]}) != original_request):
            raise ValueError("The existing provider request differs from this revision, link or route")
        return prior
    return mapping


def reconcile(mapping, decision, current_row, current_route, prior=None):
    """Return a disposition for the existing case writer. A late callback cannot advance the case."""
    posted = mapping["request"]
    if decision.get("requestId") != posted["requestId"]:
        raise ValueError("The response belongs to a different request")
    if prior is not None and (prior.get("requestId") != posted["requestId"] or prior.get("providerDecision") != decision
                              or prior.get("revision") != mapping["revision"]):
        raise ValueError("Conflicting callback for a previously reconciled request")
    actor = identity(decision["decidedBy"])
    outcome = decision.get("outcome")
    allowed = {"Approved": "delegate-approve", "Rejected": "delegate-decline", "Cancelled": None, "Failed": None}
    comment = decision.get("comment", "")
    if (outcome not in allowed or not isinstance(comment, str) or len(comment) > 5000
            or (outcome == "Rejected" and not comment.strip())):
        raise ValueError("The provider outcome or rejection reason is invalid")
    decided = decision["decidedAt"]
    if actor["email"].casefold() != posted["assignedApprover"]["email"].casefold() or instant(decided) < instant(posted["submittedAt"]):
        raise ValueError("The responder or decision time differs from the issued request")
    active = (revision(current_row) == mapping["revision"] and current_row.get("State") == "recommended"
              and current_route == mapping["route"] and effective(current_route, decided))
    if prior and prior["disposition"] == "historical":
        active = False
    command = allowed[outcome] if active else None
    return {"requestId": posted["requestId"], "providerDecision": decision, "revision": mapping["revision"],
            "disposition": "historical" if not active else ("ready for case writer" if command else "provider hold"),
            "caseAction": command}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    make = commands.add_parser("prepare")
    make.add_argument("packet", type=Path)
    make.add_argument("--key-file", required=True, type=Path)
    read = commands.add_parser("reconcile")
    read.add_argument("packet", type=Path)
    args = parser.parse_args()
    packet = json.loads(args.packet.read_bytes())
    result = request(**packet, secret=args.key_file.read_bytes()) if args.action == "prepare" else reconcile(**packet)
    print(json.dumps(result, indent=2))
