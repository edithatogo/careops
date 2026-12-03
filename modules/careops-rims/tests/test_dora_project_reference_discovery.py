# SPDX-License-Identifier: Apache-2.0
import base64
import unittest
from scripts.prepare_dora_project_reference_discovery import prepare, PATH
from scripts.deploy_report_definition import parts, fingerprint


class ProjectReferenceDiscoveryTests(unittest.TestCase):
    def test_only_discovery_changes_and_source_scope_does_not_confirm_canonical_links(self):
        text = 'table DiscoveryRecords\n\tpartition DiscoveryRecords = m\n\t\tsource =\n\t\t\tCombined = Table.Buffer(Table.Combine({Grants,Activities,Publications,Assertions,QGIP,ARDCTyped})),\n\t\t\tRelevance = "preserved decisions"'
        model = {'definition': {'format': 'TMDL', 'parts': [
            {'path': p, 'payloadType': 'InlineBase64', 'payload': base64.b64encode(raw.encode()).decode()}
            for p, raw in [(PATH, text), ('definition/relationships.tmdl', 'unchanged canonical bridges')]]}}
        packet = prepare(model, expected_sha256=fingerprint(model)); after = parts(packet['candidate'])
        self.assertEqual(after['definition/relationships.tmdl'], parts(model)['definition/relationships.tmdl'])
        m = after[PATH].decode()
        self.assertIn('RecordScope="dora-project-links",RecordKey=Activity', m)
        self.assertIn('Resource & ":" & P', m)
        self.assertIn('ReviewStatus="Candidate"', m)
        self.assertIn('preserved decisions', m)
        self.assertNotIn('PI Email', m)
        self.assertNotIn('"reviewed"', m)
        self.assertEqual(packet['recovery'], model)
        with self.assertRaises(ValueError): prepare(model, expected_sha256='0'*64)
        with self.assertRaises(ValueError): prepare(packet['candidate'], expected_sha256=fingerprint(packet['candidate']))
