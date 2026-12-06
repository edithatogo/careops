# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Synthetic-only register contract and import package tests."""
import copy
import sys
import tempfile
import unittest
from pathlib import Path
from defusedxml.ElementTree import fromstring
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import registry_import as reg
import standard_bootstrap as boot


class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.fields, self.rows = reg.load_fixture()

    def test_adapter_is_independent_and_preserves_catalogue(self):
        baseline = boot.compile_plan(['careops-catalogue'])
        register = boot.compile_plan([reg.MODULE])
        self.assertEqual(register, boot.compile_plan([reg.MODULE]))
        self.assertEqual([r['name'] for r in register['inventory']['resources']], ['Catalogue_RegistryParticipation'])
        self.assertEqual(register['plan']['nativeExecution'], 'not-executed')
        combined = boot.compile_plan(['careops-catalogue', reg.MODULE])
        self.assertEqual([r for r in combined['inventory']['resources'] if r['module'] == 'careops-catalogue'], baseline['inventory']['resources'])
        self.assertEqual(combined['inventory']['siteColumns'], baseline['inventory']['siteColumns'])
        self.assertEqual(combined['inventory']['contentTypes'], baseline['inventory']['contentTypes'])
        for resource in register['inventory']['resources']:
            fields = {f['name']: f for f in resource['fields']}
            for name in ('ParticipationID', 'ParticipationKey'):
                self.assertTrue(fields[name]['unique'] and fields[name]['required'] and fields[name]['indexed'])

    def test_negative_cases(self):
        cases = [
            {'ParticipationStatus': 'not-participating', 'EvidenceStatus': 'no-evidence-found'},
            {'EvidenceReference': None, 'EvidenceURL': None},
            {'ParticipationKey': 'not-the-key'},
            {'SubmittedPatients': 121},
            {'EligiblePatients': 120.5},
            {'CapturePeriodEnd': '2026-06-01T00:00:00Z'},
            {'JoiningDecision': 'approved', 'DecisionReference': None},
            {'AssuranceReference': None},
            {'VariationStatus': 'unwarranted', 'ImprovementReference': None},
            {'LastVerifiedUTC': '2026-11-01'},
            {'AnnualFeeAUD': -1},
            {'FacilityCode': '001|bad'},
            {'ParticipationID': 'bad'},
        ]
        for updates in cases:
            with self.subTest(updates=updates), self.assertRaises(ValueError):
                rows = copy.deepcopy(self.rows)
                rows[0].update(updates)
                reg.validate_rows(self.fields, rows)
        with self.assertRaises(ValueError):
            reg.validate_rows(self.fields, self.rows + [self.rows[0]])

    def test_drift_refused(self):
        inventory = boot.compile_plan([reg.MODULE])['inventory']
        boot.compile_plan([reg.MODULE], existing=copy.deepcopy(inventory))
        inventory['resources'][0]['fields'][1]['id'] = 'inferred-by-Excel'
        with self.assertRaises(ValueError):
            boot.compile_plan([reg.MODULE], existing=inventory)

    def test_xlsx_named_table_typed_cells_and_literal_formula_text(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'test.xlsx'
            rows = copy.deepcopy(self.rows)
            rows[0]['Notes'] = '=1+1'
            reg.validate_rows(self.fields, rows)
            reg.write_xlsx(path, self.fields, rows)
            second = Path(folder) / 'second.xlsx'
            reg.write_xlsx(second, self.fields, rows)
            self.assertEqual(path.read_bytes(), second.read_bytes())
            ns = {'s': reg.NS}
            with ZipFile(path) as z:
                self.assertIsNone(z.testzip())
                sheet = fromstring(z.read('xl/worksheets/sheet1.xml'))
                table = fromstring(z.read('xl/tables/table1.xml'))
                self.assertEqual(table.get('name'), 'RegistryImport')
                self.assertEqual([n.get('name') for n in table.findall('s:tableColumns/s:tableColumn', ns)], [f['name'] for f in self.fields])
                cells = {c.get('r'): c for c in sheet.findall('.//s:c', ns)}
                for name, kind, expected in [('FacilityCode', 'inlineStr', '001'), ('EligiblePatients', 'n', '120'), ('Notes', 'inlineStr', '=1+1')]:
                    addr = reg._letter(next(i for i, f in enumerate(self.fields, 1) if f['name'] == name)) + '2'
                    cell = cells[addr]
                    self.assertEqual(cell.get('t'), kind)
                    self.assertEqual(cell.findtext('s:is/s:t' if kind == 'inlineStr' else 's:v', namespaces=ns), expected)
                date = cells[reg._letter(next(i for i, f in enumerate(self.fields, 1) if f['name'] == 'LastVerifiedUTC')) + '2']
                self.assertEqual(date.get('t'), 'n')
                self.assertEqual(date.get('s'), '1')
                self.assertFalse(sheet.findall('.//s:f', ns))


if __name__ == '__main__':
    unittest.main()
