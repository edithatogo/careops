"""Fictional checks for bronze identity, preservation and incomplete status."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from ppg_bronze_myhospitals import prepare
from ppg_bronze_intake_flow import build
from ppg_bronze_myh0001_intake_flow import build as build_myh0001
from ppg_bronze_myhospitals_flow import build_for

CONTRACT = json.loads((Path(__file__).resolve().parents[1] / 'config/bronze/aihw_myh0010.json').read_text())


def source():
    return {'result': [{'caveats': ['fictional caveat'], 'data_set_id': 1, 'group_number': None,
        'lower_value': None, 'measure_code': 'MYH0010', 'peer_group_summary': None,
        'proxy_reporting_unit_summary': None, 'reported_measure_code': 'FICTIONAL',
        'reporting_unit_summary': {'reporting_unit_code': '001', 'reporting_unit_name': 'Fictional',
          'reporting_unit_type': {'reporting_unit_type_code': 'H', 'reporting_unit_type_name': 'Hospital'}},
        'suppressions': ['suppressed'], 'upper_value': None, 'value': None}],
        'version_information': {'api_version': 'fictional', 'data_version': 1,
            'date_uploaded': '2026-01-01', 'requested_time_stamp': '2026-01-01T00:00:00Z'}}


class BronzeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)

    def run_capture(self, payload, contract=CONTRACT):
        return prepare(contract, json.dumps(payload).encode(), self.temp.name)

    def test_lossless_source_and_pending_native_status(self):
        payload = source()
        result = self.run_capture(payload)
        manifest = json.loads(Path(result['manifest']).read_text())
        row = json.loads((Path(result['manifest']).parent / 'sharepoint-rows.jsonl').read_text())
        self.assertEqual(json.loads(row['SourceRecordJson']), payload['result'][0])
        self.assertEqual(row['ReportingUnitCode'], '001')
        self.assertEqual(row['ValueJson'], 'null')
        self.assertFalse(manifest['native_verified'])
        self.assertFalse(manifest['checkpoint_advanced'])

    def test_timestamp_only_change_is_replay(self):
        payload = source(); first = self.run_capture(payload)
        payload['version_information']['requested_time_stamp'] = '2026-02-01T00:00:00Z'
        second = self.run_capture(payload)
        self.assertEqual(first['batch_id'], second['batch_id'])
        self.assertTrue(second['replayed'])
        self.assertNotEqual(first['new_capture'], second['new_capture'])

    def test_changed_source_retains_previous_batch(self):
        payload = source(); first = self.run_capture(payload)
        payload['result'][0]['value'] = 0
        second = self.run_capture(payload)
        self.assertNotEqual(first['batch_id'], second['batch_id'])
        self.assertTrue(Path(first['manifest']).exists())

    def test_source_revision_retains_prior_batch_and_key(self):
        payload = source(); first = self.run_capture(payload)
        payload['version_information']['data_version'] = 2
        second = self.run_capture(payload)
        self.assertNotEqual(first['batch_id'], second['batch_id'])
        prior = json.loads((Path(first['manifest']).parent / 'sharepoint-rows.jsonl').read_text())
        revised = json.loads((Path(second['manifest']).parent / 'sharepoint-rows.jsonl').read_text())
        self.assertEqual(prior['SourceKey'], revised['SourceKey'])
        self.assertNotEqual(prior['ObservationKey'], revised['ObservationKey'])
        self.assertTrue(Path(first['manifest']).exists())

    def test_truncation_and_unqualified_pagination_remain_captured_not_prepared(self):
        raw = json.dumps(source()).encode()[:-1]
        with self.assertRaises(ValueError): prepare(CONTRACT, raw, self.temp.name)
        payload = source(); payload['next_page'] = 'fictional-next'
        with self.assertRaisesRegex(ValueError, 'envelope'): self.run_capture(payload)
        root = Path(self.temp.name) / CONTRACT['dataset_id']
        self.assertEqual(len(list((root / 'captures').glob('*.json'))), 2)
        self.assertFalse((root / 'batches').exists())

    def test_duplicate_and_schema_drift_refused(self):
        payload = source(); payload['result'].append(copy.deepcopy(payload['result'][0]))
        with self.assertRaisesRegex(ValueError, 'Duplicate'): self.run_capture(payload)
        payload = source(); payload['result'][0]['extra'] = 'new'
        with self.assertRaisesRegex(ValueError, 'Schema drift'): self.run_capture(payload)

    def test_numeric_precision_failure_keeps_original_without_batch(self):
        raw = json.dumps(source()).replace('"value": null', '"value": 0.1234567890123456789').encode()
        with self.assertRaisesRegex(ValueError, 'losslessly'):
            prepare(CONTRACT, raw, self.temp.name)
        root = Path(self.temp.name) / CONTRACT['dataset_id']
        self.assertEqual(next((root / 'captures').glob('*.json')).read_bytes(), raw)
        self.assertFalse((root / 'batches').exists())

    def test_native_publisher_id_precision_is_bounded(self):
        for value in (True, 1000000000000000, 1.5):
            payload = source(); payload['result'][0]['data_set_id'] = value
            with self.assertRaisesRegex(ValueError, 'native precision'):
                self.run_capture(payload)

    def test_myh0001_cannot_admit_another_measure(self):
        contract = json.loads((Path(__file__).resolve().parents[1] / 'config/bronze/aihw_myh0001.json').read_text())
        with self.assertRaisesRegex(ValueError, 'wrong measure'):
            self.run_capture(source(), contract)
        payload = source(); payload['result'][0]['measure_code'] = 'MYH0001'
        result = self.run_capture(payload, contract)
        manifest = json.loads(Path(result['manifest']).read_text())
        self.assertEqual(manifest['dataset_id'], 'aihw_myh0001')
        binding = {'listId': '00000000-0000-0000-0000-000000000000',
            'site': 'https://fictional.invalid', 'sitePath': '/sites/fictional',
            'libraryFolder': '/sites/fictional/myh0001',
            'sharepoint': {'id': '/providers/Microsoft.PowerApps/apis/shared_sharepointonline',
                           'source': 'Embedded', 'connectionName': 'fictional'}}
        flow = build_myh0001(contract, binding)
        self.assertNotIn('MYH0010', json.dumps(flow))
        self.assertEqual(flow['properties']['state'], 'Stopped')
        with self.assertRaisesRegex(ValueError, 'Exact MYH0001'):
            build_myh0001(CONTRACT, binding)

    def test_additional_measure_flows_reject_cross_measure_contracts(self):
        binding = {'listId': '00000000-0000-0000-0000-000000000000',
            'site': 'https://fictional.invalid', 'sitePath': '/sites/fictional',
            'libraryFolder': '/sites/fictional/dedicated',
            'sharepoint': {'id': '/providers/Microsoft.PowerApps/apis/shared_sharepointonline',
                           'source': 'Embedded', 'connectionName': 'fictional'}}
        for code in ('MYH0002', 'MYH0003', 'MYH0004', 'MYH0005', 'MYH0006', 'MYH0008'):
            contract = json.loads((Path(__file__).resolve().parents[1] / f'config/bronze/aihw_{code.lower()}.json').read_text())
            with self.assertRaisesRegex(ValueError, 'wrong measure'):
                self.run_capture(source(), contract)
            flow = build_for(code, contract, binding)
            props = flow['properties']
            self.assertEqual(props['displayName'], contract['flow_name'])
            if code == 'MYH0006':
                actions = props['definition']['actions']
                self.assertNotIn('Parse_original', actions)
                self.assertNotIn('Validate_source', actions)
                self.assertEqual(actions['Read_original']['inputs']['host']['operationId'], 'HttpRequest')
                self.assertIn('GetFileById', actions['Read_original']['inputs']['parameters']['parameters/uri'])
                self.assertNotIn('Parse_original', actions['Guard_preimage']['inputs']['content']['valid'])
            else:
                enum = props['definition']['actions']['Validate_source']['inputs']['schema']['properties']['result']['items']['properties']['measure_code']['enum']
                self.assertEqual(enum, [code])
            with self.assertRaisesRegex(ValueError, 'Exact measure'):
                build_for(code, CONTRACT, binding)

    def test_corrupt_artifact_not_accepted_as_replay(self):
        result = self.run_capture(source())
        (Path(result['manifest']).parent / 'records.parquet').write_bytes(b'corrupt')
        with self.assertRaisesRegex(ValueError, 'checksum'): self.run_capture(source())

    def test_separate_dataset_namespace(self):
        first = self.run_capture(source())
        other = {**CONTRACT, 'dataset_id': 'separate_fixture', 'flow_name': 'bronze_separate_fixture_intake'}
        second = self.run_capture(source(), other)
        self.assertNotEqual(first['batch_id'], second['batch_id'])
        self.assertNotEqual(Path(first['manifest']).parents[2], Path(second['manifest']).parents[2])

    def test_one_stopped_capture_flow_per_dataset(self):
        flow = build(CONTRACT, {'listId': '00000000-0000-0000-0000-000000000000',
            'site': 'https://fictional.invalid', 'libraryFolder': '/sites/fictional/bronze', 'libraryConnectorPath': '/bronze', 'sitePath': '/sites/fictional', 'onedrive': {'id': '/providers/Microsoft.PowerApps/apis/shared_onedriveforbusiness', 'source': 'Embedded', 'connectionName': 'fictional'}, 'sharepoint': {'id': '/providers/Microsoft.PowerApps/apis/shared_sharepointonline', 'source': 'Embedded', 'connectionName': 'fictional'}})
        props = flow['properties']
        self.assertEqual(props['displayName'], CONTRACT['flow_name'])
        self.assertEqual(props['state'], 'Stopped')
        self.assertFalse(props['flowFailureAlertSubscribed'])
        actions = props['definition']['actions']
        self.assertEqual(set(props['definition']['triggers']), {'Original_capture_created'})
        trigger = props['definition']['triggers']['Original_capture_created']
        self.assertEqual(trigger['inputs']['host']['operationId'], 'GetOnNewItems')
        self.assertEqual(trigger['runtimeConfiguration']['concurrency']['runs'], 1)
        self.assertEqual(actions['Read_original']['inputs']['host']['operationId'], 'GetFileContentByPath')
        self.assertEqual(actions['Admit_capture']['inputs']['parameters']['parameters/body'], '{"ProcessingState":"CapturedAwaitingBronzeWorker"}')
        self.assertEqual(set(props['connectionReferences']), {'shared_sharepointonline'})
        self.assertNotIn('CopyFile', json.dumps(props))


if __name__ == '__main__': unittest.main()
