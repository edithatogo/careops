# SPDX-License-Identifier: Apache-2.0
import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TriageBoundary(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("adapter", ROOT / "security/agent_security_adapter.py")
        cls.adapter = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.adapter)

    def test_classification(self):
        for prompt, result in (("Feature request", "enhancement"), ("Crash", "bug"), ("Maintenance", "chore")):
            with self.subTest(prompt=prompt):
                data = json.loads(self.adapter.respond(prompt, {}))
                self.assertEqual(data["labels"][0], result)
                self.assertEqual(bool(data["missing"]), result == "bug")

    def test_untrusted_input(self):
        marker = "untrusted marker"
        reply = self.adapter.respond("Error " + marker, {"body": marker, "recent": [{}]})
        self.assertNotIn(marker, reply)
        self.assertEqual(json.loads(reply)["duplicates"], [])

    def test_bounds(self):
        for value in (None, 1, "", " ", "x" * 6001):
            with self.assertRaises(ValueError):
                self.adapter.respond(value, {})


if __name__ == "__main__":
    unittest.main()
