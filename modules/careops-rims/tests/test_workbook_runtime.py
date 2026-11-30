"""Keep direct runtime pins and XML entity protection effective in clean installs."""
import importlib.metadata
import os
from pathlib import Path
import re
import subprocess
import sys
import unittest


class WorkbookRuntimeTests(unittest.TestCase):
    def test_runtime_input_lock_and_installed_versions_agree(self):
        root = Path(__file__).resolve().parents[1]
        inputs = dict(re.findall(r'^([\w-]+)==([^\s]+)$', (root / 'requirements-runtime.txt').read_text(), re.M))
        locked = dict(re.findall(r'^([\w-]+)==([^\s]+)', (root / 'requirements-runtime.lock').read_text(), re.M))
        self.assertTrue(inputs)
        for name, version in inputs.items():
            self.assertEqual(locked.get(name), version, name)
        for name, version in locked.items():
            self.assertEqual(importlib.metadata.version(name), version, name)

    def test_workbook_xml_reader_rejects_entity_expansion(self):
        from scripts.workbook_security import require_safe_openpyxl
        require_safe_openpyxl()
        from defusedxml.common import EntitiesForbidden
        from openpyxl.xml import DEFUSEDXML
        from openpyxl.xml.functions import fromstring
        self.assertTrue(DEFUSEDXML)
        document = b'<!DOCTYPE x [<!ENTITY expanded "untrusted">]><x>&expanded;</x>'
        with self.assertRaises(EntitiesForbidden):
            fromstring(document)

    def test_unsafe_or_preimported_parser_is_refused(self):
        root = Path(__file__).resolve().parents[1]
        cases = [
            ({'OPENPYXL_LXML': 'True', 'OPENPYXL_DEFUSEDXML': 'True'},
             'import openpyxl\nfrom scripts.workbook_security import require_safe_openpyxl\nrequire_safe_openpyxl()'),
            ({'OPENPYXL_LXML': 'False', 'OPENPYXL_DEFUSEDXML': 'False'},
             'from scripts.workbook_security import require_safe_openpyxl\nrequire_safe_openpyxl()'),
        ]
        for settings, code in cases:
            with self.subTest(settings=settings):
                result = subprocess.run([sys.executable, '-c', code], cwd=root,
                                        env={**os.environ, **settings}, text=True,
                                        capture_output=True, timeout=10, check=False)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn('openpyxl', result.stderr)
