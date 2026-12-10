"""Offline offer clauses, template edition binding, controlled issue, and reply reconciliation (T21)."""

import hashlib
import json

_ROUTES = {"sharepoint-structured", "manual-word-fallback"}


def prepare_offer_draft(
    case: dict,
    *,
    template_edition: str,
    clause_edition: str,
    required_clauses: list[str],
    optional_clauses: list[str] | None = None,
    route: str = "sharepoint-structured",
    entitlement_ok: bool = True,
) -> dict:
    """Bind an offer draft to case, decision, template edition, and clause edition."""
    if not case.get("caseReference") or not case.get("decisionRef"):
        raise ValueError("Case reference and decision reference are required.")
    if not template_edition or not clause_edition or not required_clauses:
        raise ValueError("Template edition, clause edition, and required clauses are required.")
    if route not in _ROUTES:
        raise ValueError(f"Unsupported draft route {route!r}.")

    fallback_reason = None
    effective_route = route
    if route == "sharepoint-structured" and not entitlement_ok:
        effective_route = "manual-word-fallback"
        fallback_reason = "SharePoint structured-document entitlement unavailable"

    optional = list(optional_clauses or [])
    payload = {
        "caseReference": case["caseReference"],
        "decisionRef": case["decisionRef"],
        "templateEdition": template_edition,
        "clauseEdition": clause_edition,
        "requiredClauses": list(required_clauses),
        "optionalClauses": optional,
    }
    content_hash = hashlib.sha256(
        json.dumps(payload, ensure_ascii=True, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    return {
        "status": "draft",
        "draftKey": f"offer/{case['caseReference']}/{template_edition}/{clause_edition}",
        **payload,
        "route": effective_route,
        "fallbackReason": fallback_reason,
        "contentHash": content_hash,
    }


def record_controlled_issue(
    draft: dict,
    *,
    issuer: str,
    approved_recipients: list[str],
    provider_route: str = "docusign",
    provider_receipt_id: str | None = None,
    user_email_approval: bool = False,
) -> dict:
    """Record controlled offer issue separately from draft generation and decision."""
    if draft.get("status") != "draft" or not issuer or not approved_recipients:
        raise ValueError("A saved draft, issuer, and approved recipients are required.")
    if provider_route == "email" and not user_email_approval:
        raise PermissionError("Express user approval of message and all recipients is required before email issue.")
    if provider_route == "docusign" and not provider_receipt_id:
        return {
            "status": "held",
            "draftKey": draft["draftKey"],
            "reason": "Provider receipt missing; reconcile or use manual fallback",
            "providerRoute": provider_route,
        }
    return {
        "status": "issued",
        "draftKey": draft["draftKey"],
        "caseReference": draft["caseReference"],
        "templateEdition": draft["templateEdition"],
        "clauseEdition": draft["clauseEdition"],
        "issuer": issuer,
        "recipients": list(approved_recipients),
        "providerRoute": provider_route,
        "providerReceiptId": provider_receipt_id or f"manual/{draft['draftKey']}",
    }


def reconcile_offer_reply(issued: dict, replies: list[dict]) -> dict:
    """Reconcile delivery or signed replies, collapsing duplicates and holding conflicts."""
    if issued.get("status") != "issued":
        raise ValueError("An issued offer record is required for reply reconciliation.")
    if not replies:
        return {
            "status": "pending",
            "accepted": None,
            "duplicates": 0,
            "conflicts": [],
            "reason": "No delivery or signed reply received yet",
        }

    accepted = None
    duplicates = 0
    conflicts: list[dict] = []
    for reply in replies:
        if reply.get("providerReceiptId") != issued["providerReceiptId"] or reply.get("draftKey") != issued["draftKey"]:
            conflicts.append({"reply": reply, "reason": "mismatched-receipt-or-draft"})
            continue
        if accepted is None:
            accepted = dict(reply)
        elif reply.get("outcome") == accepted.get("outcome") and reply.get("signedHash") == accepted.get("signedHash"):
            duplicates += 1
        else:
            conflicts.append({"reply": reply, "reason": "conflicting-reply-outcome-or-hash"})

    return {
        "status": "held" if conflicts or accepted is None else "reconciled",
        "accepted": accepted,
        "duplicates": duplicates,
        "conflicts": conflicts,
    }
