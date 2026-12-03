"""Synthetic source drift/refusal cases; not a native connector test."""
import hashlib
import json
import unittest
from copy import deepcopy

from reference.docusign_connector_contract import compare_swagger, validate_intent


def blob_id(raw: bytes) -> str:
    return hashlib.sha1(f"blob {len(raw)}\0".encode() + raw, usedforsecurity=False).hexdigest()


def fixture() -> tuple[dict[str, object], dict[str, object]]:
    op = {"operationId": "FictionalRead", "parameters": [
        {"name": "accountId", "in": "path", "type": "string", "required": True},
        {"name": "top", "in": "query", "type": "integer"}],
        "responses": {"200": {"schema": {"type": "object"}}}}
    swagger = {"swagger": "2.0", "paths": {"/fictional/{accountId}": {"get": op}}}
    raw = json.dumps(swagger).encode()
    pin = {"swaggerBlob": blob_id(raw), "operations": [{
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
            invalid = {"operations": [{"id": "FictionalRead", "kind": "read",
                                       "method": method, "trigger": trigger,
                                       "parameters": []}]}
            with self.subTest(method=method, trigger=trigger), self.assertRaises(ValueError):
                validate_intent(invalid, "FictionalRead", set(), kind="read")
            with self.assertRaises(ValueError):
                compare_swagger(raw, invalid)

    def test_subscription_intent_remains_separate_from_read_intent(self) -> None:
        profile = {"operations": [{"id": "FictionalSubscribe", "kind": "subscribe",
                                  "method": "post", "trigger": "single",
                                  "parameters": [{"name": "accountId", "required": True}]}]}
        validate_intent(profile, "FictionalSubscribe", {"accountId"}, kind="subscribe")
        with self.assertRaises(ValueError):
            validate_intent(profile, "FictionalSubscribe", {"accountId"}, kind="read")
