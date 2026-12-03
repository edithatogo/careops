"""Fictional offline checks; no native writes or public acquisition."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from ppg_bronze_qld import acquire, qualified_float

class FacilitiesTests(unittest.TestCase):
    def run_source(self, directory, ident=1, total=1):
        contract={'dataset_id':'qld_hospital_facilities','flow_name':'bronze_qld_hospital_facilities_intake','source':{'resource_id':'fictional-resource'}}
        source=Path(directory)/'source.json'
        source.write_text(json.dumps({'success':True,'result':{'resource_id':'fictional-resource','fields':[{'id':'_id'},{'id':'FacilityCode'}],'total':total,'records':[{'_id':ident,'FacilityCode':'001'}]}}))
        return acquire(contract,Path(directory)/'prepared',source)
    def test_offline_replay_preserves_originals_and_codes(self):
        with tempfile.TemporaryDirectory()as d:
            first=self.run_source(d);second=self.run_source(d)
            self.assertEqual(first['batch_id'],second['batch_id'])
            self.assertNotEqual(first['manifest'],second['manifest'])
            row=json.loads(next((Path(d)/'prepared').glob('*/batches/*/sharepoint-rows.jsonl')).read_text())
            self.assertEqual(row['FacilityCodeJson'],'"001"')
            self.assertFalse(json.loads(Path(first['manifest']).read_text())['native_verified'])
    def test_unsafe_numeric_identity_refused(self):
        with tempfile.TemporaryDirectory()as d:
            with self.assertRaisesRegex(ValueError,'precision'):self.run_source(d,10**17)
    def test_numeric_precision_is_not_silently_reduced(self):
        self.assertEqual(qualified_float('0.125000'),0.125)
        with self.assertRaisesRegex(ValueError,'precision'):qualified_float('0.123456789012345678901')

    def test_incomplete_capture_refused(self):
        with tempfile.TemporaryDirectory()as d:
            with self.assertRaisesRegex(ValueError,'pagination'):self.run_source(d,total=2)

if __name__=='__main__':unittest.main()
