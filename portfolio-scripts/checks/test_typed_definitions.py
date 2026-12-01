import copy
import unittest
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile
from defusedxml.ElementTree import fromstring
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import typed_definitions as td


class TypedDefinitionTests(unittest.TestCase):
    def test_actual_sources_and_complete_csv_inventory(self):
        defs = td.load_definitions(td.ROOT)
        self.assertGreaterEqual(len(defs),18)
        self.assertEqual(sum(d['typeStatus']=='declared-native-design' for d in defs),7)

    def test_no_implicit_deployment_or_native_type_for_proposal(self):
        defs = td.load_definitions(td.ROOT,check_sources=False,check_inventory=False)
        d = next(d for d in defs if d['typeStatus']=='proposed-review-required')
        bad = copy.deepcopy(d); bad['deploymentAuthorized'] = True
        with self.assertRaises(ValueError):
            td.validate_definition(td.ROOT,bad,check_sources=False)
        bad = copy.deepcopy(d); bad['fields'][0]['nativeType']='Text'
        with self.assertRaises(ValueError):
            td.validate_definition(td.ROOT,bad,check_sources=False)

    def test_unknown_constraints_are_not_false(self):
        for d in td.load_definitions(td.ROOT,check_sources=False,check_inventory=False):
            for row in td.dictionary_rows(d):
                self.assertIsNone(row[4]); self.assertIsNone(row[5]); self.assertIsNone(row[6])

    def test_dictionary_export_preserves_header_order_and_no_formulas(self):
        d = td.load_definitions(td.ROOT,check_sources=False,check_inventory=False)[0]
        with tempfile.TemporaryDirectory() as temp:
            dest = Path(temp) / 'out'
            td.write_bundle([d], dest)
            with ZipFile(dest / (d['definitionId'] + '.definition.xlsx')) as z:
                sheet = fromstring(z.read('xl/worksheets/sheet1.xml'))
                ns = {'x':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
                self.assertEqual([],sheet.findall('.//x:f',ns))
                self.assertEqual(list(td.DICT_HEADERS),[x.text for x in sheet.findall('.//x:row[@r="1"]/x:c/x:is/x:t',ns)])
                self.assertEqual(len(d['fields'])+1,len(sheet.findall('.//x:row',ns)))

    def test_duplicate_fields_rejected(self):
        d = copy.deepcopy(td.load_definitions(td.ROOT,check_sources=False,check_inventory=False)[0])
        d['fields'].append(copy.deepcopy(d['fields'][0]))
        with self.assertRaises(ValueError):
            td.validate_definition(td.ROOT,d,check_sources=False)


if __name__ == '__main__':
    unittest.main()
