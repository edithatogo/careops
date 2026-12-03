# SPDX-License-Identifier: Apache-2.0
import base64
import copy
import unittest
from scripts.prepare_ardc_activity_reader import prepare, PATH, DISCOVERY
from scripts.deploy_report_definition import parts, fingerprint


class ActivityReaderTests(unittest.TestCase):
    def fixture(self):
        texts = {'definition/model.tmdl': 'model Model\nref table Publication\n',
                 'definition/relationships.tmdl': 'unchanged relationships',
                 'definition/tables/Publication.tmdl': 'unchanged canonical publications',
                 DISCOVERY: 'table DiscoveryRecords\n\tpartition DiscoveryRecords = m\n\t\tsource =\n\t\t\tCombined = Table.Buffer(Table.Combine({Grants,Activities,Publications,Assertions,QGIP})),\n\t\t\tPreservedRelevance = "same journal and decisions"\n'}
        model = {'definition': {'format': 'TMDL', 'parts': [{'path': p, 'payloadType': 'InlineBase64', 'payload': base64.b64encode(s.encode()).decode()} for p, s in texts.items()]}}
        target = {'site': 'https://example.sharepoint.com/personal/example_operator', 'parent': '/Documents/Fictional archive', 'child': 'ardc-activity-observations-'+'a'*12+'-'+'b'*12}
        manifest = {'format': 'rims-ardc-activity-observations-v1', 'records': 73731,
                    'files': [{'name': f'ardc-activity-observations-{i:03}.json', 'rows': 1000, 'bytes': 100, 'sha256': 'a'*64} for i in range(74)],
                    'native_admission': False, 'source_key_sha256': 'b'*64}
        return model, target, manifest

    def test_preserves_canonical_consumers_and_relevance_and_keeps_source_truth_separate(self):
        model, target, manifest = self.fixture(); old = copy.deepcopy(model)
        profile = {'archiveSite': target['site'], 'archiveFolder': target['parent']}
        packet = prepare(model, expected_sha256=fingerprint(model), target=target, manifest=manifest, profile=profile)
        after = parts(packet['candidate']); self.assertEqual(model, old)
        for p in ['definition/relationships.tmdl', 'definition/tables/Publication.tmdl']:
            self.assertEqual(after[p], parts(old)[p])
        text = after[PATH].decode()
        self.assertIn('Marker[complete]=true', text)
        self.assertIn('List.Sort(Actual[Name])=List.Sort(Names)', text)
        self.assertIn('R[AffiliationConfirmed]=false', text)
        self.assertNotIn('RegistryObjectXML', text)
        self.assertIn('same journal and decisions', after[DISCOVERY].decode())
        self.assertIn('"ardc-activities", "SourceKey"', after[DISCOVERY].decode())
        self.assertEqual(packet['recovery'], model)
        with self.assertRaises(ValueError): prepare(model, expected_sha256='0'*64, target=target, manifest=manifest, profile=profile)
        with self.assertRaises(ValueError): prepare(packet['candidate'], expected_sha256=fingerprint(packet['candidate']), target=target, manifest=manifest, profile=profile)
        for changed in ({**profile, 'archiveFolder': '/Documents/Other'}, {**profile, 'archiveSite': 'https://example.sharepoint.com/personal/dev'}, {}):
            with self.subTest(profile=changed), self.assertRaises(ValueError):
                prepare(model, expected_sha256=fingerprint(model), target=target, manifest=manifest, profile=changed)
        for parent in ('/Documents/../Other', "/Documents/O'Brien", '/Documents/a%2Fb'):
            unsafe={**target,'parent':parent}
            with self.subTest(parent=parent), self.assertRaises(ValueError):
                prepare(model, expected_sha256=fingerprint(model), target=unsafe, manifest=manifest, profile={**profile,'archiveFolder':parent})
