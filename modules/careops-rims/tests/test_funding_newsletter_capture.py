# SPDX-License-Identifier: Apache-2.0
"""Synthetic metadata only; no mailbox, content or tenant calls."""
import copy
import unittest
from scripts.funding_newsletter_capture import (OPERATIONS, build_plan, prepare_capture,
                                                reconcile_capture, build_qualification_flow)


def context():
    return dict(source='GrantConnect', tenant_ref='synthetic-tenant', mailbox='operator@example.test',
                folder_id='synthetic-folder', site='https://example.sharepoint.com/sites/fixture',
                archive_root='/Documents/fixture', ledger_ref='synthetic-ledger',
                sender_allowlist=['fixture@example.test'], sender_evidence_ref='synthetic-only',
                connections={'shared_office365': 'fixture-mail', 'shared_sharepointonline': 'fixture-sp'},
                operation_receipts={op: 'a'*64 for op in OPERATIONS})


def message():
    return dict(mailbox='operator@example.test', folder_id='synthetic-folder', message_id='fixture-message',
                internet_message_id='<fixture@example.test>', sender='fixture@example.test',
                received_utc='2026-11-06T00:00:00Z', metadata_complete=True,
                attachments_complete=True,
                mime={'sha256': 'b'*64, 'bytes': 200, 'provenance_ref': 'synthetic-export'},
                attachments=[dict(id='fixture/attachment', kind='file', original_name='../original.pdf',
                                  is_inline=False, content_id=None, sha256='c'*64, bytes=100,
                                  provenance_ref='synthetic-attachment')])


def readbacks(candidate):
    return [{k: a[k] for k in ('path', 'sha256', 'bytes')} | {'native_ref': 'synthetic-readback'}
            for a in candidate['artifacts']]


class NewsletterCaptureTests(unittest.TestCase):
    def setUp(self):
        self.plan = build_plan(context())
        self.candidate = prepare_capture(self.plan, message())

    def test_complete_capture_and_idempotent_replay(self):
        first = reconcile_capture(self.candidate, readbacks(self.candidate))
        self.assertEqual(first['disposition'], 'ready_for_conditional_commit')
        replay = reconcile_capture(self.candidate, readbacks(self.candidate), first['manifest'])
        self.assertEqual(replay['disposition'], 'reuse')
        self.assertFalse(replay['native_verified'])
        self.assertFalse(replay['archive_writes_authorized'])

    def test_missing_extra_duplicate_and_corrupt_receipts_fail(self):
        rows = readbacks(self.candidate)
        for bad in (rows[:-1], rows + [rows[0]], rows + [rows[0] | {'path': '/elsewhere'}],
                    [rows[0] | {'sha256': 'd'*64}, rows[1]],
                    [rows[0] | {'bytes': True}, rows[1]]):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                reconcile_capture(self.candidate, bad)

    def test_changed_existing_manifest_preserved(self):
        existing = reconcile_capture(self.candidate, readbacks(self.candidate))['manifest']
        existing['message_id'] = 'different'
        with self.assertRaises(ValueError):
            reconcile_capture(self.candidate, readbacks(self.candidate), existing)

    def test_exact_scope_and_complete_metadata(self):
        for key, value in [('sender', 'other@example.test'), ('mailbox', 'other@example.test'),
                           ('folder_id', 'different'), ('attachments_complete', False),
                           ('metadata_complete', 1), ('internet_message_id', ''),
                           ('received_utc', '2026-11-06T00:00:00+10:00')]:
            msg = message(); msg[key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                prepare_capture(self.plan, msg)

    def test_unqualified_attachment_and_unexpected_content_rejected(self):
        for kind in ('item', 'reference', None):
            msg = message(); msg['attachments'][0]['kind'] = kind
            with self.subTest(kind=kind), self.assertRaises(ValueError):
                prepare_capture(self.plan, msg)
        msg = message(); msg['body'] = 'content must stay in QH'
        with self.assertRaises(ValueError):
            prepare_capture(self.plan, msg)

    def test_original_filename_never_controls_archive_path(self):
        attachment = next(a for a in self.candidate['artifacts'] if a['role'] == 'attachment')
        self.assertEqual(attachment['original_name'], '../original.pdf')
        self.assertNotIn('..', attachment['path'])
        self.assertTrue(attachment['path'].endswith('.bin'))

    def test_mailbox_identity_is_stable_across_folder_move(self):
        changed = context(); changed['folder_id'] = 'new-folder'
        msg = message(); msg['folder_id'] = 'new-folder'
        candidate = prepare_capture(build_plan(changed), msg)
        self.assertEqual(candidate['capture_key'], self.candidate['capture_key'])
        self.assertNotEqual(candidate['context_sha256'], self.candidate['context_sha256'])

    def test_plan_frozen_and_missing_qualification_fails(self):
        changed = copy.deepcopy(self.plan); changed['context']['archive_root'] = '/Documents/other'
        with self.assertRaises(ValueError):
            prepare_capture(changed, message())
        changed = context(); del changed['operation_receipts']['archive_readback']
        with self.assertRaises(ValueError):
            build_plan(changed)

    def test_read_candidate_is_stopped_manual_and_contains_no_mutations(self):
        p = build_qualification_flow(context(), 'fixture-message', ['fixture-attachment'])['properties']
        self.assertEqual(p['state'], 'Stopped')
        d = p['definition']
        self.assertEqual(set(d['triggers']), {'manual'})
        actions = d['actions'].values()
        self.assertEqual({a['inputs']['host']['operationId'] for a in actions},
                         {'GetEmailV2', 'ExportEmail_V2', 'GetAttachment_V2'})
        for action in actions:
            self.assertEqual(action['inputs']['retryPolicy'], {'type': 'none'})
            self.assertEqual(action['runtimeConfiguration']['secureData']['properties'], ['inputs', 'outputs'])


if __name__ == '__main__':
    unittest.main()
