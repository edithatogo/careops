"""Regression tests for safe interrupted read-only source harvesting."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from research_observatory import harvest, transport


class HarvestResumeTests(unittest.TestCase):
    def _page(self, wid, cursor):
        return json.dumps({'meta': {'count': 2, 'next_cursor': cursor},
                           'results': [{'id': 'https://openalex.org/' + wid,
                                        'publication_year': 2024}]}).encode()

    def test_crash_recovers_verified_first_page_without_requerying(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            n = [0]
            def crash_second_request(url, headers):
                n[0] += 1
                if n[0] == 2:
                    raise KeyboardInterrupt('simulated process termination')
                return 200, {}, self._page('W1', 'cursor-2')
            with self.assertRaises(KeyboardInterrupt):
                harvest.run('openalex', {'institution': 'I123'}, out,
                    client=transport.Client(fetch=crash_second_request, sleep=lambda _: None),
                    credentials={'OPENALEX_API_KEY': 'highly-secret-token'}, max_pages=3)
            self.assertTrue((out / 'checkpoint.json').exists())
            self.assertFalse((out / 'manifest.json').exists())
            requested = []
            def resume_fetch(url, headers):
                requested.append(url)
                return 200, {}, self._page('W2', None)
            result = harvest.run('openalex', {'institution': 'I123'}, out,
                client=transport.Client(fetch=resume_fetch, sleep=lambda _: None),
                credentials={'OPENALEX_API_KEY': 'highly-secret-token'}, max_pages=3, resume=True)
            self.assertTrue(result['complete'])
            self.assertEqual(result['normalised_records'], 2)
            self.assertEqual(result['page_ledger']['pages'], 2)
            self.assertEqual(len(requested), 1)
            self.assertIn('cursor-2', requested[0])
            self.assertNotIn('highly-secret-token', (out / 'manifest.json').read_text())
            self.assertNotIn('highly-secret-token', (out / 'checkpoint.json').read_text())

    def test_existing_checkpoint_requires_explicit_resume(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            (out / 'checkpoint.json').write_text('{}')
            with self.assertRaises(ValueError):
                harvest.run('openalex', {'institution': 'I123'}, out,
                    credentials={'OPENALEX_API_KEY': 'secret'})

    def test_resume_normal_incomplete_runs_and_preserve_final_snapshot(self):
        for stop in ('page_budget', 'blocked'):
            with self.subTest(stop=stop), tempfile.TemporaryDirectory() as tmp:
                output = Path(tmp)
                selector = {'institution': 'I123'}
                credentials = {'OPENALEX_API_KEY': 'fixture'}
                def first_fetch(url, headers):
                    if 'cursor-2' in url:
                        return 429, {}, b''
                    return 200, {}, self._page('W1', 'cursor-2')
                client = transport.Client(fetch=first_fetch, min_interval=0, max_attempts=1)
                first = harvest.run('openalex', selector, output, client=client, credentials=credentials,
                                    max_pages=1 if stop=='page_budget' else 2)
                self.assertEqual(first['stop_reason'], stop)
                first_page = output / first['receipts'][0]['payload_path']
                raw = first_page.read_bytes()
                observations = output / 'observations.jsonl'
                first_observation = observations.read_bytes()
                if stop == 'blocked':
                    blocked = harvest.run('openalex', selector, output, client=client, resume=True)
                    self.assertEqual(blocked['receipts'], first['receipts'])
                    self.assertEqual(observations.read_bytes(), first_observation)
                requested = []
                def second_fetch(url, headers):
                    requested.append(url)
                    return 200, {}, self._page('W2', None)
                recovery = transport.Client(fetch=second_fetch, min_interval=0)
                final = harvest.run('openalex', selector, output, client=recovery, credentials=credentials,
                                    max_pages=2, resume=True)
                self.assertTrue(final['complete'])
                self.assertEqual(len(requested), 1)
                self.assertIn('cursor-2', requested[0])
                self.assertEqual(first_page.read_bytes(), raw)
                self.assertTrue(observations.read_bytes().startswith(first_observation))
                self.assertEqual(len(observations.read_bytes().splitlines()), 2)
                manifest = (output / 'manifest.json').read_bytes()
                self.assertEqual(json.loads(manifest), final)
                with self.assertRaises(FileExistsError):
                    harvest.run('openalex', selector, output, client=recovery, resume=True)
                self.assertEqual((output / 'manifest.json').read_bytes(), manifest)
                self.assertEqual(len(requested), 1)

    def test_retry_after_block_before_first_page_requires_same_query(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)
            selector = {'openalex': 'W1'}
            blocked = harvest.run('openalex', selector, output)
            self.assertEqual(blocked['stop_reason'], 'blocked')
            with self.assertRaises(ValueError):
                harvest.run('openalex', {'openalex': 'W2'}, output, resume=True)
            def fetch(url, headers):
                return 200, {}, b'{"id":"https://openalex.org/W1"}'
            done = harvest.run('openalex', selector, output, credentials={'OPENALEX_API_KEY':'fixture'},
                               client=transport.Client(fetch=fetch, min_interval=0), resume=True)
            self.assertTrue(done['complete'])

    def test_concurrent_harvest_cannot_overwrite_another_writer(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)
            with harvest._snapshot_writer(output), self.assertRaisesRegex(ValueError, 'another harvest'):
                harvest.run('openalex', {'openalex':'W1'}, output)
            self.assertFalse((output / 'manifest.json').exists())

    def test_mutated_previous_raw_page_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            def fetch(url, headers):
                if 'cursor=cursor-2' in url:
                    raise KeyboardInterrupt()
                return 200, {}, self._page('W1', 'cursor-2')
            with self.assertRaises(KeyboardInterrupt):
                harvest.run('openalex', {'institution': 'I123'}, out,
                    client=transport.Client(fetch=fetch, sleep=lambda _: None),
                    credentials={'OPENALEX_API_KEY': 'secret'}, max_pages=3)
            page = next((out / 'raw').glob('*.json'))
            page.write_text('{"tampered":true}')
            def must_not_fetch(url, headers):
                raise AssertionError('invalid checkpoint must fail before network request')
            result = harvest.run('openalex', {'institution': 'I123'}, out,
                client=transport.Client(fetch=must_not_fetch, sleep=lambda _: None),
                credentials={'OPENALEX_API_KEY': 'secret'}, resume=True)
            self.assertFalse(result['complete'])
            self.assertEqual(result['stop_reason'], 'invalid_source')

    def test_wrong_resume_selector_never_reuses_other_cohort(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            def fetch(url, headers):
                if 'cursor=cursor-2' in url:
                    raise KeyboardInterrupt()
                return 200, {}, self._page('W1', 'cursor-2')
            with self.assertRaises(KeyboardInterrupt):
                harvest.run('openalex', {'institution': 'I123'}, out,
                    client=transport.Client(fetch=fetch, sleep=lambda _: None),
                    credentials={'OPENALEX_API_KEY': 'secret'}, max_pages=3)
            with self.assertRaises(ValueError):
                harvest.run('openalex', {'institution': 'I124'}, out,
                    credentials={'OPENALEX_API_KEY': 'secret'}, resume=True)


if __name__ == '__main__':
    unittest.main()

class ResumeCliTests(unittest.TestCase):
    def test_resume_flag_is_explicit_in_harvest_cli(self):
        from research_observatory import cli
        args=cli.parser().parse_args(['harvest','--provider','openalex','--selector','a.json',
             '--output-dir','x','--resume'])
        self.assertTrue(args.resume)
