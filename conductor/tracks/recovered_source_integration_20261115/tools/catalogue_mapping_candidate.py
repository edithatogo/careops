# Copyright (c) 2026 CareOps contributors.
# SPDX-License-Identifier: Apache-2.0
"""Isolated, non-authoritative P2 DatasetKind conversion candidate.

This standalone source-only evidence envelope is NOT the approved CareOps Catalogue
contract or a native mapping. Only the existing #304/#305 owners can select a
versioned representation and commission a maintained converter.
"""
from __future__ import annotations

import copy
import hashlib
import json
import math
import re
from typing import Any

SOURCE_VERSION = "1.1.0-proposed"
PHYSICAL_VERSION = "1.2.0-proposed"
KINDS = frozenset({
    "clinical-registry", "operational-register", "research-dataset",
    "analysis-output", "reference-data", "other",
})
_FIELDS = frozenset({"record", "presence", "source_sha256", "source_version", "physical_version"})


class MappingHold(ValueError):
    """Unqualified or lossy conversion refused with a content-free reason."""


def _canonical(row: dict[str, Any]) -> bytes:
    if not isinstance(row, dict):
        raise MappingHold("record-not-object-or-nonstring-key")

    def check_json(value: Any, ancestors: frozenset[int]) -> None:
        if isinstance(value, (dict, list)):
            if id(value) in ancestors:
                raise MappingHold("cyclic-record")
            chain = ancestors | {id(value)}
            if isinstance(value, dict):
                if any(not isinstance(key, str) for key in value):
                    raise MappingHold("record-not-object-or-nonstring-key")
                for item in value.values():
                    check_json(item, chain)
            else:
                for item in value:
                    check_json(item, chain)
        elif not (value is None or isinstance(value, (str, bool, int)) or
                  (isinstance(value, float) and math.isfinite(value))):
            raise MappingHold("record-not-finite-json")

    check_json(row, frozenset())
    try:
        return json.dumps(row, sort_keys=True, separators=(",", ":"),
                          allow_nan=False, ensure_ascii=True).encode("ascii")
    except (TypeError, ValueError, OverflowError) as exc:
        raise MappingHold("record-not-finite-json") from exc


def _kind(row: dict[str, Any]) -> str | None:
    if "DatasetKind" not in row:
        return None
    kind = row["DatasetKind"]
    if not isinstance(kind, str) or kind not in KINDS:
        raise MappingHold("unqualified-kind")
    return kind


def encode(row: dict[str, Any]) -> dict[str, Any]:
    """Demonstrate explicit absence provenance across a defaulted Choice field."""
    original_digest = hashlib.sha256(_canonical(row)).hexdigest()
    kind = _kind(row)
    physical_row = copy.deepcopy(row)
    if kind is None:
        physical_row["DatasetKind"] = "other"  # only an unreviewed physical default
    return {
        "record": physical_row,
        "presence": "explicit" if kind is not None else "absent",
        "source_sha256": original_digest,
        "source_version": SOURCE_VERSION,
        "physical_version": PHYSICAL_VERSION,
    }


def decode(envelope: dict[str, Any]) -> dict[str, Any]:
    """Require complete provenance before projecting a fictional source record."""
    if not isinstance(envelope, dict) or set(envelope) != _FIELDS:
        raise MappingHold("incomplete-or-extended-evidence")
    if (envelope["source_version"] != SOURCE_VERSION or
        envelope["physical_version"] != PHYSICAL_VERSION):
        raise MappingHold("unsupported-version-pair")
    presence = envelope["presence"]
    if presence not in ("absent", "explicit"):
        raise MappingHold("unqualified-presence")
    digest = envelope["source_sha256"]
    if not isinstance(digest, str) or re.fullmatch("[0-9a-f]{64}", digest) is None:
        raise MappingHold("invalid-evidence-digest")
    current = envelope["record"]
    _canonical(current)
    physical_kind = _kind(current)
    if physical_kind is None:
        raise MappingHold("missing-required-physical-kind")
    if presence == "absent" and physical_kind != "other":
        raise MappingHold("unreviewed-default-reclassified")
    result = copy.deepcopy(current)
    if presence == "absent":
        del result["DatasetKind"]
    if hashlib.sha256(_canonical(result)).hexdigest() != digest:
        raise MappingHold("evidence-content-mismatch")
    return result


def downgrade(row: dict[str, Any]) -> dict[str, Any]:
    """No legacy target can represent an explicitly supplied kind losslessly."""
    _canonical(row)
    if "DatasetKind" in row:
        raise MappingHold("lossy-downgrade")
    return copy.deepcopy(row)
