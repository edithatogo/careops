"""Offline checks for isolated mirror solution identities and draft flow source."""

import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from defusedxml import ElementTree as SafeET
from xml.etree.ElementTree import Element, ElementTree, SubElement, register_namespace, tostring

from selection_sheet import build as staff, mirror_build as mirror


class MirrorPackageTest(unittest.TestCase):
    def test_distinct_unbound_inactive_solution_source(self):
        self.assertNotEqual(mirror.SOLUTION, staff.SOLUTION)
        self.assertNotEqual(mirror.FLOW_ID, staff.FLOW_ID)
        self.assertTrue(set(mirror.REFERENCES.values()).isdisjoint(staff.REFERENCES.values()))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            mirror.source(root)
            payload = json.loads((root / "Workflows" / mirror.WF_FILENAME).read_text())
            self.assertEqual(payload, mirror.flow_payload())
            meta = SafeET.parse(root / "Workflows" / (mirror.WF_FILENAME + ".data.xml"))
            self.assertEqual((meta.findtext("StateCode"), meta.findtext("StatusCode")), ("0", "1"))
            refs = payload["properties"]["connectionReferences"]
            self.assertTrue(all(ref["runtimeSource"] == "embedded" for ref in refs.values()))
            wdl = payload["properties"]["definition"]
            self.assertEqual(wdl["triggers"]["Scheduled_refresh"]["recurrence"], {"frequency": "Minute", "interval": 15})
            self.assertEqual(wdl["parameters"]["Workbook mirror configuration (jmow_WorkbookMirrorConfig)"]["metadata"]["schemaName"], mirror.VARIABLE)
            serialized = json.dumps(wdl)
            for prohibited in ("HttpRequest", "SendEmail", "review", "ApplicationRef"):
                self.assertNotIn(prohibited, serialized)

    def test_private_map_fingerprint_and_output_boundary(self):
        headers = [f"fictional {i}" for i in range(119)]
        digest = hashlib.sha256(json.dumps(headers, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()
        metadata = {"kind": "workbook-table-header-metadata-only", "table": "Table5", "headerCount": 119,
                    "applicantRowsRead": False, "headerSha256": digest, "headers": headers}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            source = root / "map.json"
            source.write_text(json.dumps(metadata))
            self.assertEqual(mirror.private_headers(source, digest), headers)
            metadata["headers"][0] = "tampered"
            source.write_text(json.dumps(metadata))
            with self.assertRaises(ValueError):
                mirror.private_headers(source, digest)
            with patch.object(mirror, "PRIVATE_ROOT", root):
                self.assertEqual(mirror.require_private_output(root / "release"), root / "release")
                with self.assertRaises(ValueError):
                    mirror.require_private_output(root.parent / "outside")
                (root / "link").symlink_to(root.parent)
                with self.assertRaises(ValueError):
                    mirror.require_private_output(root / "link" / "outside")


if __name__ == "__main__":
    unittest.main()
