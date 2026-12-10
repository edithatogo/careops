"""Offline delegation, substitution, and authority resolution (T04)."""

from datetime import date, datetime
import json
from pathlib import Path

VALID_ROLES = ("manager", "delegate", "director", "issuer")


def _as_date(value: str) -> date:
    try:
        return datetime.fromisoformat(value).date()
    except ValueError:
        return date.fromisoformat(value)


def load_rules(path: str | Path) -> list[dict]:
    """Load a JSON delegation rule register."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    rules = data.get("rules")
    if not isinstance(rules, list):
        raise ValueError("Delegation register must contain a 'rules' list.")
    return rules


def resolve_authority(
    case: dict,
    *,
    action: str,
    rules: list[dict],
    as_of: str,
    use_substitute: bool = False,
) -> dict:
    """Resolve the current authority, instrument, and minimized packet for a case action."""
    if not all(case.get(k) for k in ("caseReference", "service", "appointmentScope")) or not action:
        raise ValueError("Case reference, service, appointmentScope, and action are required.")
    as_of_date = _as_date(as_of)

    structural = [
        r
        for r in rules
        if r.get("role") in VALID_ROLES
        and r.get("service") in (case["service"], "*")
        and r.get("appointmentScope") in (case["appointmentScope"], "*")
        and action in r.get("actions", [])
    ]
    if not structural:
        return {
            "status": "returned",
            "reason": "no-matching-authority",
            "caseReference": case["caseReference"],
            "action": action,
        }

    active = [
        r
        for r in structural
        if _as_date(r["effectiveFrom"]) <= as_of_date <= _as_date(r["effectiveTo"])
    ]
    if not active:
        return {
            "status": "returned",
            "reason": "authority-expired-or-inactive",
            "caseReference": case["caseReference"],
            "action": action,
        }
    if len(active) > 1:
        return {
            "status": "returned",
            "reason": "conflicting-authority",
            "conflictingRuleIds": [r.get("ruleId") for r in active],
            "caseReference": case["caseReference"],
            "action": action,
        }

    rule = active[0]
    limits = rule.get("limits") or {}
    if limits.get("maxFte") is not None:
        if case.get("fte") is None:
            return {
                "status": "returned",
                "reason": "authority-limit-input-missing",
                "caseReference": case["caseReference"],
                "action": action,
            }
        if float(case["fte"]) > float(limits["maxFte"]):
            return {
                "status": "returned",
                "reason": "authority-limit-exceeded",
                "caseReference": case["caseReference"],
                "action": action,
            }
    if limits.get("monetaryLimit") is not None:
        if case.get("amount") is None:
            return {
                "status": "returned",
                "reason": "authority-limit-input-missing",
                "caseReference": case["caseReference"],
                "action": action,
            }
        if float(case["amount"]) > float(limits["monetaryLimit"]):
            return {
                "status": "returned",
                "reason": "authority-limit-exceeded",
                "caseReference": case["caseReference"],
                "action": action,
            }

    assignee = rule.get("primaryHolder") or "UNASSIGNED"
    is_substitute = False
    if use_substitute:
        subs = [
            s
            for s in rule.get("substitutes", [])
            if _as_date(s["effectiveFrom"]) <= as_of_date <= _as_date(s["effectiveTo"])
        ]
        if not subs:
            return {
                "status": "returned",
                "reason": "substitute-unavailable",
                "caseReference": case["caseReference"],
                "action": action,
            }
        if len(subs) > 1:
            return {
                "status": "returned",
                "reason": "conflicting-substitute-authority",
                "caseReference": case["caseReference"],
                "action": action,
            }
        assignee = subs[0]["holder"]
        is_substitute = True

    packet = {
        "caseReference": case["caseReference"],
        "service": case["service"],
        "appointmentScope": case["appointmentScope"],
        "action": action,
        "instrumentRef": rule["instrumentRef"],
        "role": rule["role"],
        "ruleId": rule["ruleId"],
        "assignee": assignee,
        "isSubstitute": is_substitute,
    }
    return {
        "status": "resolved",
        "ruleId": rule["ruleId"],
        "instrumentRef": rule["instrumentRef"],
        "role": rule["role"],
        "assignee": assignee,
        "isSubstitute": is_substitute,
        "permittedPacket": packet,
    }
