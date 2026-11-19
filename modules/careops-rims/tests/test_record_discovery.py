"""Source discovery keeps closed/unreviewed facts without confirmed admission.
SPDX-License-Identifier: Apache-2.0
"""
import base64
import copy
import unittest
from scripts.grants_qld_qgip_api import build_discovery_catalogue, build_review_queue, PACKAGE_ID, RESOURCE_ID
from scripts.prepare_record_discovery import prepare
from scripts.deploy_report_definition import fingerprint, parts
from scripts.prepare_record_discovery_report import prepare as prepare_report
import json


def fixture():
    return dict(package={'id': PACKAGE_ID, 'license_id': 'CC-BY-3.0'},
                resource={'id': RESOURCE_ID, 'package_id': PACKAGE_ID, 'last_modified': '2026-02-11T00:00:00Z'},
                pages=[{'total': 3, 'total_was_estimated': False, 'offset': 0,
                        'records': [{'Service ID': key, 'Program title': 'Fictional '+key,
                                     'Status': status, 'Assistance type1': assistance}
                                    for key, status, assistance in [('1', 'Open', 'Grant'), ('2', 'Closed', 'Grant'), ('3', 'Open', 'Loan')]]}],
                retrieved_at='2026-11-05T00:00:00Z')


class RecordDiscoveryTests(unittest.TestCase):
    def test_closed_and_open_searchable_without_review_or_freshness_promotion(self):
        args = fixture()
        old = build_review_queue(**args)
        result = build_discovery_catalogue(**args)
        self.assertEqual([r['SourceID'] for r in old['records']], ['1'])
        self.assertEqual([r['SourceID'] for r in result['records']], ['1', '2'])
        self.assertFalse(result['canonical_admission'])
        self.assertFalse(result['current_availability_verified'])
        self.assertTrue(all(r['ReviewStatus'] == 'Needs Review' for r in result['records']))
        self.assertEqual(result['raw_source'], old['raw_source'])

    def test_incomplete_acquisition_and_duplicate_closed_ids_rejected(self):
        args = fixture()
        args['pages'][0]['total'] = 4
        with self.assertRaises(ValueError):
            build_discovery_catalogue(**args)
        args = fixture()
        args['pages'][0]['records'][1]['Service ID'] = '1'
        with self.assertRaises(ValueError):
            build_discovery_catalogue(**args)

    def test_model_preimage_protects_confirmed_tables_and_all_existing_parts(self):
        paths = ['definition/model.tmdl', 'definition/expressions.tmdl',
                 'definition/tables/Publication.tmdl', 'definition/tables/Grants Registry.tmdl',
                 'definition/tables/DORA Activity Registry.tmdl', 'definition/tables/ProjectOutputBridge.tmdl',
                 'definition/relationships.tmdl']
        model = {'definition': {'format': 'TMDL', 'parts': [dict(path=p, payloadType='InlineBase64',
                  payload=base64.b64encode(('fixture '+p).encode()).decode()) for p in paths]}}
        target = dict(listUrl="https://example.sharepoint.com/sites/test/_api/web/lists(guid'00000000-0000-4000-8000-000000000001')",
                      itemId=1, journalField='RelevanceJournal', projectionField='RelevanceProjection')
        args = dict(expected_sha256=fingerprint(model), relevance_target=target,
                    assertions_target={'site': 'https://example.sharepoint.com/sites/test', 'list_id': '00000000-0000-4000-8000-000000000002'},
                    qgip_rows=build_discovery_catalogue(**fixture())['records'])
        before = copy.deepcopy(model)
        packet = prepare(model, **args)
        self.assertEqual(model, before)
        changed = set(packet['changed_paths'])
        for path, payload in parts(model).items():
            if path not in changed:
                self.assertEqual(parts(packet['candidate'])[path], payload)
        self.assertEqual(packet['recovery'], before)
        self.assertFalse(packet['native_acceptance'])
        # A discovery page may filter relevance; it must not filter review or
        # rewrite existing confirmed/report content to make records appear.
        def part(path, value):
            return dict(path=path, payloadType='InlineBase64', payload=base64.b64encode(json.dumps(value).encode()).decode())
        report = {'definition': {'format': 'PBIR', 'parts': [
            part('definition/pages/pages.json', {'pageOrder': ['Existing'], 'activePageName': 'Existing'}),
            part('definition/pages/Existing/page.json', {'name': 'Existing'}),
            *[part('definition/pages/Existing/visuals/'+kind+'/visual.json', {'name': kind, 'visual': {'visualType': kind}})
              for kind in ('textbox', 'tableEx', 'slicer')]]}}
        rp = prepare_report(report, expected_sha256=fingerprint(report), model_packet=packet)
        for path, payload in parts(report).items():
            if path != 'definition/pages/pages.json':
                self.assertEqual(parts(rp['candidate'])[path], payload)
        page = json.loads(parts(rp['candidate'])['definition/pages/SourceDiscovery/page.json'])
        self.assertEqual(page['filterConfig']['filters'][0]['field']['Column']['Property'], 'RelevanceState')
        self.assertEqual(json.loads(parts(rp['candidate'])['definition/pages/pages.json'])['activePageName'], 'Existing')
        self.assertFalse(rp['native_acceptance'])
        args['expected_sha256'] = '0'*64
        with self.assertRaises(ValueError):
            prepare(model, **args)
