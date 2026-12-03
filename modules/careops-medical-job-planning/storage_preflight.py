# Copyright (c) 2026 CareOps contributors
# SPDX-License-Identifier: Apache-2.0
"""Strict synthetic-only MJP SharePoint structural acceptance.

Pure Python; no SharePoint/Graph requests, provisioning, ACL changes, email,
employee records or runtime authorisation. The supplied fictional fixture is
untrusted and a match NEVER qualifies real tenant structure or permissions.
"""
from __future__ import annotations

import re


class PreflightError(ValueError):
    """Malformed or non-fictional source/readback contract."""


_FIXTURE_KIND = "fictional-mjp-sharepoint-layout-v1"
_LIST_COLUMNS = frozenset({
    "name", "columns", "unique_key", "permission_scopes", "logical_boundary"
})
_LIBRARY_COLUMNS = frozenset({"name", "permission_scopes", "logical_boundary"})
_FIXTURE_COLUMNS = frozenset({
    "fixture_kind", "enumeration_complete", "lists", "libraries"
})
_VALID_NAME = re.compile(r"JP_[A-Za-z0-9_]+\Z", re.ASCII)


def _name(value: object) -> str:
    if type(value) is not str or _VALID_NAME.fullmatch(value) is None:
        raise PreflightError("collection name must be a fictional JP_ identifier")
    return value


def _validate_contract(contract: object) -> tuple[dict[str, dict], dict[str, dict]]:
    if type(contract) is not dict or contract.get("status") != "source-inventory-only:not-deployed":
        raise PreflightError("unadopted source-inventory contract required")
    if contract.get("classification") != "configuration-only:no-personnel-data":
        raise PreflightError("confidential source is not admitted")
    delivery = contract.get("delivery")
    if (type(delivery) is not dict or delivery.get("authorisation_required") is not True
        or delivery.get("email_delivery") != "off"):
        raise PreflightError("deployment and email authority must remain disabled")
    boundaries = contract.get("boundaries")
    if type(boundaries) is not list or len(boundaries) != 3:
        raise PreflightError("missing proposed security cohorts")
    boundary_names: set[str] = set()
    for boundary in boundaries:
        if (type(boundary) is not dict or type(boundary.get("key")) is not str
            or boundary.get("physical_acl_qualification") != "unverified"
            or boundary.get("tenant_binding") is not None):
            raise PreflightError("physical security cannot be presumed qualified")
        boundary_names.add(boundary["key"])
    if boundary_names != {
        "practitioner-restricted", "service-approver-restricted", "admin-restricted"
    }:
        raise PreflightError("unexpected logical security cohort")
    expected: dict[str, dict] = {}
    result: list[dict[str, dict]] = []
    for kind, count in (("lists", 20), ("libraries", 1)):
        rows = contract.get(kind)
        if type(rows) is not list or len(rows) != count:
            raise PreflightError("source inventory cardinality changed")
        section: dict[str, dict] = {}
        for row in rows:
            if type(row) is not dict:
                raise PreflightError("malformed source inventory row")
            name = _name(row.get("name"))
            if (name.casefold() in expected or name.casefold() in
                {item.casefold() for item in section}):
                raise PreflightError("duplicate logical collection")
            if (row.get("provisioning") != "not-authorised" or
                row.get("logical_boundary") not in boundary_names):
                raise PreflightError("source inventory attempted to grant authority")
            if kind == "lists" and (type(row.get("key")) is not str or
                                     not row["key"].isidentifier()):
                raise PreflightError("source key field is invalid")
            section[name] = row
        expected.update({key.casefold(): row for key, row in section.items()})
        result.append(section)
    return result[0], result[1]


def _readback_rows(value: object, kind: str) -> dict[str, dict]:
    if type(value) is not list:
        raise PreflightError("fictional readback rows must be an array")
    allowed = _LIST_COLUMNS if kind == "lists" else _LIBRARY_COLUMNS
    records: dict[str, dict] = {}
    for row in value:
        if type(row) is not dict or set(row) != allowed:
            raise PreflightError("fictional readback has unknown or missing fields")
        name = _name(row["name"])
        canonical = name.casefold()
        if canonical in records:
            raise PreflightError("duplicate fictional readback collection")
        if (type(row["permission_scopes"]) is not int or
            row["permission_scopes"] < 0):
            raise PreflightError("permission-scope count must be a nonnegative integer")
        if (type(row["logical_boundary"]) is not str or
            row["logical_boundary"] not in {
                "practitioner-restricted", "service-approver-restricted",
                "admin-restricted",
            }):
            raise PreflightError("invalid fictional security cohort")
        if kind == "lists":
            if (type(row["columns"]) is not list or
                any(type(col) is not str or not col.isidentifier() for col in row["columns"]) or
                len(set(row["columns"])) != len(row["columns"])):
                raise PreflightError("invalid fictional internal-name list")
            if type(row["unique_key"]) is not bool:
                raise PreflightError("uniqueness requires an explicit Boolean")
        records[canonical] = row
    return records


def assess_layout(contract: dict, fixture: dict) -> dict:
    """Read-only fictional structural check; always returns zero write capability.

    'synthetic_structural_match_only' is NOT native SharePoint qualification.
    Missing objects on an incomplete read are unverified, never proven absent.
    """
    lists, libraries = _validate_contract(contract)
    if (type(fixture) is not dict or set(fixture) != _FIXTURE_COLUMNS
        or fixture.get("fixture_kind") != _FIXTURE_KIND
        or type(fixture.get("enumeration_complete")) is not bool):
        raise PreflightError("explicit fictional, bounded readback required")
    seen_lists = _readback_rows(fixture["lists"], "lists")
    seen_libraries = _readback_rows(fixture["libraries"], "libraries")
    if set(seen_lists) & set(seen_libraries):
        raise PreflightError("a fictional object cannot be both list and library")
    findings: list[dict[str, str]] = []

    def flag(name: str, code: str) -> None:
        findings.append({"object": name, "code": code})

    if not fixture["enumeration_complete"]:
        flag("*", "incomplete_listing")
        status = "unverified_incomplete"
    else:
        for kind, desired, actual in (
            ("list", lists, seen_lists),
            ("library", libraries, seen_libraries),
        ):
            expected = {name.casefold(): row for name, row in desired.items()}
            for key, row in expected.items():
                if key not in actual:
                    flag(row["name"], "missing_" + kind)
                    continue
                candidate = actual[key]
                if candidate["logical_boundary"] != row["logical_boundary"]:
                    flag(row["name"], "boundary_mismatch")
                if candidate["permission_scopes"] >= 5000:
                    flag(row["name"], "permission_scope_review")
                if kind == "list":
                    if row["key"] not in candidate["columns"]:
                        flag(row["name"], "key_field_missing")
                    if candidate["unique_key"] is not True:
                        flag(row["name"], "key_uniqueness_unverified")
            for key, row in actual.items():
                if key not in expected:
                    flag(row["name"], "unmanaged_" + kind)
        status = "blocked" if findings else "synthetic_structural_match_only"
    return {
        "status": status,
        "findings": sorted(findings, key=lambda x: (x["object"], x["code"])),
        "native_authenticated": False,
        "permissions_qualified": False,
        "provisioning_authorised": False,
        "mail_enabled": False,
        "write_operations": [],
    }
