# SPDX-License-Identifier: Apache-2.0
import copy
import json
import unittest
from scripts.prepare_crossref_observation_page import prepare, PAGE
from scripts.deploy_report_definition import fingerprint, parts
from tests.test_prepare_dashboard_overview import fixture


class CrossrefPageTests(unittest.TestCase):
    def test_original_pages_binding_and_active_page_preserved(self):
        source = fixture(); old = copy.deepcopy(source); original = parts(source)
        packet = prepare(source, expected_sha256=fingerprint(source)); new = parts(packet['candidate'])
        self.assertEqual(source, old)
        for path, raw in original.items():
            if path != 'definition/pages/pages.json': self.assertEqual(new[path], raw)
        before = json.loads(original['definition/pages/pages.json']); after = json.loads(new['definition/pages/pages.json'])
        self.assertEqual(after['pageOrder'], before['pageOrder'] + [PAGE])
        self.assertEqual(after['activePageName'], before['activePageName'])
        self.assertEqual(len(new), len(original) + 5)
        with self.assertRaises(ValueError): prepare(source, expected_sha256='0'*64)
        with self.assertRaises(ValueError): prepare(packet['candidate'], expected_sha256=fingerprint(packet['candidate']))
