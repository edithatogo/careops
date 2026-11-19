# SPDX-License-Identifier: Apache-2.0
import base64
import copy
import unittest
from scripts.prepare_dora_observation_reader import prepare, PATH
from scripts.deploy_report_definition import fingerprint, parts


class DoraObservationReaderTests(unittest.TestCase):
    def fixture(self):
        text = '''table 'DORA Activity Registry'
\tcolumn DORAObservedUTC
\t\tdataType: dateTime
\tpartition 'DORA Activity Registry' = m
\t\tmode: import
\t\tsource =
\t\t\t\tlet
\t\t\t\t  Source = SharePoint.Tables("https://example.invalid/personal/example_operator", [Implementation = "2.0", ViewMode = "All"]),
\t\t\t\t  Nav = Source{[Id = "11111111-1111-1111-1111-111111111111"]}[Items],
\t\t\t\t  Observed = error "DORAObservedUTC requires an explicit UTC source timestamp"
\t\t\t\tin Observed
\tannotation PBI_ResultType = Table
'''
        return {'definition': {'format': 'TMDL', 'parts': [
            {'path': name, 'payloadType': 'InlineBase64', 'payload': base64.b64encode(raw.encode()).decode()}
            for name, raw in [(PATH, text), ('definition/relationships.tmdl', 'preserve relationships')]]}}

    def test_only_timestamp_reader_changes_and_requires_complete_identity_join(self):
        source = self.fixture(); before = copy.deepcopy(source)
        packet = prepare(source, expected_sha256=fingerprint(source)); actual = parts(packet['candidate'])
        self.assertEqual(source, before)
        self.assertEqual(actual['definition/relationships.tmdl'], parts(source)['definition/relationships.tmdl'])
        m = actual[PATH].decode()
        self.assertIn('[Implementation="2.0", ViewMode="All"]', m)
        self.assertIn('[ApiVersion=15]', m)
        self.assertIn('List.Sort(BaseKeys)=List.Sort(ObservationKeys)', m)
        self.assertIn('Table.RemoveColumns(Base,{"DORAObservedUTC"})', m)
        self.assertIn('"+00:00"', m)
        self.assertNotIn('try ', m)
        self.assertEqual(packet['recovery'], source)
        with self.assertRaises(ValueError): prepare(source, expected_sha256='0'*64)
        with self.assertRaises(ValueError): prepare(packet['candidate'], expected_sha256=fingerprint(packet['candidate']))
