# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Fictional conditional update and recovery cases."""
import copy
import json
import sys
import tempfile
import unittest
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'portfolio-scripts'))
import registry_arcr_apply as apply
import registry_arcr_proposal as proposal
import registry_arcr_stage as stage
import test_registry_arcr_stage as fixtures

EXAMPLES = ROOT / 'portfolio/clinical-registry/flows/examples'


def inputs():
    source = json.loads((EXAMPLES / 'arcr-source.fictional.json').read_text())
    target = json.loads((EXAMPLES / 'arcr-target.fictional.json').read_text())
    for row in target['value']:
        row['SiteRole'] = 'local-unconfirmed'
    return target, proposal.propose(source, target)


class MemoryJournal:
    def __init__(self):
        self.events = []

    def append(self, event):
        self.events.append(copy.deepcopy(event))


class Backend:
    def __init__(self, target):
        self.rows = {row['Id']: copy.deepcopy(row) for row in target['value']}
        self.calls = []
        self.conflict_on = None
        self.uncertain_on = None

    def list_registry(self, registry_id):
        return {'value': [copy.deepcopy(row) for row in self.rows.values()
                          if row['RegistrySourceID'].lower() == registry_id]}

    def get_item(self, item_id):
        return copy.deepcopy(self.rows[item_id])

    def merge(self, item_id, if_match, fields):
        self.calls.append((item_id, if_match, copy.deepcopy(fields)))
        row = self.rows[item_id]
        if item_id == self.conflict_on:
            row['odata.etag'] = '"99"'
        if row['odata.etag'] != if_match:
            raise apply.Conflict('stale ETag')
        row.update(copy.deepcopy(fields))
        row['odata.etag'] = '"' + str(int(if_match.strip('"')) + 1) + '"'
        if item_id == self.uncertain_on:
            raise apply.Uncertain('response lost after write')


class ConditionalApplyTests(unittest.TestCase):
    def test_verified_bundle_gates_the_adapter(self):
        target_bytes = (EXAMPLES / 'arcr-target.fictional.json').read_bytes()
        (ROOT / '.local').mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=ROOT / '.local') as folder:
            bundle = Path(folder) / 'bundle'
            stage.prepare(target_bytes, sha256(target_bytes).hexdigest(), '2026-12-08T11:50:00Z', bundle,
                          expected_count=2, fetch=fixtures.page, clock=lambda: fixtures.NOW)
            pin = sha256((bundle / 'ready.json').read_bytes()).hexdigest()
            backend, journal = Backend(json.loads(target_bytes)), MemoryJournal()
            result = apply.execute_verified(bundle, pin, backend, journal, clock=lambda: fixtures.NOW)
            self.assertEqual(result['applied'], 2)
            wrong = apply.FileJournal(Path(folder) / 'wrong-journal.jsonl', 'f' * 64)
            try:
                with self.assertRaises(ValueError):
                    apply.execute_verified(bundle, pin, Backend(json.loads(target_bytes)), wrong,
                                           clock=lambda: fixtures.NOW)
            finally:
                wrong.close()
            (bundle / 'proposal.json').write_text('{}')
            backend = Backend(json.loads(target_bytes))
            with self.assertRaises(ValueError):
                apply.execute_verified(bundle, pin, backend, MemoryJournal(), clock=lambda: fixtures.NOW)
            self.assertEqual(backend.calls, [])

    def test_only_source_fields_change_and_stale_replay_is_held(self):
        target, plan = inputs()
        backend, journal = Backend(target), MemoryJournal()
        before = copy.deepcopy(backend.rows)
        result = apply._execute(target, plan, backend, journal)
        self.assertEqual(result['applied'], 2)
        self.assertEqual(len(backend.calls), 2)
        for item_id, _, fields in backend.calls:
            self.assertNotIn('ServiceCode', fields)
            self.assertNotIn('SiteRole', fields)
            self.assertNotIn('RegistryWebsite', fields)
            self.assertEqual(backend.rows[item_id]['ServiceCode'], before[item_id]['ServiceCode'])
            self.assertEqual(backend.rows[item_id]['SiteRole'], before[item_id]['SiteRole'])
        self.assertEqual([e['event'] for e in journal.events].count('verified'), 2)
        replay = apply._execute(target, plan, backend, MemoryJournal())
        self.assertEqual((replay['applied'], replay['held']), (0, 1))
        self.assertEqual(len(backend.calls), 2)

    def test_stale_site_holds_the_entire_registry(self):
        target, plan = inputs()
        backend, journal = Backend(target), MemoryJournal()
        backend.rows[2]['odata.etag'] = '"3"'
        result = apply._execute(target, plan, backend, journal)
        self.assertEqual(result['held'], 1)
        self.assertEqual(backend.calls, [])
        self.assertTrue(any(event.get('reason') == 'registry_preflight_changed' for event in journal.events))

    def test_new_site_and_preexisting_holds_are_not_silently_ignored(self):
        target, plan = inputs()
        backend, journal = Backend(target), MemoryJournal()
        backend.rows[3] = dict(backend.rows[1], Id=3)
        result = apply._execute(target, plan, backend, journal)
        self.assertEqual((result['status'], result['held']), ('holds', 1))
        self.assertEqual(backend.calls, [])
        plan['proposed_updates'] = []
        plan['held_registries'] = [{'registry_id': 'acsqhc-arcr-998', 'reasons': ['source_registry_missing']}]
        result = apply._execute(target, plan, backend, MemoryJournal())
        self.assertEqual((result['status'], result['held']), ('holds', 1))

    def test_paginated_native_group_is_held_before_writes(self):
        target, plan = inputs()
        backend, journal = Backend(target), MemoryJournal()
        original = backend.list_registry
        backend.list_registry = lambda registry: {**original(registry), '__next': 'https://example.invalid/next'}
        result = apply._execute(target, plan, backend, journal)
        self.assertEqual((result['status'], result['held']), ('holds', 1))
        self.assertEqual(backend.calls, [])

    def test_late_conflict_stops_after_first_write_without_retry(self):
        target, plan = inputs()
        backend, journal = Backend(target), MemoryJournal()
        backend.conflict_on = 2
        result = apply._execute(target, plan, backend, journal)
        self.assertEqual(result['status'], 'partial')
        self.assertEqual(len(backend.calls), 2)
        self.assertEqual([e['event'] for e in journal.events].count('verified'), 1)
        self.assertEqual(journal.events[-1]['event'], 'conflict')

    def test_lost_response_is_uncertain_and_never_retried(self):
        target, plan = inputs()
        backend, journal = Backend(target), MemoryJournal()
        backend.uncertain_on = 1
        result = apply._execute(target, plan, backend, journal)
        self.assertEqual(result['status'], 'uncertain')
        self.assertEqual(len(backend.calls), 1)
        self.assertEqual(journal.events[-1]['event'], 'uncertain')

    def test_readback_failure_is_uncertain_after_one_write(self):
        target, plan = inputs()
        backend, journal = Backend(target), MemoryJournal()
        backend.get_item = lambda _item: (_ for _ in ()).throw(OSError('read failed'))
        result = apply._execute(target, plan, backend, journal)
        self.assertEqual(result['status'], 'uncertain')
        self.assertEqual(len(backend.calls), 1)
        self.assertEqual(journal.events[-1]['event'], 'uncertain')

    def test_recovery_uses_the_post_write_version_and_refuses_later_edits(self):
        target, plan = inputs()
        backend, journal = Backend(target), MemoryJournal()
        backend.conflict_on = 2
        apply._execute(target, plan, backend, journal)
        verified = next(e for e in journal.events if e['event'] == 'verified')
        backend.rows[1]['odata.etag'] = '"3"'
        calls = len(backend.calls)
        with self.assertRaises(apply.Conflict):
            apply._rollback_one(plan, verified, backend, journal)
        self.assertEqual(len(backend.calls), calls)
        backend.rows[1]['odata.etag'] = verified['post_etag']
        apply._rollback_one(plan, verified, backend, journal)
        self.assertEqual(backend.rows[1]['ARCRDescription'], target['value'][0]['ARCRDescription'])
        self.assertEqual(backend.rows[1]['ServiceCode'], target['value'][0]['ServiceCode'])
        self.assertEqual(backend.calls[-1][1], verified['post_etag'])

    def test_unapproved_fields_are_refused_before_backend_access(self):
        target, plan = inputs()
        plan['proposed_updates'][0]['fields']['ServiceCode'] = 'invented'
        backend, journal = Backend(target), MemoryJournal()
        with self.assertRaises(ValueError):
            apply._execute(target, plan, backend, journal)
        self.assertEqual(backend.calls, [])

    def test_conditional_request_is_scoped_and_not_replayed(self):
        target, plan = inputs()
        backend = Backend(target)
        calls = []

        def send_once(method, route, *, headers, body, redirects, retries):
            self.assertFalse(redirects)
            self.assertEqual(retries, 0)
            self.assertTrue(route.startswith("/_api/web/lists(guid'12345678-1234-1234-1234-123456789abc')/items"))
            if method == 'GET':
                if '?' in route:
                    self.assertIn("RegistrySourceID", route)
                    rows = backend.list_registry('acsqhc-arcr-999')['value']
                    return 200, {'d': {'results': rows}}
                return 200, {'d': backend.get_item(int(route.split('(')[-1][:-1]))}
            self.assertEqual((method, headers['X-HTTP-Method']), ('POST', 'MERGE'))
            calls.append((route, headers['If-Match'], body))
            if len(calls) == 2:
                return 412, None
            backend.merge(1, headers['If-Match'], body)
            return 204, None

        adapter = apply.SharePointItems('12345678-1234-1234-1234-123456789abc', send_once)
        journal = MemoryJournal()
        self.assertEqual(apply._execute(target, plan, adapter, journal)['status'], 'partial')
        self.assertEqual(len(calls), 2)
        self.assertEqual(calls[0][1], target['value'][0]['odata.etag'])
        self.assertEqual(calls[0][2], plan['proposed_updates'][0]['fields'])
        self.assertTrue(calls[1][0].endswith('/items(2)'))
        verified = next(e for e in journal.events if e['event'] == 'verified')
        apply._rollback_one(plan, verified, adapter, journal)
        self.assertEqual(calls[2][1], verified['post_etag'])
        self.assertEqual(calls[2][2], plan['proposed_updates'][0]['preimage'])
        with self.assertRaises(apply.Conflict):
            adapter.merge(1, calls[0][1], calls[0][2])
        self.assertEqual(len(calls), 3)

    def test_transport_rejects_scope_expansion_and_ambiguous_responses(self):
        calls = []
        def refused(*args, **kwargs):
            calls.append(args)
            return 307, {}
        with self.assertRaises(ValueError):
            apply.SharePointItems('../lists', refused)
        adapter = apply.SharePointItems('12345678-1234-1234-1234-123456789abc', refused)
        for item, version, body in [(True, '"1"', {'ARCRName': 'A'}),
                                    (1, '*', {'ARCRName': 'A'}),
                                    (1, '"1"', {'OwnerRole': 'A'})]:
            with self.assertRaises(ValueError):
                adapter.merge(item, version, body)
        self.assertEqual(calls, [])
        with self.assertRaises(apply.Uncertain):
            adapter.merge(1, '"1"', {'ARCRName': 'A'})
        self.assertEqual(len(calls), 1)

    def test_readback_requires_identity_local_fields_and_consistent_versions(self):
        for change in ({'Id': 42}, {'RegistrySourceID': 'acsqhc-arcr-123'},
                       {'SiteRole': 'different'}, {'@odata.etag': '"100"'}):
            with self.subTest(change=change):
                target, plan = inputs()
                backend = Backend(target)
                backend.get_item = lambda item, b=backend, c=change: {**b.rows[item], **c}
                journal = MemoryJournal()
                result = apply._execute(target, plan, backend, journal)
                self.assertEqual((result['status'], len(backend.calls)), ('uncertain', 1))
                self.assertEqual(journal.events[-1]['event'], 'uncertain')

    def test_private_journal_refuses_overwrite(self):
        (ROOT / '.local').mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=ROOT / '.local') as folder:
            path = Path(folder) / 'journal.jsonl'
            journal = apply.FileJournal(path, 'a' * 64)
            journal.append({'event': 'intent', 'item_id': 1})
            journal.close()
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
            self.assertEqual(len(path.read_text().splitlines()), 2)
            with self.assertRaises(FileExistsError):
                apply.FileJournal(path, 'a' * 64)


if __name__ == '__main__':
    unittest.main()
