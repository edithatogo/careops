"""Synthetic source drift/refusal cases; not a native connector test."""
import hashlib
import json
import unittest
from copy import deepcopy
from typing import cast

from reference.docusign_connector_contract import MAX_BYTES, compare_swagger, validate_intent


def blob_id(raw: bytes) -> str:
    return hashlib.sha1(f"blob {len(raw)}\0".encode() + raw, usedforsecurity=False).hexdigest()


def fixture() -> tuple[dict[str, object], dict[str, object]]:
    op = {"operationId": "FictionalRead", "parameters": [
        {"name": "accountId", "in": "path", "type": "string", "required": True},
        {"name": "top", "in": "query", "type": "integer"}],
        "responses": {"200": {"schema": {"type": "object"}}}}
    swagger: dict[str, object] = {"swagger": "2.0", "paths": {"/fictional/{accountId}": {"get": op}}}
    raw = json.dumps(swagger).encode()
    pin: dict[str, object] = {"swaggerBlob": blob_id(raw), "operations": [{
        "id": "FictionalRead", "method": "get", "path": "/fictional/{accountId}",
        "kind": "read", "trigger": None, "parameters": [
            {"name": "accountId", "in": "path", "type": "string", "required": True},
            {"name": "top", "in": "query", "type": "integer", "required": False}],
        "successResponses": {"200": "object"}}]}
    return swagger, pin


class ConnectorContractTests(unittest.TestCase):
    def test_exact_blob_and_used_projection(self) -> None:
        swagger, pin = fixture()
        result = compare_swagger(json.dumps(swagger).encode(), pin)
        self.assertEqual(result["outcome"], "pinned-match")
        self.assertFalse(result["nativeQualified"])

    def test_unreviewed_blob_even_if_same_operation_projection(self) -> None:
        swagger, pin = fixture()
        self.assertEqual(compare_swagger(json.dumps(swagger, indent=2).encode(), pin)["outcome"],
                         "unreviewed-blob")

    def test_deprecated_changed_or_missing_operation_refused(self) -> None:
        swagger, pin = fixture()
        for replacement in [{"get": {"operationId": "FictionalRead", "deprecated": True}},
                            {}, {"post": {"operationId": "FictionalRead"}}]:
            candidate = deepcopy(swagger)
            candidate["paths"] = {"/fictional/{accountId}": replacement}
            self.assertEqual(compare_swagger(json.dumps(candidate).encode(), pin)["outcome"],
                             "incompatible")

    def test_only_explicit_operations_with_documented_fields(self) -> None:
        _, pin = fixture()
        validate_intent(pin, "FictionalRead", {"accountId", "top"}, kind="read")
        for op, params, kind in [("FictionalRead", {"top"}, "read"),
                                  ("FictionalRead", {"accountId", "nextLink"}, "read"),
                                  ("Unknown", {"accountId"}, "read"),
                                  ("FictionalRead", {"accountId"}, "subscribe")]:
            with self.subTest(op=op, params=params), self.assertRaises(ValueError):
                validate_intent(pin, op, params, kind=kind)

    def test_ambiguous_json_refused(self) -> None:
        _, pin = fixture()
        with self.assertRaises(ValueError):
            compare_swagger(b'{"swagger":"2.0","paths":{},"paths":{}}', pin)

    def test_read_intent_cannot_be_granted_to_subscription_or_mutation(self) -> None:
        raw = json.dumps({"swagger": "2.0", "paths": {}}).encode()
        for method, trigger in [("post", None), ("get", "single"), ("post", "single")]:
            invalid: dict[str, object] = {"operations": [{"id": "FictionalRead", "kind": "read",
                                       "method": method, "trigger": trigger,
                                       "parameters": []}]}
            with self.subTest(method=method, trigger=trigger), self.assertRaises(ValueError):
                validate_intent(invalid, "FictionalRead", set(), kind="read")
            with self.assertRaises(ValueError):
                compare_swagger(raw, invalid)

    def test_subscription_intent_remains_separate_from_read_intent(self) -> None:
        profile: dict[str, object] = {"operations": [{"id": "FictionalSubscribe", "kind": "subscribe",
                                  "method": "post", "trigger": "single",
                                  "parameters": [{"name": "accountId", "required": True}]}]}
        validate_intent(profile, "FictionalSubscribe", {"accountId"}, kind="subscribe")
        with self.assertRaises(ValueError):
            validate_intent(profile, "FictionalSubscribe", {"accountId"}, kind="read")

    def test_invalid_top_level_swagger_and_bounded_input(self) -> None:
        _, pin = fixture()
        for raw in (b" " * (MAX_BYTES + 1), b"[]", b'{"swagger":"3.0"}',
                    b'{"swagger":"2.0","paths":null}',
                    b'{"swagger":"2.0","paths":{},"invalid":NaN}'):
            with self.subTest(size=len(raw)), self.assertRaises(ValueError):
                compare_swagger(raw, pin)

    def test_invalid_and_duplicate_path_operation_identities(self) -> None:
        _, pin = fixture()
        paths: list[object] = [
            {"/fictional": []},
            {"/fictional": {"get": []}},
            {"/fictional": {"get": {}}},
            {"/fictional": {"get": {"operationId": ""}}},
            {"/fictional": {"get": {"operationId": "Repeated"},
                            "post": {"operationId": "Repeated"}}},
        ]
        for candidate in paths:
            raw = json.dumps({"swagger": "2.0", "paths": candidate}).encode()
            with self.subTest(candidate=candidate), self.assertRaises(ValueError):
                compare_swagger(raw, pin)

    def test_invalid_selected_parameter_and_response_shapes(self) -> None:
        _, pin = fixture()
        operation: dict[str, object] = {
            "operationId": "FictionalRead", "parameters": [],
            "responses": {"200": {"schema": {"type": "object"}}},
        }
        field = {"name": "accountId", "in": "path", "type": "string"}
        changes: list[dict[str, object]] = [
            {"parameters": None}, {"responses": []}, {"parameters": [1]},
            {"parameters": [{"$ref": "#/parameters/Example"}]},
            {"parameters": [{"name": "accountId", "in": "path", "schema": []}]},
            {"parameters": [field, field]},
            {"responses": {"200": 1}},
            {"responses": {"200": {"$ref": "#/responses/Example"}}},
            {"responses": {"200": {"schema": []}}},
            {"responses": {"400": {}, "default": {}}},
            {"parameters": [{"name": "accountId", "in": "path"}]},
        ]
        for change in changes:
            raw = json.dumps({"swagger": "2.0", "paths": {
                "/fictional/{accountId}": {"get": {**operation, **change}},
            }}).encode()
            with self.subTest(change=change):
                self.assertEqual(compare_swagger(raw, pin)["outcome"], "incompatible")
        inherited = {"swagger": "2.0", "paths": {"/fictional/{accountId}": {
            "get": operation, "parameters": [field],
        }}}
        self.assertEqual(compare_swagger(json.dumps(inherited).encode(), pin)["outcome"],
                         "incompatible")

    def test_body_schema_and_response_reference_projection(self) -> None:
        raw = json.dumps({"swagger": "2.0", "paths": {"/fictional": {"post": {
            "operationId": "FictionalSubscribe", "x-ms-trigger": "single",
            "parameters": [
                {"name": "payload", "in": "body", "schema": {"type": "object"}},
                {"name": "model", "in": "body", "schema": {"$ref": "#/definitions/Model"}},
            ],
            "responses": {"201": {"schema": {"$ref": "#/definitions/Receipt"}}},
        }}}}).encode()
        profile: dict[str, object] = {"swaggerBlob": blob_id(raw), "operations": [{
            "id": "FictionalSubscribe", "kind": "subscribe", "method": "post",
            "path": "/fictional", "trigger": "single",
            "parameters": [
                {"name": "model", "in": "body", "type": "#/definitions/Model",
                 "required": False},
                {"name": "payload", "in": "body", "type": "object", "required": False},
            ],
            "successResponses": {"201": "#/definitions/Receipt"},
        }]}
        self.assertEqual(compare_swagger(raw, profile)["outcome"], "pinned-match")

    def test_malformed_profiles_and_invalid_intent_kind(self) -> None:
        _, pin = fixture()
        operations = cast(list[dict[str, object]], pin["operations"])
        for invalid in (None, [], [None], [{"id": ""}], [operations[0], operations[0]]):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                validate_intent({"operations": invalid}, "FictionalRead", set(), kind="read")
        with self.assertRaises(ValueError):
            validate_intent(pin, "FictionalRead", {"accountId"}, kind="write")
