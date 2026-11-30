"""Full publisher-partition scope, source preservation and resume behavior.

SPDX-License-Identifier: Apache-2.0
"""
import copy
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from contextlib import redirect_stdout, redirect_stderr

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / 'scripts'))
import ppg_bronze_aihw_partitioned as source


def contract():
    return json.loads((ROOT / 'config/bronze/aihw_myh0021.json').read_text())


def encoded(rows, version=1, timestamp='first'):
    return json.dumps({'result': rows, 'version_information': {'api_version': 'fictional',
        'data_version': version, 'date_uploaded': '2026-01-01', 'requested_time_stamp': timestamp}}).encode()


def datasets():
    return [{'data_set_id': i, 'data_set_name': 'Fictional period ' + str(i),
        'reported_measure_summary': {'reported_measure_code': code,
            'measure_summary': {'measure_code': 'MYH0021'}},
        'reporting_start_date': '2020-01-01', 'reporting_end_date': '2025-12-31'}
        for i, code in [(1, 'MYH-RM0303'), (2, 'MYH-RM0305')]]


def observation(i=1, reported='MYH-RM0303'):
    return {'caveats': ['source note'], 'data_set_id': i, 'group_number': None,
        'lower_value': None, 'measure_code': 'MYH0021', 'peer_group_summary': None,
        'proxy_reporting_unit_summary': None, 'reported_measure_code': reported,
        'reporting_unit_summary': {'reporting_unit_code': '001', 'reporting_unit_name': 'Fictional',
            'reporting_unit_type': {'reporting_unit_type_code': 'H', 'reporting_unit_type_name': 'Hospital'}},
        'suppressions': ['suppressed'], 'upper_value': None, 'value': None}


class PartitionTests(unittest.TestCase):
    def test_literal_cli_rejects_another_measures_contract_before_acquisition(self):
        with tempfile.TemporaryDirectory() as root, patch.object(sys, 'argv', ['fictional', '--output', root]), patch.object(source.Path, 'read_text', return_value=json.dumps(contract())), patch.object(source, 'acquire') as acquire, redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as error:
                source.run_cli('MYH0011')
            self.assertEqual(error.exception.code, 2)
            acquire.assert_not_called()

    def test_separate_artifact_volume_preserves_originals_and_pins_completed_root(self):
        c = contract(); calls = []
        def fetch(url, maximum):
            calls.append(url)
            raw = encoded(datasets() if url.endswith('/datasets') else [observation()] if 'MYH-RM0303' in url else [])
            return raw, {'status': 200, 'url': url, 'bytes': len(raw), 'sha256': source.digest(raw)}
        with tempfile.TemporaryDirectory() as temporary, patch.object(source, 'fetch', side_effect=fetch), redirect_stdout(io.StringIO()):
            root = Path(temporary).resolve() / 'source'; artifacts = Path(temporary).resolve() / 'artifacts' / c['dataset_id']
            class Space:
                def __init__(self, free): self.free = free
            def space(path):
                return Space(c['minimum_free_bytes'] + (1 if Path(path) == root else 10000000))
            with patch.object(source.shutil, 'disk_usage', side_effect=space):
                result = source.acquire(c, root, artifacts)
            self.assertTrue(Path(result['prepared']['manifest']).is_relative_to(artifacts))
            for receipt in result['partition_originals'].values():
                self.assertTrue(Path(receipt['original']).is_relative_to(root))
                self.assertTrue(Path(receipt['original']).exists())
            self.assertFalse((root / 'batches').exists())
            count = len(calls)
            with self.assertRaisesRegex(ValueError, 'cannot be moved'):
                source.acquire(c, root, Path(temporary) / 'elsewhere' / c['dataset_id'])
            self.assertEqual(len(calls), count)
            replay = source.acquire(c, root)
            self.assertEqual(replay['local_artifact_root'], str(artifacts))
            self.assertTrue(replay['prepared']['replayed'])

    def test_complete_scope_originals_nulls_and_real_fresh_replay(self):
        c = contract(); calls = []
        def fetch(url, maximum):
            calls.append(url)
            raw = encoded(datasets() if url.endswith('/datasets') else
                          [observation()] if 'MYH-RM0303' in url else [], timestamp=str(len(calls)))
            return raw, {'status': 200, 'url': url, 'bytes': len(raw), 'sha256': source.digest(raw)}
        with tempfile.TemporaryDirectory() as root, patch.object(source, 'fetch', side_effect=fetch), redirect_stdout(io.StringIO()):
            first = source.acquire(c, root); second = source.acquire(c, root)
            self.assertEqual(len(calls), 8)  # Both complete attempts fetch every page.
            self.assertEqual(first['prepared']['batch_id'], second['prepared']['batch_id'])
            self.assertTrue(second['prepared']['replayed'])
            p = Path(first['prepared']['manifest']); m = json.loads(p.read_text())
            self.assertFalse(m['native_verified']); self.assertFalse(m['checkpoint_advanced'])
            self.assertEqual(m['partition_count'], 2); self.assertEqual(m['dataset_count'], 2)
            rows = [json.loads(line) for line in (p.parent / 'sharepoint-rows.jsonl').read_text().splitlines()]
            self.assertEqual(rows[0]['ReportingUnitCode'], '001'); self.assertEqual(rows[0]['ValueJson'], 'null')
            self.assertEqual(json.loads(rows[0]['SourceRecordJson']), observation())
            context = json.loads((p.parent / 'source-context.json').read_text())
            self.assertEqual(context['partitions'][1]['dataset_ids_without_items'], [2])
            for capture in [first, second]:
                for receipt in [capture['initial_discovery'], capture['final_discovery'], *capture['partition_originals'].values()]:
                    self.assertEqual(source.file_sha(receipt['original']), receipt['http']['sha256'])
                self.assertTrue((Path(root) / 'captures' / (capture['session_id'] + '.json')).exists())
            (p.parent / 'records.parquet').write_bytes(b'fictional immutable drift')
            with self.assertRaisesRegex(ValueError, 'artifact drift'):
                source.acquire(c, root)
            state = json.loads((Path(root) / 'state/acquisition.json').read_text())
            self.assertEqual(state['capture'], second)
            self.assertIn('refresh_pending', state)

    def test_failed_partition_resumes_without_refetching_good_partial(self):
        c = contract(); calls = []; fail = True
        def fetch(url, maximum):
            nonlocal fail
            calls.append(url)
            if 'MYH-RM0305' in url and fail:
                fail = False; raise TimeoutError('fictional read timeout')
            raw = encoded(datasets() if url.endswith('/datasets') else
                          [observation()] if 'MYH-RM0303' in url else [observation(2, 'MYH-RM0305')])
            return raw, {'status': 200, 'url': url, 'bytes': len(raw), 'sha256': source.digest(raw)}
        with tempfile.TemporaryDirectory() as root, patch.object(source, 'fetch', side_effect=fetch), redirect_stdout(io.StringIO()):
            with self.assertRaises(TimeoutError):
                source.acquire(c, root)
            state = json.loads((Path(root) / 'state/acquisition.json').read_text())
            self.assertIn('refresh_pending', state); self.assertNotIn('capture', state)
            self.assertFalse((Path(root) / 'acquisition.lock').exists())
            result = source.acquire(c, root)
            self.assertEqual(result['prepared']['row_count'], 2)
            self.assertEqual(sum('MYH-RM0303' in url for url in calls), 1)
            self.assertEqual(len(list((Path(root) / 'http-failures').glob('*.json'))), 1)

    def test_shared_codes_duplicates_scope_and_mixed_version_hold(self):
        c = contract(); meta = datasets(); shared = copy.deepcopy(meta[0]); shared['data_set_id'] = 3
        shared['reported_measure_summary']['measure_summary']['measure_code'] = 'MYH0009'
        with self.assertRaisesRegex(ValueError, 'shared'):
            source.discover(c, encoded([*meta, shared]))
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            source.discover(c, encoded([*meta, meta[0]]))
        version = source.envelope(encoded([]))[1]
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            source.read_part(c, encoded([observation(), observation()]), 'MYH-RM0303', [1], version)
        with self.assertRaisesRegex(ValueError, 'scope drift'):
            source.read_part(c, encoded([observation(99)]), 'MYH-RM0303', [1], version)
        with self.assertRaisesRegex(ValueError, 'version changed'):
            source.read_part(c, encoded([observation()], version=2), 'MYH-RM0303', [1], version)

    def test_changed_final_registry_and_other_owner_lock_prevent_completion(self):
        c = contract(); calls = 0
        def fetch(url, maximum):
            nonlocal calls
            calls += 1
            raw = encoded(datasets() if url.endswith('/datasets') else
                          [observation()] if 'MYH-RM0303' in url else [], version=2 if calls == 4 else 1)
            return raw, {'status': 200, 'url': url, 'bytes': len(raw), 'sha256': source.digest(raw)}
        with tempfile.TemporaryDirectory() as root, patch.object(source, 'fetch', side_effect=fetch), redirect_stdout(io.StringIO()):
            lock = Path(root) / 'acquisition.lock'; lock.write_text('fictional-other-owner')
            with self.assertRaises(FileExistsError):
                source.acquire(c, root)
            self.assertEqual(calls, 0); self.assertEqual(lock.read_text(), 'fictional-other-owner'); lock.unlink()
            with self.assertRaisesRegex(ValueError, 'registry changed'):
                source.acquire(c, root)
            state = json.loads((Path(root) / 'state/acquisition.json').read_text())
            self.assertNotIn('capture', state); self.assertIn('refresh_pending', state)
            self.assertEqual(list(Path(root).glob('batches/*/manifest.json')), [])


if __name__ == '__main__':
    unittest.main()
