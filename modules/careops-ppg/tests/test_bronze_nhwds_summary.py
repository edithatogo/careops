"""Private NHWDS HTML fidelity without inferred joins or numeric coercion.

SPDX-License-Identifier: Apache-2.0
"""
from pathlib import Path
import tempfile
import sys
import unittest
import polars as pl
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from ppg_bronze_nhwds_summary import prepare,verify_batch


class SummaryTests(unittest.TestCase):
    def test_complete_html_and_cell_values_survive(self):
        c={'dataset_id':'nhwds_nursing_summary','flow_name':'bronze_nhwds_nursing_summary_intake','source_url':'https://hwd.health.gov.au/resources/data/summary-nrmw.html','private_use_authorisation':True,'tables':[{'row_count':2,'first_header_row':['Code','2025']}],'licence':{'private':True}}
        body=b'<p>Publisher note</p><table><tr><th>Code</th><th>2025</th></tr><tr><td rowspan="2">001 &amp; ..</td><td>0</td></tr></table><p>Footnote</p>'
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);m=prepare(c,body,root);folder=root/'batches'/m['batch_id'];cells=pl.read_parquet(folder/'cells.parquet')
            self.assertEqual(cells['DecodedText'].to_list(),['Code','2025','001 & ..','0'])
            self.assertIn('rowspan',cells['AttributesJson'][2]);self.assertIn('&amp;',cells['RawHtml'][2])
            self.assertEqual(pl.read_parquet(folder/'page.parquet')['Bytes'][0],body)
            self.assertEqual(prepare(c,body,root),m)
            manifest=folder/'manifest.json'
            before={str(f):f.stat().st_mtime_ns for f in root.rglob('*') if f.is_file()}
            self.assertEqual(verify_batch(c,manifest,root),m)
            self.assertEqual(before,{str(f):f.stat().st_mtime_ns for f in root.rglob('*') if f.is_file()})
            missing=folder/'page.parquet';saved=missing.read_bytes();missing.unlink()
            with self.assertRaisesRegex(ValueError,'read-only artifact missing'):verify_batch(c,manifest,root)
            self.assertFalse(missing.exists());missing.write_bytes(saved)
            changed={**c,'tables':[{'row_count':2,'first_header_row':['Code','2026']}]}
            with self.assertRaisesRegex(ValueError,'schema/year'):prepare(changed,body,root)
            self.assertEqual(next((root/'originals').glob('*/source.html')).read_bytes(),body)
            (root/'acquisition.lock').write_text('other-owner')
            with self.assertRaises(FileExistsError):prepare(c,body,root)
            self.assertEqual((root/'acquisition.lock').read_text(),'other-owner')


if __name__=='__main__':unittest.main()
