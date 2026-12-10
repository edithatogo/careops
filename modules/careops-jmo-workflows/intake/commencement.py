"""Read the saved appointment events alongside the receiving teams' receipts."""

import argparse
import json
from datetime import datetime
from pathlib import Path


HANDOFFS = {
    "contract": ("completed", "HR"),
    "orientation": ("completed", "Medical education"),
    "access": ("completed", "Clinical systems access owner"),
    "managerhandoff": ("confirmed", "Receiving manager"),
}


def timestamp(value):
    when = datetime.fromisoformat(value)
    if when.tzinfo is None:
        raise ValueError("Receipt time requires an explicit timezone")
    return when


def readiness(case, events, rules, receipts, as_of):
    """Project one service/term assignment. The caller supplies approved role rules and source receipts."""
    now = timestamp(as_of)
    if not all(case.get(k) for k in ("applicationId", "caseReference", "assignmentRef", "service", "term", "role")):
        raise ValueError("Select one identified case, role and assignment")
    if rules.get("role") != case["role"] or not all(rules.get(k) for k in ("edition", "authorityRef")):
        raise ValueError("Provide the applicable role rule edition and its authority reference")
    streams = {}
    prefix = f"{case['applicationId']}/"
    unit_term = f"{case['service']}/{case['term']}"
    selected = {"decision/" + prefix + unit_term: "decision"}
    selected.update({"work/" + prefix + purpose + "/" + unit_term + "/main": purpose
                     for purpose in ("offer", *HANDOFFS)})
    for row in events:
        purpose = selected.get(row.get("Stream"))
        if purpose is None:
            continue
        seq = row.get("Sequence")
        if (row.get("ApplicationId") != case["applicationId"] or row.get("CaseReference") != case["caseReference"]
                or type(seq) is not int or seq <= 0 or row.get("IntakeKey") != f"{row['Stream']}/{seq}"):
            raise ValueError("Saved event key and case do not agree")
        if row.get("Created") and timestamp(row["Created"]) > now:
            continue
        versions = streams.setdefault(purpose, {})
        if versions.setdefault(seq, row) != row:
            raise ValueError("Two saved events disagree at the same sequence")
    current = {purpose: rows[max(rows)] for purpose, rows in streams.items()}
    gates = []
    def gate(name, owner, ref, occurred=None):
        gates.append({"gate": name, "owner": owner, "receipt": ref or None, "confirmedAt": occurred if ref else None})

    decision = current.get("decision", {})
    approved = decision.get("State") == "approved" and decision.get("AuthorityRef") and (
        decision.get("EvidenceEdition"), decision.get("EvidenceHash")) == (
        case.get("decisionEdition"), case.get("decisionEvidenceHash"))
    approved = approved and bool(decision.get("EvidenceEdition") and decision.get("EvidenceHash"))
    gate("appointment decision", "Appointment delegate", decision.get("IntakeKey") if approved else None, decision.get("Created"))
    def recorded(row):
        return row.get("ReceiptRef") if row.get("OccurredUtc") and timestamp(row["OccurredUtc"]) <= now else None
    offer = current.get("offer", {})
    offer_packet = json.loads(offer.get("Packet") or "{}")
    accepted = approved and offer.get("State") == "accepted" and offer_packet.get("decision") == decision["Sequence"]
    offer_ref = recorded(offer) if accepted else None
    gate("offer acceptance", "Medical workforce", offer_ref, offer.get("OccurredUtc"))
    for purpose, (expected, owner) in HANDOFFS.items():
        event = current.get(purpose, {})
        packet = json.loads(event.get("Packet") or "{}")
        related = offer_ref and packet.get("dependency") == offer["Sequence"]
        gate(purpose, owner, recorded(event) if related and event.get("State") == expected else None, event.get("OccurredUtc"))

    extra = rules["additionalGates"]
    names = [g["name"] for g in extra]
    reserved = {g["gate"] for g in gates} | {"actual start", "case disposition"}
    if (len(names) != len(set(names)) or any(name in reserved for name in names)
            or any(not (g["name"] and g["owner"]) for g in extra)):
        raise ValueError("Give each role gate its own name and responsible source owner")
    if "payroll" not in names:
        raise ValueError("Specify the payroll handoff in the role rules")
    external = {}
    owners = {g["name"]: g["owner"] for g in extra} | {"actual start": "Receiving manager",
                                                        "case disposition": "Medical workforce"}
    for row in receipts:
        if (row.get("caseReference"), row.get("assignmentRef"), row.get("ruleEdition")) != (
                case["caseReference"], case["assignmentRef"], rules["edition"]):
            continue
        name = row.get("gate")
        if name not in owners or row.get("owner") != owners[name] or not row.get("receiptRef"):
            raise ValueError("An owner receipt has an unrecognised gate, owner or reference")
        instant = timestamp(row["occurred"])
        seq = row.get("revision")
        if type(seq) is not int or seq < 1:
            raise ValueError("A source receipt needs a positive revision")
        if instant <= now:
            versions = external.setdefault(name, {})
            if versions.setdefault(seq, row) != row:
                raise ValueError("The source supplied conflicting receipts for the same revision")
    latest = {name: by_seq[max(by_seq)] for name, by_seq in external.items()}
    for g in extra:
        row = latest.get(g["name"], {})
        valid = row.get("outcome") == "confirmed" and (not row.get("validUntil") or now < timestamp(row["validUntil"]))
        gate(g["name"], g["owner"], row.get("receiptRef") if valid else None, row.get("occurred"))
    missing = [g["gate"] for g in gates if not g["receipt"]]
    start = latest.get("actual start", {})
    disposition = latest.get("case disposition", {})
    status = {"withdrawn": "Withdrawn", "deferred": "Deferred", "active": None}
    if disposition and disposition.get("outcome") not in status:
        raise ValueError("Unrecognised case disposition")
    if start and start.get("outcome") not in ("confirmed", "withdrawn"):
        raise ValueError("Unrecognised actual start receipt")
    start_ref = start.get("receiptRef") if start.get("outcome") == "confirmed" else None
    # The accepted offer references its approved decision sequence. If the source export
    # omits the decision timestamp, the attributable acceptance bounds that decision.
    after_start = []
    if start_ref:
        start_at = timestamp(start["occurred"])
        for g in gates:
            at = g["confirmedAt"]
            if g["gate"] == "appointment decision" and not at and offer_ref:
                at = offer.get("OccurredUtc")
            if g["receipt"] and (not at or timestamp(at) > start_at):
                after_start.append(g["gate"])
    state = status.get(disposition.get("outcome"))
    if state is None:
        if start_ref:
            state = "Start reported with outstanding gates" if missing or after_start else "Commenced"
        else:
            state = "Held" if missing else "Ready, awaiting actual start"
    return {"caseReference": case["caseReference"], "assignmentRef": case["assignmentRef"],
            "ruleEdition": rules["edition"], "authorityRef": rules["authorityRef"], "status": state,
            "gates": gates, "outstanding": missing, "unconfirmedAtStart": after_start, "actualStartReceipt": start_ref,
            "dispositionReceipt": disposition.get("receiptRef")}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path, help="Private JSON with case, events, rules, receipts and as_of")
    args = parser.parse_args()
    print(json.dumps(readiness(**json.loads(args.packet.read_bytes())), indent=2))
