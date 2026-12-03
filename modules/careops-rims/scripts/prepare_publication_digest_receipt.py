"""Bind the stopped publication digest to one verified admission receipt.

The caller retains native preimages, publishes the separately verified receipt,
and saves the resulting definition with the existing connection references.
SPDX-License-Identifier: Apache-2.0
"""

from copy import deepcopy
from datetime import datetime, timedelta
import re
from uuid import UUID


READER = "Read_publication_admission_receipt"
PARSER = "Parse_publication_admission_receipt"
GUARD = "Guard_publication_admission_receipt"
ANCHOR = "Parse_digest_edition_anchor"
FRESHNESS = "Compose_digest_publication_model_freshness_status"
FORMAT = "rims-publication-admission-receipt-v1"
MAX_AGE_HOURS = 24
PATH = re.compile(
    r"(?P<parent>/[^@\r\n]+/pubmed-acquisition-)[0-9]+CU[0-9]+"
    r"/publication-admission-receipt-[a-f0-9-]{36}\.json"
)


def _instant(value):
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}T[\d:.]+(?:Z|\+00:00)", value):
        raise ValueError("Receipt times must be explicit UTC instants")
    return datetime.fromisoformat(value)


def _receipt_fields(receipt, as_of):
    fields = {
        "format": "string", "generation": "string", "manifest_sha256": "string",
        "definition_sha256": "string", "model_id": "string", "request_id": "string",
        "source_acquired_at": "string", "snapshot_as_of": "string",
        "canonical_count": "integer", "retained_count": "integer", "email_delivery": "boolean",
    }
    if (receipt.keys() != fields.keys() or receipt["format"] != FORMAT
            or receipt["email_delivery"] is not False
            or not re.fullmatch(r"[0-9]+CU[0-9]+", receipt["generation"])):
        raise ValueError("Exact draft-only admission receipt required")
    for key in ("manifest_sha256", "definition_sha256"):
        if not re.fullmatch(r"[a-f0-9]{64}", receipt[key]):
            raise ValueError("Admission receipt hashes must be exact SHA-256 digests")
    for key in ("model_id", "request_id"):
        if str(UUID(receipt[key])) != receipt[key]:
            raise ValueError("Admission receipt must bind an exact model and refresh")
    if any(type(receipt[key]) is not int or receipt[key] < 1 for key in ("canonical_count", "retained_count")):
        raise ValueError("Verified positive model counts required")
    acquired = _instant(receipt["source_acquired_at"])
    snapshot = _instant(receipt["snapshot_as_of"])
    if not as_of - timedelta(hours=MAX_AGE_HOURS) <= acquired <= snapshot <= as_of:
        raise ValueError("Admission receipt is stale, future-dated, or out of sequence")
    return fields


def prepare(definition, receipt, *, as_of):
    """Return a copy with the receipt validated before model reads or delivery."""
    fields = _receipt_fields(receipt, as_of)
    actions = definition["actions"]
    triggers = definition["triggers"]
    if (len(triggers) != 1 or next(iter(triggers.values())).get("type") != "Request"
            or {name for name, action in actions.items() if not action.get("runAfter")} != {READER}
            or actions["Parse_digest_delivery_inputs"]["inputs"]["content"]["sendAuthorityQualified"] is not False):
        raise ValueError("Expected the manual draft digest with its delivery gate closed")
    prior_dependencies = actions[ANCHOR].get("runAfter")
    if prior_dependencies not in ({READER: ["Succeeded"]}, {GUARD: ["Succeeded"]}):
        raise ValueError("The receipt path no longer controls the digest entry point")
    if any(actions[name]["inputs"]["parameters"]["datasetid"] != receipt["model_id"]
           for name in ("Run_digest_source_superset_query", "Run_publication_model_freshness_query")):
        raise ValueError("The receipt must refer to the digest's existing Power BI model")

    updated = deepcopy(definition)
    actions = updated["actions"]
    reader = actions[READER]["inputs"]
    path = PATH.fullmatch(reader["parameters"]["path"])
    if not path or reader["host"]["operationId"] != "GetFileContentByPath":
        raise ValueError("Expected the existing SharePoint admission archive reader")
    reader["parameters"]["path"] = (
        path["parent"] + receipt["generation"] + "/publication-admission-receipt-" + receipt["request_id"] + ".json"
    )
    actions[PARSER] = {
        "type": "ParseJson",
        "inputs": {
            "content": f"@json(base64ToString(body('{READER}')?['$content']))",
            "schema": {
                "type": "object", "required": list(fields), "additionalProperties": False,
                "properties": {key: {"type": kind} for key, kind in fields.items()},
            },
        },
        "runAfter": {READER: ["Succeeded"]},
    }
    source_time = f"ticks(body('{PARSER}')?['source_acquired_at'])"
    snapshot_time = f"ticks(body('{PARSER}')?['snapshot_as_of'])"
    terms = [
        f"equals(body('{PARSER}')?['{key}'],{str(value).lower() if isinstance(value, bool) else repr(value)})"
        for key, value in receipt.items()
    ]
    terms.extend((
        f"greaterOrEquals({source_time},ticks(addHours(utcNow(),-{MAX_AGE_HOURS})))",
        f"lessOrEquals({source_time},{snapshot_time})",
        f"lessOrEquals({snapshot_time},ticks(utcNow()))",
    ))
    actions[GUARD] = {
        "type": "Compose",
        "inputs": "@if(and(" + ",".join(terms) + "),true,int('RIMS_PUBLICATION_ADMISSION_RECEIPT_INVALID'))",
        "runAfter": {PARSER: ["Succeeded"]},
    }
    actions[ANCHOR]["runAfter"] = {GUARD: ["Succeeded"]}
    actions[FRESHNESS]["inputs"] = f"@if(equals(outputs('{GUARD}'),true),'CURRENT','UNKNOWN')"
    return updated
