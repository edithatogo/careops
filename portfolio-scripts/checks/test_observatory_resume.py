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
