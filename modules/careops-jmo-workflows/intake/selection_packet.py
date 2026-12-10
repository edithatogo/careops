"""Offline selection and capacity packet evaluation (T18/T19)."""

from datetime import datetime


def _valid_brisbane_timestamp(value: str) -> bool:
    try:
        parsed = datetime.fromisoformat(value)
    except (TypeError, ValueError):
        return False
    if parsed.tzinfo is None:
        return False
    offset = parsed.utcoffset()
    return offset is not None and int(offset.total_seconds()) == 10 * 3600


def evaluate_selection_packet(packet: dict) -> dict:
    """Validate position, capacity, interview, panel conflicts, referees, and evidence."""
    holds: list[dict] = []

    if not all(packet.get(k) for k in ("caseReference", "positionId", "service", "term")):
        holds.append({"reason": "Missing position, service, or term", "owner": "Service manager"})
    if not packet.get("supervisionConfirmed"):
        holds.append({"reason": "Supervision confirmation missing", "owner": "Service manager"})

    capacity = packet.get("capacity") or {}
    if capacity.get("superseded"):
        holds.append({"reason": "Capacity confirmation superseded", "owner": "Service manager"})
    elif not capacity.get("confirmed") or capacity.get("availableSlots", 0) < 1:
        holds.append({"reason": "Capacity not confirmed or unavailable", "owner": "Service manager"})

    panel = packet.get("panel") or {}
    if not panel.get("members"):
        holds.append({"reason": "Incomplete panel membership", "owner": "Panel chair"})
    if panel.get("unresolvedConflicts"):
        holds.append({"reason": "Unresolved panel conflict or recusal", "owner": "Panel chair"})

    interview = packet.get("interview") or {}
    if interview.get("required") and not _valid_brisbane_timestamp(interview.get("scheduledAt", "")):
        holds.append({"reason": "Interview requires a valid Brisbane (+10:00) timestamp", "owner": "Workforce lead"})

    referees = packet.get("referees") or {}
    required_refs = referees.get("requiredCount", 0)
    completed_addrs = {
        r.get("address")
        for r in referees.get("received", [])
        if r.get("status") == "completed" and r.get("address")
    }
    if len(completed_addrs) < required_refs:
        holds.append({"reason": "Incomplete or duplicate referee routes", "owner": "Workforce lead"})

    evidence = packet.get("evidence") or {}
    if not evidence.get("edition") or not evidence.get("current"):
        holds.append({"reason": "Evidence missing or superseded", "owner": "Workforce lead"})

    return {
        "status": "ready_for_recommendation" if not holds else "returned",
        "holds": holds,
    }
