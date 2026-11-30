# SPDX-License-Identifier: Apache-2.0
import copy
import csv
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import polars as pl

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import ppg_bronze_utilisation as intake


def contract(dataset='pbs_item_monthly'):
    result = json.loads((ROOT / 'config/bronze' / (dataset + '.json')).read_text())
    result['resources'] = result['resources'][:1]
    return result


def body(c, rows=None, extra=()):
    stream = io.StringIO(newline=''); writer = csv.writer(stream)
    writer.writerow(['Services Australia', '', '', '', '', '', '', ''])
    writer.writerow(c['headers'])
    if rows is None:
        rows = [['2026', '00', 'QLD', 'RPBS', 'September', 'RPBS - Ordinary', '1,234', '$3,598.02']]
    writer.writerows(rows); writer.writerows(extra)
    return b'\xef\xbb\xbf' + stream.getvalue().encode()


def package(resources):
    return json.dumps({'success': True, 'result': {'id': intake.PACKAGE, 'resources': resources,
        'license_id': 'cc-by', 'license_title': 'Creative Commons Attribution 3.0 Australia',
        'license_url': 'http://creativecommons.org/licenses/by/3.0/au/'}}).encode()


class UtilisationTests(unittest.TestCase):
    def test_unlabelled_publisher_measure_row_is_preserved_without_invented_dimensions(self):
        c = contract('mbs_item_monthly')
        item = ['2026', 'June', 'A1', '1', '3', 'QLD', '1,000', '$30.10']
        unlabelled = ['', '', '', '', '', '', '42,800,689', '3,128,134,954']
        with tempfile.TemporaryDirectory() as root:
            result = intake.prepare(c, body(c, [item, unlabelled]), c['resources'][0], root)
            folder = Path(result['manifest']).parent
            frame = pl.read_parquet(folder / 'records.parquet')
            self.assertEqual(frame.select(c['headers']).rows(), [tuple(item), tuple(unlabelled)])
            context = pl.read_parquet(folder / 'context.parquet')
            self.assertEqual(context['Kind'][-1], 'unlabelled_measure_row')
            self.assertEqual(json.loads(context['SourceRecordJson'][-1]), unlabelled)

    def test_strings_context_duplicates_reorder_and_replay(self):
        c = contract(); row = ['2026', '00', 'QLD', 'RPBS', 'September', 'quoted,\r\ncategory', '', '$3,598.02']
        other = ['2026', '99934Q', 'ACT', 'PBS', 'September', '', '0', '0.00']
        whitespace = ['', '', '', '', '', '', ' ', '']
        raw = body(c, [row, row, other], extra=[[], [''] * 8, whitespace])
        with tempfile.TemporaryDirectory() as root:
            result = intake.prepare(c, raw, c['resources'][0], root)
            folder = Path(result['manifest']).parent
            records = pl.read_parquet(folder / 'records.parquet')
            self.assertEqual(records.select(c['headers']).rows(), [tuple(row), tuple(row), tuple(other)])
            self.assertEqual(records['DuplicateOccurrence'].to_list(), [0, 1, 0])
            self.assertEqual(records['SourceKey'].n_unique(), 3)
            context = pl.read_parquet(folder / 'context.parquet')
            self.assertEqual(context['Kind'].to_list(), ['preamble', 'header', 'blank', 'blank', 'blank'])
            self.assertEqual(json.loads(context['SourceRecordJson'][-1]), whitespace)
            self.assertEqual(Path(result['original']).read_bytes(), raw)
            self.assertTrue(intake.prepare(c, raw, c['resources'][0], root)['replayed'])
            # Source-row position is capture metadata, excluded from row identity.
            fingerprint = intake.digest(intake.canonical(row).encode())
            expected = intake.digest(intake.canonical([c['dataset_id'], c['resources'][0]['id'], intake.digest(raw), fingerprint, 0]).encode())
            self.assertEqual(records['SourceKey'][0], expected)

    def test_resource_revision_and_product_isolation(self):
        c = contract(); raw = body(c)
        with tempfile.TemporaryDirectory() as root:
            first = intake.prepare(c, raw, c['resources'][0], root)
            resource = copy.deepcopy(c['resources'][0]); resource['name'] = 'Revised September 2026 - PBS Item Data'
            second = intake.prepare(c, raw, resource, root)
            self.assertNotEqual(first['batch_id'], second['batch_id'])
            resource['id'] = '11111111-1111-1111-1111-111111111111'
            resource['url'] = resource['url'].replace(c['resources'][0]['id'], resource['id'])
            third = intake.prepare(c, raw, resource, root)
            self.assertNotEqual(second['batch_id'], third['batch_id'])
            changed_raw = raw.replace(b'$3,598.02', b'$1.01')
            changed = intake.prepare(c, changed_raw, c['resources'][0], root)
            self.assertNotEqual(changed['batch_id'], first['batch_id'])
            self.assertEqual(Path(first['original']).read_bytes(), raw)
            self.assertEqual(Path(changed['original']).read_bytes(), changed_raw)
            with self.assertRaises(ValueError):
                intake.prepare(contract('mbs_item_monthly'), raw, resource, root)

    def test_unknown_schema_footer_and_encoding_hold_but_preserve_original(self):
        c = contract()
        invalid = [body(c).replace(b'Patient Category', b'New Category'),
            body(c, extra=[['Copyright', '', '', '', '', '', '', '']]),
            body(c, extra=[['2026', 'short']]), body(c) + b'"unterminated', b'\xffinvalid']
        with tempfile.TemporaryDirectory() as root:
            for raw in invalid:
                with self.assertRaises((ValueError, csv.Error, UnicodeError)):
                    intake.prepare(c, raw, c['resources'][0], root)
                self.assertEqual((Path(root) / 'originals' / intake.digest(raw) / c['resources'][0]['url'].rsplit('/', 1)[-1]).read_bytes(), raw)
            self.assertEqual(list((Path(root) / 'batches').glob('*/manifest.json')), [])

    def test_discovery_retains_missing_history_adds_future_excludes_atc(self):
        c = contract(); future = copy.deepcopy(c['resources'][0])
        future['id'] = '22222222-2222-2222-2222-222222222222'
        future['url'] = future['url'].replace(c['resources'][0]['id'], future['id'])
        future['name'] = 'October 2026 - PBS Item Data'
        atc = {**future, 'id': '33333333-3333-3333-3333-333333333333', 'name': 'October 2026 - PBS ATC Data'}
        selected = intake.select_resources(c, package([future, atc]))
        self.assertEqual({r['id'] for r in selected}, {future['id'], c['resources'][0]['id']})
        self.assertEqual(len(intake.select_resources(c, package([]), selected)), 2)
        wrong = {**c['resources'][0], 'format': 'XLSX'}
        with self.assertRaises(ValueError): intake.select_resources(c, package([wrong]))
        with self.assertRaises(ValueError): intake.select_resources(c, package([future, future]))
        changed = json.loads(package([future])); changed['result']['license_id'] = 'unqualified'
        with self.assertRaises(ValueError): intake.select_resources(c, json.dumps(changed).encode())

    def test_cached_artifact_and_count_drift_refuse_replay(self):
        c = contract(); raw = body(c)
        with tempfile.TemporaryDirectory() as root:
            result = intake.prepare(c, raw, c['resources'][0], root)
            manifest = Path(result['manifest']); saved = manifest.read_bytes()
            altered = json.loads(saved); altered['row_count'] = 800
            manifest.write_text(json.dumps(altered))
            with self.assertRaises(ValueError): intake.prepare(c, raw, c['resources'][0], root)
            manifest.write_bytes(saved)
            (manifest.parent / 'records.parquet').write_bytes(b'bad')
            with self.assertRaises(ValueError): intake.prepare(c, raw, c['resources'][0], root)

    def test_partial_acquisition_checkpoints_only_success_and_conditional_recovery(self):
        c = contract(); second = copy.deepcopy(c['resources'][0])
        second['id'] = '44444444-4444-4444-4444-444444444444'
        second['url'] = second['url'].replace(c['resources'][0]['id'], second['id'])
        second['name'] = 'August 2026 - PBS Item Data'; c['resources'].append(second)
        raw = body(c)
        receipt = {'status': 200, 'sha256': intake.digest(raw), 'etag': '"fictional-v1"'}
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with patch.object(intake, 'fetch', side_effect=[(raw, receipt), RuntimeError('fictional read failure')]):
                with self.assertRaises(RuntimeError): intake.acquire(c, root, package(c['resources']))
            state_path = root / 'state/acquisition.json'; state = json.loads(state_path.read_text())
            self.assertEqual(list(state['resources']), [c['resources'][0]['id']])
            self.assertIn(second['id'], state['pending_resources'])
            self.assertFalse((root / 'state/acquisition.lock').exists())
            with patch.object(intake, 'fetch', side_effect=[(None, {'status': 304}), (raw, receipt)]) as get:
                result = intake.acquire(c, root, package(c['resources']))
            self.assertEqual(result['selected_resources'], 2)
            self.assertEqual(get.call_args_list[0].args[2], {'If-None-Match': '"fictional-v1"'})
            self.assertTrue(result['resources'][0]['replayed'])
            self.assertFalse(result['native_verified'])
            self.assertEqual(json.loads(state_path.read_text())['pending_resources'], {})
            original = Path(state['resources'][c['resources'][0]['id']]['prepared']['original'])
            original.write_bytes(b'changed')
            with patch.object(intake, 'fetch') as get:
                with self.assertRaises(ValueError): intake.acquire(c, root, package(c['resources']))
                get.assert_not_called()

    def test_existing_lock_is_never_removed(self):
        c = contract()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); (root / 'state').mkdir()
            lock = root / 'state/acquisition.lock'; lock.write_text('other owner')
            with self.assertRaises(FileExistsError): intake.acquire(c, root, package(c['resources']))
            self.assertEqual(lock.read_text(), 'other owner')

    def test_failed_refresh_keeps_prior_checkpoint_and_pending_revision_until_revalidated(self):
        c = contract(); raw = body(c)
        good = {'status': 200, 'sha256': intake.digest(raw), 'etag': '"good"'}
        invalid = raw.replace(b'Patient Category', b'Unknown Column')
        bad = {'status': 200, 'sha256': intake.digest(invalid), 'etag': '"changed"'}
        with tempfile.TemporaryDirectory() as root:
            with patch.object(intake, 'fetch', return_value=(raw, good)):
                first = intake.acquire(c, root, package(c['resources']))
            with patch.object(intake, 'fetch', return_value=(invalid, bad)):
                with self.assertRaises(ValueError): intake.acquire(c, root, package(c['resources']))
            state_path = Path(root) / 'state/acquisition.json'; state = json.loads(state_path.read_text())
            identity = c['resources'][0]['id']
            self.assertIn(identity, state['pending_resources'])
            self.assertEqual(state['resources'][identity]['prepared']['batch_id'], first['resources'][0]['batch_id'])
            original = Path(root) / 'originals' / intake.digest(invalid) / c['resources'][0]['url'].rsplit('/', 1)[-1]
            self.assertEqual(original.read_bytes(), invalid)
            with patch.object(intake, 'fetch', return_value=(raw, good)):
                recovered = intake.acquire(c, root, package(c['resources']))
            self.assertEqual(json.loads(state_path.read_text())['pending_resources'], {})
            self.assertTrue(recovered['resources'][0]['replayed'])

    def test_failed_new_resource_remains_selected_after_metadata_disappearance(self):
        c = contract(); future = copy.deepcopy(c['resources'][0])
        future['id'] = '55555555-5555-5555-5555-555555555555'
        future['url'] = future['url'].replace(c['resources'][0]['id'], future['id'])
        future['name'] = 'October 2026 - PBS Item Data'
        raw = body(c); receipt = {'status': 200, 'sha256': intake.digest(raw), 'etag': '"fixture"'}
        with tempfile.TemporaryDirectory() as root:
            with patch.object(intake, 'fetch', side_effect=[(raw, receipt), RuntimeError('fictional new-file failure')]):
                with self.assertRaises(RuntimeError): intake.acquire(c, root, package([*c['resources'], future]))
            state = json.loads((Path(root) / 'state/acquisition.json').read_text())
            self.assertIn(future['id'], state['selected_resources'])
            self.assertNotIn(future['id'], state['resources'])
            with patch.object(intake, 'fetch', side_effect=[(None, {'status': 304}), (raw, receipt)]):
                result = intake.acquire(c, root, package(c['resources']))
            self.assertEqual(result['selected_resources'], 2)
            self.assertEqual(result['resources'][1]['resource_id'], future['id'])

    def test_metadata_licence_failure_holds_whole_refresh_without_losing_prior_good_data(self):
        c = contract(); raw = body(c)
        receipt = {'status': 200, 'sha256': intake.digest(raw), 'etag': '"fixture"'}
        with tempfile.TemporaryDirectory() as root:
            with patch.object(intake, 'fetch', return_value=(raw, receipt)):
                intake.acquire(c, root, package(c['resources']))
            path = Path(root) / 'state/acquisition.json'; before = json.loads(path.read_text())
            changed = json.loads(package(c['resources'])); changed['result']['license_id'] = 'unqualified'
            with patch.object(intake, 'fetch') as get:
                with self.assertRaises(ValueError): intake.acquire(c, root, json.dumps(changed).encode())
                get.assert_not_called()
            after = json.loads(path.read_text())
            self.assertEqual(after['resources'], before['resources'])
            self.assertEqual(after['pending_resources'], {})
            self.assertIn('refresh_pending', after)
            with patch.object(intake, 'fetch', return_value=(None, {'status': 304})):
                intake.acquire(c, root, package(c['resources']))
            self.assertNotIn('refresh_pending', json.loads(path.read_text()))


if __name__ == '__main__':
    unittest.main()
