# SPDX-License-Identifier: Apache-2.0
"""Prepare conservative recurring refresh candidates without native writes.

The 329 approved references belong to the original reviewed edition.  A later
row can be linked only by the existing unique, non-marker row comparison.  The
caller must obtain a matching source metadata/content/metadata capture and a
fresh target read.  This module does not schedule, send or update anything.
"""

import json
from hashlib import sha256

from .readonly_reconcile import compare_editions

SOURCE_FIELDS = (
    "Title", "ApplicationRef", "FlowScope", "Unit", "SourceStatus",
    "SourcePresence", "SourceVersion",
)
STATUSES = {"Received", "Outstanding", "Needs review"}


def seed_ledger(plan, plan_bytes, journal):
    """Bind the original approved plan to its verified bootstrap item IDs."""
    if json.loads(plan_bytes) != plan or not isinstance(journal, list) or not journal:
        raise ValueError("Invalid bootstrap evidence")
    source, target = plan.get("source", {}), plan.get("target", {})
    bound = journal[0]
    if (
        bound.get("phase") != "bound"
        or bound.get("planSha256") != sha256(plan_bytes).hexdigest()
        or bound.get("listId", "").lower() != target.get("listId", "").lower()
        or bound.get("sourceId", "").lower() != source.get("fileId", "").lower()
    ):
        raise ValueError("Bootstrap journal is not bound to the approved plan")
    records = plan.get("records", [])
    approved = {r.get("ApplicationRef"): r for r in records}
    if (not approved or len(approved) != len(records) or None in approved
            or len(records) != plan.get("approvedRows")):
        raise ValueError("Approved references are incomplete or duplicated")
    intents, verified = set(), {}
    for event in journal[1:]:
        phase, reference = event.get("phase"), event.get("reference")
        if phase == "intent":
            if reference not in approved or reference in intents:
                raise ValueError("Invalid bootstrap intent")
            intents.add(reference)
        elif phase == "verified":
            item_id = event.get("id")
            if reference not in intents or reference in verified or type(item_id) is not int or item_id <= 0:
                raise ValueError("Invalid bootstrap verification")
            verified[reference] = item_id
        else:
            raise ValueError("Bootstrap contains an unresolved or unexpected event")
    if intents != set(approved) or set(verified) != set(approved) or len(set(verified.values())) != len(verified):
        raise ValueError("Bootstrap is not completely and uniquely verified")
    return {
        "kind": "verified-refresh-ledger",
        "planSha256": sha256(plan_bytes).hexdigest(),
        "listId": target["listId"],
        "sourceId": source["fileId"],
        "records": {ref: {"id": verified[ref], "fields": {key: row[key] for key in SOURCE_FIELDS}}
                    for ref, row in approved.items()},
    }


def prepare_refresh(baseline, current, mapping, mapping_bytes, approved_plan, plan_bytes,
                    ledger, source_meta, target_items):
    """Produce version-bound candidates; ambiguous records are held.

    The target collection and item ETags are captured by the caller.  An item
    whose source fields differ from the last verified state is held.  Actual
    updates must recheck source and notification effects, condition on each
    exact item ETag, journal one send, and verify the saved fields afterwards.
    """
    comparison = compare_editions(baseline, current, mapping, mapping_bytes, approved_plan)
    target, source = approved_plan["target"], approved_plan["source"]
    if (
        json.loads(plan_bytes) != approved_plan
        or ledger.get("kind") != "verified-refresh-ledger"
        or ledger.get("planSha256") != sha256(plan_bytes).hexdigest()
        or ledger.get("listId", "").lower() != target["listId"].lower()
        or ledger.get("sourceId", "").lower() != source["fileId"].lower()
        or source_meta.get("fileId", "").lower() != source["fileId"].lower()
        or source_meta.get("sha256") != current.sha256
        or source_meta.get("metadataBeforeAfterMatched") is not True
        or not isinstance(source_meta.get("etag"), str)
        or source_meta["etag"] in ("", "*")
        or source["fileId"].lower() not in source_meta["etag"].lower()
    ):
        raise ValueError("Refresh evidence is not bound to the approved source and target")
    expected = ledger.get("records")
    refs = {r["applicationRef"] for r in comparison["applications"]}
    if not isinstance(expected, dict) or set(expected) != refs or not isinstance(target_items, list):
        raise ValueError("Refresh ledger is incomplete")
    observed = {}
    for item in target_items:
        reference = item.get("ApplicationRef")
        if reference not in refs or reference in observed or item.get("FlowScope") != target["scope"]:
            raise ValueError("Target scope contains an unexpected or duplicate reference")
        observed[reference] = item
    if set(observed) != refs:
        raise ValueError("Target scope is incomplete")
    changes, held, unchanged = [], [], 0
    for row in comparison["applications"]:
        ref = row["applicationRef"]
        item, previous = observed[ref], expected[ref]
        etag = item.get("itemEtag")
        if (type(previous.get("id")) is not int or item.get("ID") != previous["id"]
                or not isinstance(etag, str) or etag in ("", "*")
                or not isinstance(previous.get("fields"), dict)
                or any(item.get(k) != previous["fields"].get(k) for k in SOURCE_FIELDS)):
            held.append({"applicationRef": ref, "reason": "target changed or lacks a concrete version"})
            continue
        if row["currentWorksheetRow"] is None or row["currentStatus"] not in STATUSES:
            held.append({"applicationRef": ref, "reason": "source row is missing or not uniquely matched"})
            continue
        if item.get("SourceStatus") == row["currentStatus"]:
            unchanged += 1
            continue
        changes.append({
            "applicationRef": ref, "itemId": item["ID"], "itemEtag": etag,
            "preimage": {k: item[k] for k in SOURCE_FIELDS},
            "patch": {"SourceStatus": row["currentStatus"], "SourceVersion": source_meta["etag"]},
            "reviewRequired": row["currentStatus"] == "Needs review",
        })
    return {
        "kind": "conditional-refresh-candidates", "sourceSha256": current.sha256,
        "sourceEtag": source_meta["etag"], "changes": changes, "held": held,
        "unchanged": unchanged, "previouslyHeldSourceRows": approved_plan["heldRows"],
        "unmappedCurrentRows": len(current.rows) - sum(1 for row in comparison["applications"] if row["currentWorksheetRow"] is not None),
    }
