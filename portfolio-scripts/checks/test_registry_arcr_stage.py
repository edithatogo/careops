# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Fictional tests for fresh, private ARCR staging."""
from datetime import datetime, timedelta, timezone
from email.message import Message
from hashlib import sha256
from html import escape
from io import BytesIO
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'portfolio-scripts'))
import registry_arcr_stage as stage

EXAMPLES = ROOT / 'portfolio/clinical-registry/flows/examples'
NOW = datetime(2026, 12, 8, 12, 0, tzinfo=timezone.utc)


def page():
    source = json.loads((EXAMPLES / 'arcr-source.fictional.json').read_text())
    header = ''.join('<th>' + escape(x) + '</th>' for x in source['sourceColumns'])
    rows = []
    for record in source['registries']:
        cells = []
        for name in source['sourceColumns']:
            value = record['fields'][name]
            links = ''.join('<a href="' + escape(url, quote=True) + '"></a>' for url in value['links'])
            cells.append('<td>' + escape(value['text']) + links + '</td>')
        rows.append('<tr>' + ''.join(cells) + '</tr>')
    return ('<html><table><tr>' + header + '</tr>' + ''.join(rows) + '</table></html>').encode()


class Response(BytesIO):
    def __init__(self, data, *, status=200, url=None, content_type='text/html', length=None, encoding=None):
        super().__init__(data)
        self.status = status
        self.url = url or stage.preview.SOURCE_URL
        self.headers = Message()
        self.headers['Content-Type'] = content_type
        if length is not None:
            self.headers['Content-Length'] = str(length)
        if encoding:
            self.headers['Content-Encoding'] = encoding

    def geturl(self):
        return self.url


class Opener:
    def __init__(self, response):
        self.response = response
        self.request = None

    def open(self, request, timeout):
        self.request = request
        return self.response


class FreshStagingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / '.local')
        self.addCleanup(self.temp.cleanup)
        self.out = Path(self.temp.name) / 'bundle'
        self.target = (EXAMPLES / 'arcr-target.fictional.json').read_bytes()
        self.pin = sha256(self.target).hexdigest()

    def run_stage(self, **kwargs):
        return stage.prepare(self.target, self.pin, '2026-12-08T11:50:00Z', self.out,
                             expected_count=2, fetch=lambda: page(), clock=lambda: NOW, **kwargs)

    def test_bundle_binds_inputs_and_proposes_only_source_fields(self):
        result = self.run_stage()
        self.assertEqual(result['status'], 'ready')
        self.assertEqual(result['proposedUpdates'], 2)
        self.assertEqual(result['heldRegistries'], 0)
        self.assertFalse(result['nativeWrite'])
        for name, digest in result['files'].items():
            self.assertEqual(sha256((self.out / name).read_bytes()).hexdigest(), digest)
            self.assertEqual((self.out / name).stat().st_mode & 0o777, 0o600)
        proposed = json.loads((self.out / 'proposal.json').read_text())['proposed_updates']
        for row in proposed:
            self.assertEqual(row['if_match'], '"1"')
            self.assertNotIn('ServiceCode', row['fields'])
            self.assertNotIn('SiteRole', row['fields'])
            self.assertNotIn('RegistryWebsite', row['fields'])
        with self.assertRaises(FileExistsError):
            self.run_stage()

    def test_stale_future_and_bad_pin_refuse_before_fetch(self):
        called = []
        fetch = lambda: called.append(True) or page()
        for pin, observed in [('0' * 64, '2026-12-08T11:50:00Z'),
                              (self.pin, '2026-12-06T11:50:00Z'),
                              (self.pin, '2026-12-09T00:00:00Z')]:
            with self.subTest(observed=observed), self.assertRaises(ValueError):
                stage.prepare(self.target, pin, observed, self.out, expected_count=2, fetch=fetch, clock=lambda: NOW)
        self.assertFalse(called)
        self.assertFalse(self.out.exists())

    def test_count_mismatch_refuses_before_fetch(self):
        called = []
        with self.assertRaises(ValueError):
            stage.prepare(self.target, self.pin, '2026-12-08T11:50:00Z', self.out,
                          expected_count=3, fetch=lambda: called.append(True), clock=lambda: NOW)
        self.assertFalse(called)

    def test_pinned_normalization_receipt_binds_target_time_and_count(self):
        receipt = {'schemaVersion': 1, 'status': 'normalized', 'targetSha256': self.pin,
                   'observedAtUtc': '2026-12-08T11:50:00Z', 'itemCount': 2, 'nativeWrite': False,
                   'listId': '11111111-2222-3333-4444-555555555555', 'listTitle': 'Fictional registry',
                   'inspectionSha256': 'a' * 64}
        data = json.dumps(receipt).encode()
        expected = stage.target_from_receipt(self.target, data, sha256(data).hexdigest())
        self.assertEqual(expected, (self.pin, '2026-12-08T11:50:00Z', 2))
        with self.assertRaises(ValueError):
            stage.target_from_receipt(self.target, data, '0' * 64)
        receipt['itemCount'] = 3
        data = json.dumps(receipt).encode()
        with self.assertRaises(ValueError):
            stage.target_from_receipt(self.target, data, sha256(data).hexdigest())

    def test_verbose_pagination_is_not_a_complete_target(self):
        target = json.loads(self.target)
        target['__next'] = 'https://example.invalid/next'
        data = json.dumps(target).encode()
        with self.assertRaises(ValueError):
            stage.prepare(data, sha256(data).hexdigest(), '2026-12-08T11:50:00Z', self.out,
                          expected_count=2, fetch=lambda: page(), clock=lambda: NOW)
        self.assertFalse(self.out.exists())

    def test_source_schema_drift_cannot_create_a_ready_bundle(self):
        bad = page().replace(b'Prioritised clinical domain', b'Unexpected field', 1)
        with self.assertRaises(ValueError):
            stage.prepare(self.target, self.pin, '2026-12-08T11:50:00Z', self.out,
                          expected_count=2, fetch=lambda: bad, clock=lambda: NOW)
        self.assertFalse(self.out.exists())

    def test_missing_selected_registry_is_held(self):
        target = json.loads(self.target)
        missing = dict(target['value'][0], Id=900, RegistrySourceID='acsqhc-arcr-998')
        target['value'].append(missing)
        data = json.dumps(target).encode()
        result = stage.prepare(data, sha256(data).hexdigest(), '2026-12-08T11:50:00Z', self.out,
                               expected_count=3, fetch=lambda: page(), clock=lambda: NOW)
        self.assertEqual(result['heldRegistries'], 1)
        proposal = json.loads((self.out / 'proposal.json').read_text())
        self.assertEqual(proposal['held_registries'][0]['reasons'], ['source_registry_missing'])

    def test_verify_requires_the_exact_bundle_and_fresh_observation(self):
        self.run_stage()
        ready = self.out / 'ready.json'
        pin = sha256(ready.read_bytes()).hexdigest()
        verified = stage.verify_bundle(self.out, pin, clock=lambda: NOW)
        self.assertEqual(verified['proposedUpdates'], 2)
        with self.assertRaises(ValueError):
            stage.verify_bundle(self.out, '0' * 64, clock=lambda: NOW)
        with self.assertRaises(ValueError):
            stage.verify_bundle(self.out, pin, clock=lambda: NOW + timedelta(hours=25))
        with self.assertRaises(ValueError):
            stage.verify_bundle(self.out, pin, clock=lambda: NOW + timedelta(hours=23, minutes=55))
        (self.out / 'proposal.json').write_text('{}')
        with self.assertRaises(ValueError):
            stage.verify_bundle(self.out, pin, clock=lambda: NOW)

    def test_verify_refuses_missing_or_symlinked_artifact(self):
        self.run_stage()
        pin = sha256((self.out / 'ready.json').read_bytes()).hexdigest()
        target = self.out / 'proposal.json'
        target.unlink()
        target.symlink_to(self.out / 'source.json')
        with self.assertRaises(ValueError):
            stage.verify_bundle(self.out, pin, clock=lambda: NOW)

    def test_verify_refuses_overly_broad_file_permissions(self):
        self.run_stage()
        pin = sha256((self.out / 'ready.json').read_bytes()).hexdigest()
        (self.out / 'target.json').chmod(0o644)
        with self.assertRaises(ValueError):
            stage.verify_bundle(self.out, pin, clock=lambda: NOW)

    def test_http_capture_refuses_bad_status_redirect_type_and_truncation(self):
        content = page()
        self.assertEqual(stage.fetch_arcr(opener=Opener(Response(content, length=len(content)))), content)
        bad = [Response(content, status=503), Response(content, url='https://example.invalid/'),
               Response(content, content_type='application/json'), Response(content, length=len(content) + 1),
               Response(content, encoding='gzip')]
        for response in bad:
            with self.subTest(status=response.status, url=response.url), self.assertRaises(ValueError):
                stage.fetch_arcr(opener=Opener(response))
        with patch.object(stage.capture, 'MAX_HTML_BYTES', 10), self.assertRaises(ValueError):
            stage.fetch_arcr(opener=Opener(Response(content)))


if __name__ == '__main__':
    unittest.main()
