# Copyright (c) 2026 CareOps contributors.
# SPDX-License-Identifier: Apache-2.0
"""Synthetic-only P3 Metrics contract preflight, without source admission.

No production metrics, clinical records, authoritative denominator contract,
owner nomination, consumer activation or native integration is implied.
"""
from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation
from pathlib import PurePosixPath
from typing import Any

METRIC_ID = re.compile(r"[a-z][A-Za-z0-9]*\Z")
CONSUMER_KINDS = frozenset({"dashboard-specification", "scorecard", "paginated-report",
                            "semantic-model", "dashboard", "register", "contract"})
REQUIRED = ("metricKey", "title", "ownerRole", "custodianModule", "definition",
            "population", "unit", "grain", "sourceBinding", "unknowns")


class MetricHold(ValueError):
    """A stable, content-free refusal at a synthetic metrics boundary."""


def _path(path: Any) -> bool:
    if not isinstance(path, str) or not path or "\\" in path or ":" in path:
        return False
    p = PurePosixPath(path)
    return (not p.is_absolute() and p.as_posix() == path and path != "."
            and ".." not in p.parts and all(ord(c) >= 32 and ord(c) != 127 for c in path))


def _ref(value: Any) -> bool:
    if not isinstance(value, dict) or not isinstance(value.get("kind"), str) or value.get("kind") not in {"path", "none"}:
        return False
    if value["kind"] == "path":
        return set(value) == {"kind", "reference"} and _path(value.get("reference"))
    return set(value) == {"kind"}


def _words(value: Any, *, allow_empty: bool = False) -> bool:
    return (isinstance(value, list) and (allow_empty or bool(value))
            and all(isinstance(x, str) and x and x.strip() == x for x in value)
            and len({x.casefold() for x in value}) == len(value))


def audit_bundle(dictionary: Any, bindings: Any) -> dict[str, Any]:
    """Validate source structure and report unresolved authority separately."""
    errors: set[str] = set()
    holds: set[str] = set()
    if not isinstance(dictionary, dict) or dictionary.get("kind") != "careops.metrics.dictionary.v1" or dictionary.get("schemaVersion") != "1.0.0" or not isinstance(dictionary.get("metrics"), list) or not dictionary["metrics"]:
        errors.add("invalid-metric-dictionary")
        metrics = []
    else:
        metrics = dictionary["metrics"]
    known: set[str] = set()
    for entry in metrics:
        if not isinstance(entry, dict):
            errors.add("metric-not-object")
            continue
        if any(field not in entry for field in REQUIRED):
            errors.add("missing-metric-field")
        key = entry.get("metricKey")
        if not isinstance(key, str) or METRIC_ID.fullmatch(key) is None:
            errors.add("invalid-metric-key")
            continue
        if key.casefold() in known:
            errors.add("duplicate-metric-key")
        known.add(key.casefold())
        if any(not isinstance(entry.get(f), str) or not entry[f].strip() or entry[f].strip() != entry[f]
               for f in ("title", "ownerRole", "custodianModule", "definition", "population") if f in entry):
            errors.add("invalid-metric-description")
        if not isinstance(entry.get("unit"), str) or not entry["unit"].strip() or entry["unit"].strip() != entry["unit"]:
            errors.add("invalid-metric-unit")
        if not _words(entry.get("grain")):
            errors.add("invalid-metric-grain")
        unknowns = entry.get("unknowns")
        if not _words(unknowns, allow_empty=True):
            errors.add("invalid-metric-unknowns")
            unknowns = []
        if not _ref(entry.get("sourceBinding")):
            errors.add("invalid-source-binding")
        elif entry["sourceBinding"]["kind"] == "none":
            holds.add("source-unbound:" + key)
        if entry.get("ownerRole") == "unassigned":
            if "owner-role" not in unknowns:
                errors.add("unacknowledged-owner-unknown")
            holds.add("owner-unassigned:" + key)
        if "bed-days-denominator-contract" in unknowns:
            holds.add("denominator-unqualified:" + key)
    if not isinstance(bindings, dict) or not isinstance(bindings.get("bindings"), list):
        errors.add("invalid-consumer-bindings")
        items = []
    else:
        items = bindings["bindings"]
    seen_ids: set[str] = set()
    bound: set[str] = set()
    for entry in items:
        if not isinstance(entry, dict):
            errors.add("binding-not-object")
            continue
        key = entry.get("bindingId")
        if not isinstance(key, str) or not key.strip() or key.strip() != key:
            errors.add("invalid-binding-id")
        elif key.casefold() in seen_ids:
            errors.add("duplicate-binding-id")
        else:
            seen_ids.add(key.casefold())
        if not isinstance(entry.get("consumerKind"), str) or entry["consumerKind"] not in CONSUMER_KINDS:
            errors.add("invalid-consumer-kind")
        if not _ref(entry.get("consumerRef")):
            errors.add("invalid-consumer-ref")
        keys = entry.get("metrics")
        if not _words(keys):
            errors.add("invalid-binding-metrics")
            continue
        for metric_key in keys:
            if metric_key.casefold() not in known:
                errors.add("unknown-metric-key")
            bound.add(metric_key.casefold())
    if known - bound:
        errors.add("metric-without-consumer")
    return {"errors": sorted(errors), "holds": sorted(holds),
            "source_admitted": False, "native_qualified": False,
            "operationally_accepted": False}


def audit_consumer_manifest(binding: Any, manifest: Any) -> list[str]:
    """Require explicit metricKeys, never substring presence in JSON text."""
    if not isinstance(binding, dict) or not isinstance(manifest, dict):
        return ["invalid-consumer-record"]
    values = manifest.get("metricKeys")
    if not _words(values):
        return ["metric-not-explicit-in-consumer"]
    declared = binding.get("metrics")
    if not _words(declared) or not set(declared).issubset(set(values)):
        return ["metric-not-explicit-in-consumer"]
    return []


def audit_consumer_paths(bindings: Any, available_paths: Any,
                         manifests: Any) -> dict[str, Any]:
    """Pure consumer drift preflight, never a rights or publication decision.

    `available_paths` must be a separately verified exact-tree path inventory;
    declaring a path here cannot admit its source. Record-level consumers need
    explicit metricKeys in the supplied parsed manifest, not text substrings.
    """
    errors: set[str] = set()
    holds: set[str] = set()
    if (not isinstance(available_paths, list) or
        any(not _path(p) for p in available_paths) or
        len({p.casefold() for p in available_paths}) != len(available_paths)):
        errors.add('invalid-available-paths')
        available: set[str] = set()
    else:
        available = set(available_paths)
    if not isinstance(manifests, dict) or any(not _path(p) for p in manifests):
        errors.add('invalid-consumer-manifests')
        parsed: dict[str, Any] = {}
    else:
        parsed = manifests
    if not isinstance(bindings, dict) or not isinstance(bindings.get('bindings'), list):
        errors.add('invalid-consumer-bindings')
        items = []
    else:
        items = bindings['bindings']
    for b in items:
        if not isinstance(b, dict):
            errors.add('invalid-consumer-binding')
            continue
        identity = b.get('bindingId')
        if not isinstance(identity, str) or not identity or identity.strip() != identity:
            errors.add('invalid-consumer-binding-id')
            continue
        ref = b.get('consumerRef')
        if not _ref(ref):
            errors.add('invalid-consumer-ref:' + identity)
            continue
        if ref['kind'] == 'none':
            holds.add('unbound-consumer:' + identity)
            continue
        path = ref['reference']
        if path not in available:
            holds.add('missing-consumer-path:' + identity)
            continue
        kind = b.get('consumerKind')
        if not isinstance(kind, str) or kind not in CONSUMER_KINDS:
            errors.add('invalid-consumer-kind:' + identity)
            continue
        if kind in {'scorecard', 'paginated-report'}:
            if path not in parsed:
                holds.add('missing-consumer-manifest:' + identity)
            elif audit_consumer_manifest(b, parsed[path]):
                errors.add('unqualified-consumer-metric-reference:' + identity)
    return {
        'errors': sorted(errors), 'holds': sorted(holds),
        'source_admitted': False, 'native_qualified': False,
        'operationally_accepted': False,
    }


def _number(value: Any, field: str) -> Decimal:
    if isinstance(value, bool) or not isinstance(value, (int, str, Decimal)):
        raise MetricHold("invalid-" + field)
    try:
        d = Decimal(value)
    except (InvalidOperation, ValueError):
        raise MetricHold("invalid-" + field) from None
    if not d.is_finite() or d < 0:
        raise MetricHold("invalid-" + field)
    if field == "numerator" and d != d.to_integral_value():
        raise MetricHold("invalid-numerator")
    return d


def rate_per_1000(
    numerator: Any, denominator: Any, numerator_period: str,
    denominator_period: str, numerator_site: str, denominator_site: str,
    *, denominator_origin: str,
) -> Decimal | None:
    """Fictional count/bed-day reference; missing/zero denominator is unknown."""
    if (not isinstance(numerator_period, str) or not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", numerator_period)
            or denominator_period != numerator_period):
        raise MetricHold("incompatible-period")
    if (not isinstance(numerator_site, str) or not numerator_site or
        numerator_site != denominator_site):
        raise MetricHold("incompatible-scope")
    if denominator_origin != "observed":
        raise MetricHold("unqualified-denominator-origin")
    count = _number(numerator, "numerator")
    if denominator is None:
        return None
    bed_days = _number(denominator, "denominator")
    if not bed_days:
        return None
    return (count * Decimal(1000)) / bed_days
