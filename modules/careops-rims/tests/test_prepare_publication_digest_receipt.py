from copy import deepcopy
from datetime import UTC, datetime
import unittest

from scripts.prepare_publication_digest_receipt import (
    ANCHOR, FORMAT, FRESHNESS, GUARD, PARSER, READER, prepare,
)


class PublicationDigestReceiptTest(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 11, 19, 12, tzinfo=UTC)
        self.model = "00000000-0000-4000-8000-000000000001"
        self.receipt = {
            "format": FORMAT, "generation": "200CU10", "manifest_sha256": "a" * 64,
            "definition_sha256": "b" * 64, "model_id": self.model,
            "request_id": "00000000-0000-4000-8000-000000000002",
            "source_acquired_at": "2026-11-19T01:30:00Z", "snapshot_as_of": "2026-11-19T02:00:00Z",
            "canonical_count": 100, "retained_count": 80, "email_delivery": False,
        }
        self.definition = {
            "triggers": {"manual": {"type": "Request"}},
            "actions": {
                READER: {
                    "inputs": {
                        "host": {"operationId": "GetFileContentByPath", "connectionName": "existing"},
                        "parameters": {
                            "path": "/Library/Archive/pubmed-acquisition-100CU10/"
                                    "publication-admission-receipt-00000000-0000-4000-8000-000000000003.json",
                        },
                    },
                },
                ANCHOR: {"runAfter": {READER: ["Succeeded"]}},
                FRESHNESS: {"runAfter": {ANCHOR: ["Succeeded"]}, "inputs": "UNKNOWN"},
                "Parse_digest_delivery_inputs": {
                    "runAfter": {FRESHNESS: ["Succeeded"]},
                    "inputs": {"content": {"sendAuthorityQualified": False}},
                },
            },
        }
        for name in ("Run_digest_source_superset_query", "Run_publication_model_freshness_query"):
            self.definition["actions"][name] = {
                "runAfter": {ANCHOR: ["Succeeded"]}, "inputs": {"parameters": {"datasetid": self.model}},
            }

    def test_reads_expected_receipt_before_queries_and_preserves_delivery(self):
        before = deepcopy(self.definition)
        result = prepare(self.definition, self.receipt, as_of=self.now)
        actions = result["actions"]
        self.assertEqual(self.definition, before)
        self.assertTrue(actions[READER]["inputs"]["parameters"]["path"].endswith(
            "200CU10/publication-admission-receipt-" + self.receipt["request_id"] + ".json"
        ))
        self.assertEqual(actions[PARSER]["runAfter"], {READER: ["Succeeded"]})
        self.assertEqual(actions[GUARD]["runAfter"], {PARSER: ["Succeeded"]})
        self.assertEqual(actions[ANCHOR]["runAfter"], {GUARD: ["Succeeded"]})
        self.assertIn(f"outputs('{GUARD}')", actions[FRESHNESS]["inputs"])
        self.assertIn("addHours(utcNow(),-24)", actions[GUARD]["inputs"])
        self.assertIn("int('RIMS_PUBLICATION_ADMISSION_RECEIPT_INVALID')", actions[GUARD]["inputs"])
        self.assertEqual(actions["Parse_digest_delivery_inputs"], before["actions"]["Parse_digest_delivery_inputs"])
        self.assertEqual(prepare(result, self.receipt, as_of=self.now), result)

    def test_refuses_stale_wrong_model_or_email_enabled_receipts(self):
        for fields in (
            {"source_acquired_at": "2026-11-18T01:00:00Z"},
            {"snapshot_as_of": "2026-11-20T01:00:00Z"},
            {"model_id": self.receipt["request_id"]},
            {"email_delivery": True},
        ):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                prepare(self.definition, self.receipt | fields, as_of=self.now)

    def test_refuses_a_second_entry_point_or_enabled_delivery(self):
        for name, action in (
            ("Another_root", {"runAfter": {}}),
            ("Parse_digest_delivery_inputs", {
                "runAfter": {ANCHOR: ["Succeeded"]}, "inputs": {"content": {"sendAuthorityQualified": True}},
            }),
        ):
            with self.subTest(name=name), self.assertRaises(ValueError):
                working = deepcopy(self.definition)
                working["actions"][name] = action
                prepare(working, self.receipt, as_of=self.now)
