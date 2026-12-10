"""Offline term changes, split FTE, roster, assessment, and registration checks (T31/T32)."""

from datetime import date, datetime


def _parse_date(value: str) -> date:
    return date.fromisoformat(value)


def _parse_ts(value: str) -> datetime:
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        raise ValueError("Timestamp requires an explicit timezone.")
    return parsed


def reconcile_assignments(
    assignments: list[dict],
    *,
    approved_fte_cap: float,
    roster_entries: list[dict],
) -> dict:
    """Reconcile dated term changes, split FTE, competing capacity, and cancellations against roster."""
    by_ref: dict[str, list[dict]] = {}
    for row in assignments:
        by_ref.setdefault(row["assignmentRef"], []).append(row)

    current: dict[str, dict] = {}
    history: dict[str, list[dict]] = {}
    disagreements: list[dict] = []

    for ref, versions in by_ref.items():
        ordered = sorted(versions, key=lambda item: item["revision"])
        current[ref] = ordered[-1]
        history[ref] = ordered[:-1]

    roster_by_ref = {entry["assignmentRef"]: entry for entry in roster_entries}
    service_term_fte: dict[tuple[str, str], float] = {}
    worker_active: dict[str, list[dict]] = {}

    for ref, item in sorted(current.items()):
        roster = roster_by_ref.get(ref)
        if item["state"] == "cancelled":
            if roster and roster.get("state") != "cancelled":
                disagreements.append(
                    {"assignmentRef": ref, "reason": "Cancelled assignment still active in roster", "owner": "Roster owner"}
                )
            continue

        start = _parse_date(item["startDate"])
        end = _parse_date(item["endDate"])
        fte = float(item["fte"])
        if start > end or not (0.0 < fte <= 1.0):
            disagreements.append(
                {"assignmentRef": ref, "reason": "Invalid effective dates or FTE", "owner": "Medical workforce"}
            )
            continue

        key = (item["service"], item["term"])
        service_term_fte[key] = round(service_term_fte.get(key, 0.0) + fte, 4)
        worker_active.setdefault(item["workerRef"], []).append(item)

        if roster is None:
            disagreements.append(
                {"assignmentRef": ref, "reason": "Missing from owning roster", "owner": "Roster owner"}
            )
        elif (
            roster.get("state") != "active"
            or roster.get("startDate") != item["startDate"]
            or roster.get("endDate") != item["endDate"]
            or float(roster.get("fte", -1)) != fte
        ):
            disagreements.append(
                {"assignmentRef": ref, "reason": "Effective date, state, or FTE mismatch with roster", "owner": "Roster owner"}
            )

    for (service, term), total_fte in sorted(service_term_fte.items()):
        if total_fte > approved_fte_cap:
            disagreements.append(
                {
                    "service": service,
                    "term": term,
                    "reason": f"Competing capacity {total_fte} exceeds cap {approved_fte_cap}",
                    "owner": "Medical workforce",
                }
            )

    for worker, items in sorted(worker_active.items()):
        for i, a in enumerate(items):
            a_start, a_end = _parse_date(a["startDate"]), _parse_date(a["endDate"])
            overlap_fte = float(a["fte"])
            for j, b in enumerate(items):
                if i == j:
                    continue
                b_start, b_end = _parse_date(b["startDate"]), _parse_date(b["endDate"])
                if a_start <= b_end and b_start <= a_end:
                    overlap_fte = round(overlap_fte + float(b["fte"]), 4)
            if overlap_fte > 1.0:
                disagreements.append(
                    {"workerRef": worker, "reason": f"Overlapping split FTE {overlap_fte} exceeds 1.0", "owner": "Medical workforce"}
                )
                break

    return {
        "status": "reconciled" if not disagreements else "held",
        "current": current,
        "history": history,
        "disagreements": disagreements,
    }


def reconcile_assessment_and_registration(
    handoffs: list[dict],
    *,
    as_of: str,
    authoritative_outcomes: dict[str, dict],
) -> dict:
    """Reconcile assessment/supervisor changes and registration handoffs, marking superseded and overdue."""
    now = _parse_ts(as_of)
    grouped: dict[tuple[str, str, str], list[dict]] = {}
    for row in handoffs:
        key = (row["workerRef"], row["assignmentRef"], row["kind"])
        grouped.setdefault(key, []).append(row)

    items: list[dict] = []
    overdue: list[str] = []
    superseded: list[str] = []
    held: list[str] = []

    for _, versions in sorted(grouped.items()):
        ordered = sorted(versions, key=lambda item: item["revision"])
        for old in ordered[:-1]:
            superseded.append(old["handoffId"])
            items.append({**old, "status": "superseded"})

        latest = ordered[-1]
        hid = latest["handoffId"]
        outcome = authoritative_outcomes.get(hid)
        due = _parse_ts(latest["dueAt"])

        if latest.get("pathwayUncertain") or (
            latest["kind"] == "registration" and (outcome is None or outcome.get("state") == "conflicting")
        ):
            held.append(hid)
            items.append({**latest, "status": "held", "nextOwner": "Medical administration"})
        elif outcome and outcome.get("state") == "completed" and latest.get("acknowledgedAt"):
            items.append({**latest, "status": "completed", "officialRef": outcome.get("officialRef")})
        elif due < now:
            overdue.append(hid)
            items.append({**latest, "status": "overdue", "nextOwner": latest["authority"]})
        else:
            items.append({**latest, "status": "open", "nextOwner": latest["authority"]})

    return {
        "status": "reconciled" if not held else "held",
        "items": items,
        "overdue": overdue,
        "superseded": superseded,
        "held": held,
    }
