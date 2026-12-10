# SPDX-License-Identifier: Apache-2.0
"""Compare used connector operations against a reviewed Swagger 2.0 projection.

Offline only: a changed source blob is unreviewed even when selected operation
signatures match. This is not full schema compatibility, native WDL validation,
licence enforcement, authorization, or proof of installed connector behavior.
"""
import hashlib
import json
from typing import Any, Never, cast

MAX_BYTES = 2 * 1024 * 1024
HTTP_METHODS = frozenset({"get", "post", "put", "patch", "delete", "head", "options"})


def _unique(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON property")
        result[key] = value
    return result


def _invalid_constant(_: str) -> Never:
    raise ValueError("Non-JSON numeric constant")


def _read(raw: bytes) -> dict[str, Any]:
    if len(raw) > MAX_BYTES:
        raise ValueError("Connector contract exceeds offline size bound")
    value = json.loads(raw, object_pairs_hook=_unique, parse_constant=_invalid_constant)
    if not isinstance(value, dict) or value.get("swagger") != "2.0":
        raise ValueError("Expected a Swagger 2.0 object")
    return cast(dict[str, Any], value)


def _operation_index(swagger: dict[str, Any]) -> dict[str, tuple[str, str, dict[str, Any]]]:
    paths = swagger.get("paths")
    if not isinstance(paths, dict):
        raise ValueError("Missing Swagger paths")
    index: dict[str, tuple[str, str, dict[str, Any]]] = {}
    for path, methods in paths.items():
        if not isinstance(methods, dict):
            raise ValueError("Invalid path item")
        for method, operation in methods.items():
            if method not in HTTP_METHODS:
                continue
            if not isinstance(operation, dict):
                raise ValueError("Invalid operation")
            identifier = operation.get("operationId")
            if not isinstance(identifier, str) or not identifier or identifier in index:
                raise ValueError("Missing or duplicate operation identity")
            # The reviewed connector currently uses operation-local parameters.
            # Do not silently ignore inherited parameters on a changed candidate.
            if methods.get("parameters"):
                operation = {**operation, "_inheritedParameters": True}
            index[identifier] = (method, path, operation)
    return index


def _signature(method: str, path: str, operation: dict[str, Any]) -> dict[str, Any]:
    if operation.get("deprecated") or operation.get("_inheritedParameters"):
        raise ValueError("Deprecated or unsupported operation shape")
    parameters = operation.get("parameters", [])
    responses = operation.get("responses", {})
    if not isinstance(parameters, list) or not isinstance(responses, dict):
        raise ValueError("Unsupported parameter or response shape")
    projected = []
    for parameter in parameters:
        if not isinstance(parameter, dict) or "$ref" in parameter:
            raise ValueError("Referenced parameter requires separate qualification")
        schema = parameter.get("schema", {})
        if not isinstance(schema, dict):
            raise ValueError("Unsupported parameter schema")
        projected.append({"name": parameter["name"], "in": parameter["in"],
                          "required": parameter.get("required") is True,
                          "type": parameter.get("type") or schema.get("type")
                          or schema.get("$ref") or "unspecified"})
    if len({(p["name"], p["in"]) for p in projected}) != len(projected):
        raise ValueError("Duplicate parameter identity")
    success = {}
    for code, response in responses.items():
        if code.isdigit() and 200 <= int(code) < 300:
            if not isinstance(response, dict) or "$ref" in response:
                raise ValueError("Referenced response requires separate qualification")
            schema = response.get("schema", {})
            if not isinstance(schema, dict):
                raise ValueError("Unsupported response schema")
            success[code] = schema.get("$ref") or schema.get("type")
    return {"method": method, "path": path, "trigger": operation.get("x-ms-trigger"),
            "parameters": sorted(projected, key=lambda p: (p["in"], p["name"])),
            "successResponses": success}


def _profile_operations(profile: dict[str, object]) -> list[dict[str, Any]]:
    values = profile.get("operations")
    if not isinstance(values, list) or not values or not all(isinstance(v, dict) for v in values):
        raise ValueError("Operation profile required")
    operations = cast(list[dict[str, Any]], values)
    identifiers = [op.get("id") for op in operations]
    if not all(isinstance(x, str) and x for x in identifiers) or len(set(identifiers)) != len(identifiers):
        raise ValueError("Invalid operation profile identities")
    for op in operations:
        if (op.get("kind"), op.get("method"), op.get("trigger")) not in (
                ("read", "get", None), ("subscribe", "post", "single")):
            raise ValueError("Operation kind conflicts with method or trigger")
    return operations


def compare_swagger(raw: bytes, profile: dict[str, object]) -> dict[str, object]:
    """Report exact source match, incompatible projection, or unreviewed drift."""
    index = _operation_index(_read(raw))
    operations = _profile_operations(profile)
    incompatible: list[str] = []
    for expected in operations:
        identifier = expected["id"]
        try:
            actual = _signature(*index[identifier])
            baseline = {name: expected[name] for name in
                        ("method", "path", "trigger", "parameters", "successResponses")}
            baseline["parameters"] = sorted(baseline["parameters"],
                                            key=lambda p: (p["in"], p["name"]))
            if actual != baseline:
                incompatible.append(identifier)
        except (KeyError, ValueError, TypeError):
            incompatible.append(identifier)
    # Git object identity, not a cryptographic authenticity claim.
    blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw, usedforsecurity=False).hexdigest()
    outcome = ("incompatible" if incompatible else "pinned-match"
               if blob == profile.get("swaggerBlob") else "unreviewed-blob")
    return {"outcome": outcome, "observedGitBlob": blob,
            "incompatibleOperations": sorted(incompatible), "nativeQualified": False}


def validate_intent(profile: dict[str, object], operation_id: str, parameters: set[str],
                    *, kind: str) -> None:
    """Reject unknown, wrong-kind, extra-field and missing-required operation intents."""
    operations = [op for op in _profile_operations(profile) if op["id"] == operation_id]
    if len(operations) != 1 or kind not in {"read", "subscribe"} or operations[0].get("kind") != kind:
        raise ValueError("Operation is outside the selected intent profile")
    fields = operations[0]["parameters"]
    allowed = {field["name"] for field in fields}
    required = {field["name"] for field in fields if field["required"]}
    if not required.issubset(parameters) or not parameters.issubset(allowed):
        raise ValueError("Operation parameters do not match the reviewed profile")
