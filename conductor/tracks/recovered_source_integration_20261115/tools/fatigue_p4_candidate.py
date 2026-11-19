# Copyright (c) 2026 CareOps contributors.
# SPDX-License-Identifier: Apache-2.0
"""Fail-closed P4 synthetic worked-hours arithmetic reference, not fatigue scoring.

This standalone, owner-unassigned recovery qualification component never admits
real worked-hours data, activates native interfaces or determines fitness for duty.
The admission-guarded reference entry point accepts one fixed fictional fixture
whose canonical bytes are pinned by SHA-256 in this module. Caller labels do not
supply admission. The simple monthly arithmetic is deliberately uncalibrated.
"""
from __future__ import annotations

import hashlib
import json
import re
from collections import defaultdict
from decimal import Decimal
from typing import Any

MONTH = re.compile(r"(?:19|20|21)\d{2}-(?:0[1-9]|1[0-2])\Z")
HOURS = re.compile(r"(?:0|[1-9][0-9]{0,5})(?:\.[0-9]{1,3})?\Z")
CATEGORIES = frozenset({"onCall", "directClinical", "admin", "teaching", "other"})
FIELDS = frozenset({"practitionerKey", "period", "decomposedHours", "hoursClassification", "knownMissingCategories", "sourceSystem"})
CLASSIFICATIONS = frozenset({"observed", "estimated", "planned"})
FIXTURE_ID = "test:fixture:hours:v1"
FIXTURE_SOURCE = "test:fixture:hours"


class FatigueHold(ValueError):
    """Content-free synthetic and authority rejection."""


def _fixture() -> list[dict[str, Any]]:
    """Only fixed fictional identifiers; no practitioner or tenant records."""
    result = []
    for month in ("2026-08", "2026-09"):
        for key in "abcde":
            result.append({
                "practitionerKey": "test:worker:" + key, "period": month,
                "hoursClassification": "observed", "sourceSystem": FIXTURE_SOURCE,
                "decomposedHours": {"onCall": "4", "directClinical": "32",
                                    "admin": "4", "teaching": "0", "other": "0"},
                "knownMissingCategories": [],
            })
    for classification in ("planned", "estimated"):
        result.append({
            "practitionerKey": "test:worker:a", "period": "2026-10",
            "hoursClassification": classification, "sourceSystem": FIXTURE_SOURCE,
            "decomposedHours": {"onCall": "0", "directClinical": "12",
                                "admin": "0", "teaching": "0", "other": "0"},
            "knownMissingCategories": [],
        })
    return result


FICTIONAL_FIXTURE = _fixture()
# Computed from immutable canonical fixture input; this is NOT a trust mechanism
# for any other data. A legitimate fixture change requires a new reviewed version.
PINNED_FIXTURE_SHA256 = "4b7ba413a7d76737893aebb1ff40ffcdc86ca63081adc40d4205bc5f404a503d"


def _canonical_rows(rows: Any) -> bytes:
    try:
        return json.dumps(rows, sort_keys=True, separators=(",", ":"),
                          allow_nan=False, ensure_ascii=True).encode("ascii")
    except (ValueError, TypeError, OverflowError) as error:
        raise FatigueHold("invalid-observations") from error


def _hours(value: Any) -> Decimal:
    if type(value) is int:
        if not 0 <= value <= 999999:
            raise FatigueHold("invalid-hours")
        return Decimal(value)
    if not isinstance(value, str) or HOURS.fullmatch(value) is None:
        raise FatigueHold("invalid-hours")
    number = Decimal(value)
    if not number.is_finite() or number < 0:
        raise FatigueHold("invalid-hours")
    return number


def validate_fictional_rows(rows: Any) -> list[dict[str, Any]]:
    """Validate fictional shape independently of admission; does not grant it."""
    if not isinstance(rows, list) or not rows or any(not isinstance(row, dict) for row in rows):
        raise FatigueHold("invalid-observations")
    seen: set[tuple[str, str, str]] = set()
    result = []
    for row in rows:
        if set(row) != FIELDS:
            # Return stable field-specific errors without logging any values.
            if "period" not in row:
                raise FatigueHold("invalid-period")
            if "decomposedHours" not in row:
                raise FatigueHold("invalid-hours-breakdown")
            raise FatigueHold("invalid-observations")
        person = row["practitionerKey"]
        if not isinstance(person, str) or re.fullmatch(r"test:worker:[a-z0-9]+", person) is None:
            raise FatigueHold("unqualified-identity")
        period = row["period"]
        if not isinstance(period, str) or MONTH.fullmatch(period) is None:
            raise FatigueHold("invalid-period")
        classification = row["hoursClassification"]
        if not isinstance(classification, str) or classification not in CLASSIFICATIONS:
            raise FatigueHold("invalid-classification")
        if row["sourceSystem"] != FIXTURE_SOURCE:
            raise FatigueHold("unqualified-fixture-source")
        categories = row["knownMissingCategories"]
        if (not isinstance(categories, list) or any(not isinstance(k, str) or
                not k or k.strip() != k for k in categories) or
                len({k.casefold() for k in categories}) != len(categories)):
            raise FatigueHold("invalid-missing-categories")
        breakdown = row["decomposedHours"]
        if not isinstance(breakdown, dict) or set(breakdown) != CATEGORIES:
            raise FatigueHold("invalid-hours-breakdown")
        key = (person, period, classification)
        if key in seen:
            raise FatigueHold("duplicate-month-classification")
        seen.add(key)
        total = sum((_hours(breakdown[k]) for k in sorted(CATEGORIES)), Decimal(0))
        y, m = map(int, period.split("-"))
        result.append({"person": person, "period": period, "monthIndex": y * 12 + m,
                       "classification": classification, "monthlyTotal": total,
                       "partial": bool(categories)})
    return result


def synthetic_summary(parsed: list[dict[str, Any]], *, min_cell: int = 5) -> dict[str, Any]:
    """Summarise fictional months; never convert to weekly clinical thresholds."""
    if type(min_cell) is not int or min_cell < 5:
        raise FatigueHold("invalid-suppression-policy")
    observed = [r for r in parsed if r["classification"] == "observed"]
    estimated = [r for r in parsed if r["classification"] == "estimated"]
    planned = [r for r in parsed if r["classification"] == "planned"]
    per_person: dict[str, list[int]] = defaultdict(list)
    for record in observed:
        per_person[record["person"]].append(record["monthIndex"])
    gaps = 0
    gap_people: set[str] = set()
    continuous = len(observed) >= 2
    for person, months in per_person.items():
        months = sorted(months)
        for old, new in zip(months, months[1:]):
            if new - old > 1:
                gaps += new - old - 1
                gap_people.add(person)
                continuous = False
    def enough_people(records: list[dict[str, Any]]) -> bool:
        return len({r["person"] for r in records}) >= min_cell
    def aggregate(records: list[dict[str, Any]]) -> str | None:
        if not enough_people(records):
            return None
        return str(sum((r["monthlyTotal"] for r in records), Decimal(0)))
    def safe_count(records: list[dict[str, Any]]) -> int | None:
        return len(records) if len(records) == 0 or enough_people(records) else None
    safe_continuity = len(per_person) >= min_cell
    partial = [r for r in observed if r["partial"]]
    return {
        "observedRowCount": safe_count(observed),
        "estimatedRowCount": safe_count(estimated),
        "plannedRowCount": safe_count(planned),
        "observedTotalHours": (aggregate(observed)
                               if not gaps and not any(r["partial"] for r in observed)
                               else None),
        "estimatedTotalHours": aggregate(estimated),
        "suppressedObserved": bool(observed) and not enough_people(observed),
        "suppressedEstimated": bool(estimated) and not enough_people(estimated),
        "observedMissingMonths": (gaps if safe_continuity and
                                   (not gaps or len(gap_people) >= min_cell) else None),
        "consecutiveObservations": (continuous if safe_continuity and
                                    (not gap_people or len(gap_people) >= min_cell)
                                    else None),
        "observedPartialPeriods": (len(partial) if safe_continuity and
                                   (not partial or enough_people(partial)) else None),
    }


def run_reference(
    observations: Any,
    *,
    synthetic: bool,
    fixture_id: str | None = None,
    owner_policy_status: Any = None,
    threshold_hours_weekly: Any = None,
) -> dict[str, Any]:
    """Only the pinned fictional fixture can reach this bounded demo output."""
    if synthetic is not True:
        raise FatigueHold("real-source-not-admitted")
    if threshold_hours_weekly is not None:
        raise FatigueHold("threshold-authority-unqualified")
    if fixture_id != FIXTURE_ID:
        raise FatigueHold("unqualified-fixture")
    if hashlib.sha256(_canonical_rows(observations)).hexdigest() != PINNED_FIXTURE_SHA256:
        raise FatigueHold("fixture-content-mismatch")
    parsed = validate_fictional_rows(observations)
    return {
        "status": "synthetic-context-only",
        "synthetic": True,
        "activationMet": False,
        "observationGrain": "calendar-month",
        "thresholdStatus": "policy-and-units-unqualified",
        "aggregation": synthetic_summary(parsed),
        "nonClaims": "provisional arithmetic only; no clinical risk, fitness-for-duty, "
                     "surveillance, individual performance or operational decision claim",
    }
