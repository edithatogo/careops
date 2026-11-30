"""Publisher capture history, source brackets and read-only native planning.

SPDX-License-Identifier: Apache-2.0
"""
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from contextlib import redirect_stdout
from datetime import datetime, timezone, timedelta

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import ppg_bronze_aihw_partitioned as source
from ppg_bronze_aihw_native_bundle import build
from test_bronze_aihw_partitioned import contract, datasets, encoded, observation


class BundleTests(unittest.TestCase):
    def setup_capture(self,root):
        c=contract();calls=[]
        def get(url, maximum):
            calls.append(url);n=len(calls)
            raw=encoded(datasets() if url.endswith('/datasets') else [observation()] if 'MYH-RM0303' in url else [],timestamp=str(n))
            at=(datetime(2026,1,1,tzinfo=timezone.utc)+timedelta(seconds=n)).isoformat()
            return raw,{'status':200,'url':url,'bytes':len(raw),'sha256':source.digest(raw),'retrieved_at':at}
        with patch.object(source,'fetch',side_effect=get),redirect_stdout(io.StringIO()):
            first=source.acquire(c,root);second=source.acquire(c,root)
        return c,first,second

    def test_each_capture_keeps_its_originals_while_logical_rows_replay(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp).resolve();c,first,second=self.setup_capture(root);manifest=first['prepared']['manifest']
            before={str(p):p.stat().st_mtime_ns for p in root.rglob('*') if p.is_file()}
            with patch.object(source,'immutable',side_effect=AssertionError('No writes')),patch.object(source.tempfile,'mkdtemp',side_effect=AssertionError('No new artifacts')):
                a=build(c,manifest,root,root,root/'captures'/(first['session_id']+'.json'))
                b=build(c,manifest,root,root,root/'captures'/(second['session_id']+'.json'))
                old=build(c,manifest,root,root)
            self.assertEqual(a['batch_id'],b['batch_id']);self.assertNotEqual(a['capture_key'],b['capture_key'])
            self.assertEqual(old['capture_key'],a['capture_key'])
            self.assertEqual(len(a['originals']),4)
            self.assertEqual(before,{str(p):p.stat().st_mtime_ns for p in root.rglob('*') if p.is_file()})

    def test_missing_bracket_or_damaged_original_cannot_be_planned(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp).resolve();c,first,_=self.setup_capture(root)
            first_http=first['initial_discovery']['http']
            for p in (root/'http-receipts').glob('*.json'):
                if json.loads(p.read_text())['http']==first_http:p.unlink()
            with self.assertRaisesRegex(ValueError,'Bracketing'):
                build(c,first['prepared']['manifest'],root,root)
            original=Path(first['partition_originals']['MYH-RM0303']['original']);original.write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError,'drifted'):
                build(c,first['prepared']['manifest'],root,root,root/'captures'/(first['session_id']+'.json'))

    def test_verify_only_never_recreates_a_missing_batch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp).resolve();c,first,_=self.setup_capture(root)
            target=Path(first['prepared']['manifest']).parent;target.rename(target.with_name('held-fixture'))
            with self.assertRaisesRegex(ValueError,'cannot create'):
                source.prepare(c,first['source_snapshot'],first['partition_originals'],root,verify_only=True)
            self.assertFalse(target.exists())

    def test_resumed_capture_preserves_earlier_bracket_and_actual_session_registry(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp).resolve();c,first,second=self.setup_capture(root)
            resumed={**second,'partition_originals':first['partition_originals']}
            receipt=root/'captures'/'resumed-fixture.json';receipt.write_text(json.dumps(resumed))
            plan=build(c,first['prepared']['manifest'],root,root,receipt)
            self.assertEqual([p['role'] for p in plan['originals']],
                ['registry_before','registry_resume','reported_measure','reported_measure','registry_after'])
            self.assertEqual(plan['originals'][0]['http'],first['initial_discovery']['http'])
            self.assertEqual(plan['originals'][1]['http'],second['initial_discovery']['http'])
            self.assertEqual(plan['originals'][-1]['http'],second['final_discovery']['http'])
            old=build(c,first['prepared']['manifest'],root,root)
            self.assertEqual(plan['batch_id'],old['batch_id'])
            self.assertNotEqual(plan['capture_key'],old['capture_key'])


if __name__=='__main__':unittest.main()
