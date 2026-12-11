# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Focused fictional cases for the no-write ARCR comparison."""
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import registry_arcr_preview as preview


def example():
    registry_id = 'acsqhc-arcr-999'
    cells = {name: {'text': f'Example {index}', 'links': []}
             for index, name in enumerate(preview.COLUMNS)}
    cells['Registry ID']['text'] = registry_id.upper()
    cells['Weblink'] = {'text': 'https://example.invalid/registry', 'links': ['https://example.invalid/registry']}
    source = {'sourceUrl': preview.SOURCE_URL, 'observedAtUtc': '2026-12-01T00:00:00Z',
              'sourceColumns': list(preview.COLUMNS),
              'registries': [{'registryId': registry_id, 'fields': cells}]}
    row = {'Id': 1, 'odata.etag': '"1"', 'RegistrySourceID': registry_id,
           'ARCRFullRecord': json.dumps(cells), 'ARCRChecked': '2026-12-01T00:00:00Z',
           'OwnerRole': None, 'ServiceCode': None, 'ParticipationStatus': 'unconfirmed',
           'RegistryWebsite': {'Url': 'https://example.invalid/local'}}
    row.update({field: cells[column]['text'] or None for column, field in preview.SOURCE_FIELDS.items()})
    second = copy.deepcopy(row)
    second['Id'] = 2
    return source, {'value': [row, second]}


class PreviewTests(unittest.TestCase):
    def test_unchanged_is_repeatable_and_preserves_local_fields(self):
        source, target = example()
        original = copy.deepcopy(target)
        first = preview.compare(source, target)
        self.assertEqual(first, preview.compare(source, target))
        self.assertEqual(first['groups'][0]['disposition'], 'unchanged')
        self.assertEqual(target, original)
        self.assertFalse(first['native_write'])

    def test_changed_source_is_grouped_and_local_website_is_held_for_review(self):
        source, target = example()
        source['observedAtUtc'] = '2026-12-02T00:00:00Z'
        cells = source['registries'][0]['fields']
        cells['Description']['text'] = 'Revised description'
        cells['Participating sites']['text'] = 'Revised source sites'
        cells['Weblink']['text'] = 'https://example.invalid/new'
        result = preview.compare(source, target)
        group = result['groups'][0]
        self.assertEqual(group['disposition'], 'changed')
        self.assertEqual(len(group['rows']), 2)
        for row in group['rows']:
            self.assertIn('ARCRDescription', row['changed_fields'])
            self.assertTrue(row['site_change_needs_review'])
            self.assertTrue(row['website_change_needs_review'])
            self.assertNotIn('RegistryWebsite', row['changed_fields'])
            self.assertNotIn('OwnerRole', row['changed_fields'])
        self.assertIsNone(target['value'][0]['OwnerRole'])

    def test_one_site_conflict_holds_entire_registry(self):
        source, target = example()
        source['observedAtUtc'] = '2026-12-02T00:00:00Z'
        source['registries'][0]['fields']['Description']['text'] = 'Revised description'
        target['value'][0]['ARCRDescription'] = 'Independent local change'
        target['value'][1].pop('odata.etag')
        group = preview.compare(source, target)['groups'][0]
        self.assertEqual(group['disposition'], 'hold')
        self.assertEqual(group['reasons'], ['missing_or_unsafe_etag', 'source_field_conflict'])
        self.assertEqual(target['value'][1]['ParticipationStatus'], 'unconfirmed')

    def test_missing_source_old_observation_and_schema_drift_are_not_deletions(self):
        source, target = example()
        other = copy.deepcopy(source['registries'][0])
        other['registryId'] = 'acsqhc-arcr-998'
        other['fields']['Registry ID']['text'] = 'ACSQHC-ARCR-998'
        source['registries'] = [other]
        group = preview.compare(source, target)['groups'][0]
        self.assertEqual(group['reasons'], ['source_registry_missing'])
        source, target = example()
        source['observedAtUtc'] = '2026-11-30T00:00:00Z'
        source['registries'][0]['fields']['Name']['text'] = 'Older changed value'
        self.assertIn('source_older_than_baseline', preview.compare(source, target)['groups'][0]['reasons'])
        source['sourceColumns'].pop()
        with self.assertRaises(ValueError):
            preview.compare(source, target)
        source, target = example()
        source['observedAtUtc'] = '2026-12-02T00:00:00Z'
        source['registries'][0]['fields']['Name']['text'] = 'x' * 256
        self.assertIn('source_exceeds_target_field_limit', preview.compare(source, target)['groups'][0]['reasons'])
        with self.assertRaises(ValueError):
            preview._json('{"duplicate":1,"duplicate":2}')

    def test_cli_checks_input_hashes_and_never_overwrites(self):
        source, target = example()
        local = Path(__file__).resolve().parents[2] / '.local'
        local.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=local) as folder:
            directory = Path(folder)
            source_path, target_path, out = directory / 'source.json', directory / 'target.json', directory / 'preview.json'
            source_path.write_text(json.dumps(source), encoding='utf-8')
            target_path.write_text(json.dumps(target), encoding='utf-8')
            digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
            command = [sys.executable, str(Path(preview.__file__)), '--source', str(source_path),
                       '--target', str(target_path), '--source-sha256', digest(source_path),
                       '--target-sha256', digest(target_path), '--target-observed-at', '2026-12-02T00:00:00Z',
                       '--output', str(out)]
            self.assertEqual(subprocess.run(command, capture_output=True).returncode, 0)
            self.assertEqual(subprocess.run(command, capture_output=True).returncode, 2)
            command[command.index('--source-sha256') + 1] = '0' * 64
            command[-1] = str(directory / 'bad.json')
            self.assertEqual(subprocess.run(command, capture_output=True).returncode, 2)
            self.assertFalse((directory / 'bad.json').exists())


if __name__ == '__main__':
    unittest.main()
