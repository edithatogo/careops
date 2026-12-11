# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Fictional cases for the private, offline ARCR capture adapter."""
import copy
import hashlib
from html import escape
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import registry_arcr_capture as capture
import registry_arcr_preview as preview


def target(*ids):
    return {'value': [{'Id': i, 'RegistrySourceID': registry_id}
                      for i, registry_id in enumerate(ids, start=1)]}


def table(*ids, columns=preview.COLUMNS):
    header = ''.join(f'<th>{escape(column)}</th>' for column in columns)
    rows = []
    for registry_id in ids:
        cells = [registry_id.upper()] + [f'Fictional {i}' for i in range(1, len(columns))]
        cells[5] = '<a href="https://example.invalid/registry">Website</a>'
        cells[-1] = '<p>First site</p><p>Second site</p>'
        rows.append('<tr>' + ''.join(f'<td>{value}</td>' for value in cells) + '</tr>')
    return ('<html><table><tr>' + header + '</tr>' + ''.join(rows) + '</table></html>').encode()


class CaptureTests(unittest.TestCase):
    def test_extracts_only_selected_records_and_preserves_cells(self):
        html = table('acsqhc-arcr-999', 'acsqhc-arcr-998')
        result = capture.extract(html, target('acsqhc-arcr-999', 'acsqhc-arcr-997'),
                                 '2026-12-07T10:00:00Z')
        self.assertEqual([item['registryId'] for item in result['registries']], ['acsqhc-arcr-999'])
        cells = result['registries'][0]['fields']
        self.assertEqual(cells['Weblink']['links'], ['https://example.invalid/registry'])
        self.assertEqual(cells['Participating sites']['text'], 'First site\nSecond site')
        self.assertEqual(result['arcrSha256'], hashlib.sha256(html).hexdigest())
        self.assertEqual(set(preview._source_records(result)), {'acsqhc-arcr-999'})

    def test_refuses_schema_drift_duplicate_ids_and_empty_selection(self):
        selection = target('acsqhc-arcr-999')
        columns = list(preview.COLUMNS)
        columns[2] = 'Changed column'
        for html in (table('acsqhc-arcr-999', columns=columns),
                     table('acsqhc-arcr-999', 'acsqhc-arcr-999'),
                     table('acsqhc-arcr-998')):
            with self.subTest(html=html[:100]), self.assertRaises(ValueError):
                capture.extract(html, selection, '2026-12-07T10:00:00Z')
        with self.assertRaises(ValueError):
            capture.extract(table('acsqhc-arcr-999'), selection, '2026-12-07')

    def test_refuses_incomplete_or_duplicate_target(self):
        selection = target('acsqhc-arcr-999')
        selection['@odata.nextLink'] = 'https://example.invalid/next'
        with self.assertRaises(ValueError):
            capture.extract(table('acsqhc-arcr-999'), selection, '2026-12-07T10:00:00Z')
        selection = target('acsqhc-arcr-999')
        selection['value'].append(copy.deepcopy(selection['value'][0]))
        with self.assertRaises(ValueError):
            capture.extract(table('acsqhc-arcr-999'), selection, '2026-12-07T10:00:00Z')

    def test_cli_checks_pins_and_refuses_overwrite(self):
        local = Path(__file__).resolve().parents[2] / '.local'
        local.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=local) as folder:
            directory = Path(folder)
            html_path, target_path, out = directory / 'source.html', directory / 'target.json', directory / 'source.json'
            html_path.write_bytes(table('acsqhc-arcr-999'))
            target_path.write_text(json.dumps(target('acsqhc-arcr-999')), encoding='utf-8')
            digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
            command = [sys.executable, '-IB', str(Path(capture.__file__)), '--html', str(html_path),
                       '--html-sha256', digest(html_path), '--observed-at', '2026-12-07T10:00:00Z',
                       '--target', str(target_path), '--target-sha256', digest(target_path), '--output', str(out)]
            self.assertEqual(subprocess.run(command, capture_output=True).returncode, 0)
            self.assertEqual(subprocess.run(command, capture_output=True).returncode, 2)
            command[command.index('--html-sha256') + 1] = '0' * 64
            command[-1] = str(directory / 'wrong.json')
            self.assertEqual(subprocess.run(command, capture_output=True).returncode, 2)
            self.assertFalse((directory / 'wrong.json').exists())


if __name__ == '__main__':
    unittest.main()
