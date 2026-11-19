"""Offline GrantConnect transport preparation; no mailbox or archive I/O.

Inputs and outputs are private QH metadata. The caller must retain them in the
existing QH archive. Supplied receipts are reconciled, never independently fetched.
"""
# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime
from urllib.parse import urlsplit

OPERATIONS = (
    'read_message', 'export_mime', 'enumerate_attachments', 'read_attachment',
    'archive_create_if_absent', 'archive_readback', 'ledger_unique_claim',
    'ledger_compare_and_set',
)


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     ensure_ascii=False).encode()).hexdigest()


def exact(value, label):
    if not isinstance(value, str) or not value or value != value.strip() or any(
            ord(c) < 32 for c in value):
        raise ValueError(f'Exact {label} required')
    return value


def digest(value):
    if not isinstance(value, str) or not re.fullmatch('[0-9a-f]{64}', value):
        raise ValueError('SHA-256 readback required')
    return value


def address(value):
    value = exact(value, 'email address').lower()
    if not re.fullmatch(r'[^\s<>;,\x27"@]+@[^\s<>;,\x27"@]+\.[^\s<>;,\x27"@]+', value):
        raise ValueError('Single exact email address required')
    return value


def fields(value, required):
    if not isinstance(value, dict) or set(value) != set(required):
        raise ValueError('Unexpected or missing metadata fields')


def build_plan(context):
    """Return a non-executable flow blueprint; never infer connector operations."""
    fields(context, ('source', 'tenant_ref', 'mailbox', 'folder_id', 'site',
                     'archive_root', 'ledger_ref', 'sender_allowlist',
                     'sender_evidence_ref', 'connections', 'operation_receipts'))
    if context['source'] != 'GrantConnect':
        raise ValueError('Only explicitly selected GrantConnect notices supported')
    for key in ('tenant_ref', 'folder_id', 'ledger_ref', 'sender_evidence_ref'):
        exact(context[key], key)
    mailbox = address(context['mailbox'])
    site = urlsplit(exact(context['site'], 'site'))
    if (site.scheme != 'https' or not re.fullmatch(r'[a-z0-9-]+\.sharepoint\.com', site.netloc)
            or not site.path.startswith('/sites/') or site.query or site.fragment):
        raise ValueError('Exact existing QH SharePoint site required')
    root = exact(context['archive_root'], 'archive root')
    if not root.startswith('/') or root.endswith('/') or any(p in ('', '.', '..') for p in root[1:].split('/')):
        raise ValueError('Exact existing archive folder required')
    senders = context['sender_allowlist']
    if not isinstance(senders, list) or not senders or len(senders) > 20:
        raise ValueError('Bounded evidence-backed exact sender allowlist required')
    if len(set(map(address, senders))) != len(senders):
        raise ValueError('Duplicate sender allowlist entries')
    fields(context['connections'], ('shared_office365', 'shared_sharepointonline'))
    for value in context['connections'].values():
        exact(value, 'existing connection reference')
    fields(context['operation_receipts'], OPERATIONS)
    for value in context['operation_receipts'].values():
        digest(value)
    # JSON round trip freezes a private copy; caller mutation cannot retarget it.
    frozen = json.loads(json.dumps(context))
    frozen['mailbox'] = mailbox
    frozen['sender_allowlist'] = sorted(map(address, senders))
    return {'format': 'rims-newsletter-plan-v1', 'context': frozen,
            'context_sha256': fingerprint(frozen), 'executable': False,
            'native_verified': False, 'state': 'Stopped', 'trigger': 'manual_selected_message',
            'concurrency': 1, 'retries': 0,
            'steps': ['read_exact_message_and_all_attachment_metadata',
                      'guard_mailbox_folder_sender_and_complete_paging',
                      'claim_unique_key_or_reconcile_existing_claim',
                      'export_original_mime_and_every_attachment_to_qh_archive',
                      'read_back_every_blob_and_compare_hash_and_length',
                      'commit_manifest_with_conditional_ledger_update'],
            'content_interpretation': False, 'external_forwarding': False}


def prepare_capture(plan, message):
    """Validate complete metadata and prepare immutable archive destinations."""
    checked = build_plan(plan['context'])
    if checked != plan:
        raise ValueError('Plan differs from frozen blueprint')
    fields(message, ('mailbox', 'folder_id', 'message_id', 'internet_message_id',
                     'sender', 'received_utc', 'metadata_complete',
                     'attachments_complete', 'attachments', 'mime'))
    c = plan['context']
    if address(message['mailbox']) != c['mailbox'] or message['folder_id'] != c['folder_id']:
        raise ValueError('Message differs from exact mailbox/folder')
    if address(message['sender']) not in c['sender_allowlist']:
        raise ValueError('Sender absent from evidence-backed allowlist')
    for flag in ('metadata_complete', 'attachments_complete'):
        if message[flag] is not True:
            raise ValueError('Complete native metadata and attachment enumeration required')
    for key in ('message_id', 'internet_message_id'):
        exact(message[key], key)
    received = exact(message['received_utc'], 'received UTC')
    if not received.endswith('Z') or datetime.fromisoformat(received).utcoffset().total_seconds() != 0:
        raise ValueError('Received UTC timestamp required')
    identity = [c['tenant_ref'], c['mailbox'], message['internet_message_id']]
    capture_key = fingerprint(identity)
    prefix = c['archive_root'] + '/GrantConnect-notices/' + capture_key
    attachments = message['attachments']
    if not isinstance(attachments, list) or len(attachments) > 250:
        raise ValueError('Bounded complete attachment list required')
    artifacts = []

    def artifact(metadata, role, native_id, filename):
        fields(metadata, ('sha256', 'bytes', 'provenance_ref'))
        digest(metadata['sha256'])
        if type(metadata['bytes']) is not int or metadata['bytes'] <= 0:
            raise ValueError('Original binary length required')
        exact(metadata['provenance_ref'], 'native original-byte provenance')
        return {'role': role, 'native_id': native_id,
                'path': prefix + '/' + filename, **metadata}

    artifacts.append(artifact(message['mime'], 'original_mime', message['message_id'], 'original.eml'))
    seen = set()
    for attachment in attachments:
        fields(attachment, ('id', 'kind', 'original_name', 'is_inline', 'content_id',
                            'sha256', 'bytes', 'provenance_ref'))
        aid = exact(attachment['id'], 'attachment ID')
        if aid in seen or attachment['kind'] != 'file' or type(attachment['is_inline']) is not bool:
            raise ValueError('Duplicate or unsupported/reference/item attachment; stop capture')
        seen.add(aid)
        exact(attachment['original_name'], 'original attachment name')
        if attachment['content_id'] is not None:
            exact(attachment['content_id'], 'content ID')
        item = artifact({k: attachment[k] for k in ('sha256', 'bytes', 'provenance_ref')},
                        'attachment', aid, hashlib.sha256(aid.encode()).hexdigest() + '.bin')
        item.update({k: attachment[k] for k in ('original_name', 'is_inline', 'content_id')})
        artifacts.append(item)
    return {'format': 'rims-newsletter-capture-v1', 'capture_key': capture_key,
            'context_sha256': plan['context_sha256'], 'identity': identity,
            'message_id': message['message_id'], 'folder_id': message['folder_id'],
            'sender': address(message['sender']), 'received_utc': received,
            'artifacts': sorted(artifacts, key=lambda a: a['path']),
            'admitted_as_opportunity': False, 'native_verified': False}


def reconcile_capture(candidate, readbacks, existing=None):
    """Require every exact archive readback; replay reuses an identical manifest.

The native owner must first atomically claim capture_key and conditionally commit
this manifest. This pure function performs neither operation and trusts supplied
receipt metadata; its result is never independent native acceptance.
"""
    if not isinstance(readbacks, list):
        raise ValueError('Archive readback list required')
    expected = {a['path']: a for a in candidate['artifacts']}
    actual = {}
    for readback in readbacks:
        fields(readback, ('path', 'sha256', 'bytes', 'native_ref'))
        if readback['path'] in actual:
            raise ValueError('Duplicate archive receipt')
        exact(readback['native_ref'], 'archive readback reference')
        actual[readback['path']] = readback
    if set(actual) != set(expected):
        raise ValueError('Archive readbacks incomplete or outside exact capture scope')
    for path, artifact in expected.items():
        if (actual[path]['sha256'] != artifact['sha256']
                or type(actual[path]['bytes']) is not int
                or actual[path]['bytes'] != artifact['bytes']):
            raise ValueError('Archive binary hash/length mismatch')
    manifest = {**candidate, 'manifest_sha256': fingerprint(candidate)}
    if existing is not None and existing != manifest:
        raise ValueError('Existing capture differs; preserve it and reconcile manually')
    return {'manifest': manifest, 'disposition': 'reuse' if existing else 'ready_for_conditional_commit',
            'archive_writes_authorized': False, 'native_verified': False}


def build_qualification_flow(context, message_id, attachment_ids=()):
    """Stopped manual exact-message read candidate using 6 Nov connector metadata.

This packet qualifies output shapes only. It has no archive writes and is not a
capture deployment. Invocation requires the native owner's separate authority.
"""
    plan = build_plan(context)
    exact(message_id, 'selected message ID')
    if not isinstance(attachment_ids, (list, tuple)) or len(attachment_ids) > 250:
        raise ValueError('Bounded selected attachment IDs required')
    if len(set(attachment_ids)) != len(attachment_ids):
        raise ValueError('Duplicate attachment IDs')
    c = plan['context']
    refs = {alias: {'id': '/providers/Microsoft.PowerApps/apis/' + alias,
                    'connectionName': name, 'source': 'Embedded'}
            for alias, name in c['connections'].items()}

    def mail(operation, params, after=None):
        return {'type': 'OpenApiConnection', 'runAfter': {after: ['Succeeded']} if after else {},
                'runtimeConfiguration': {'secureData': {'properties': ['inputs', 'outputs']}},
                'inputs': {'host': {'apiId': refs['shared_office365']['id'],
                                    'connectionName': 'shared_office365', 'operationId': operation},
                           'parameters': params, 'retryPolicy': {'type': 'none'}}}

    selected = {'messageId': message_id, 'mailboxAddress': c['mailbox']}
    actions = {'Read_selected_message': mail('GetEmailV2', {**selected, 'includeAttachments': False}),
               'Export_original_mime': mail('ExportEmail_V2', selected, 'Read_selected_message')}
    previous = 'Export_original_mime'
    for index, aid in enumerate(attachment_ids):
        exact(aid, 'selected attachment ID')
        name = 'Read_selected_attachment_' + str(index)
        actions[name] = mail('GetAttachment_V2', {**selected, 'attachmentId': aid}, previous)
        previous = name
    return {'properties': {'displayName': 'CHHHS RIMS | GrantConnect notice | Read qualification',
                           'state': 'Stopped', 'flowFailureAlertSubscribed': False,
                           'connectionReferences': refs,
                           'definition': {'$schema': 'https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2016-06-01/workflowdefinition.json#',
                                          'contentVersion': '1.0.0.0',
                                          'parameters': {'$connections': {'defaultValue': {}, 'type': 'Object'},
                                                         '$authentication': {'defaultValue': {}, 'type': 'SecureObject'}},
                                          'triggers': {'manual': {'type': 'Request', 'kind': 'Button', 'inputs': {'schema': {'type': 'object', 'properties': {}}},
                                                                  'runtimeConfiguration': {'concurrency': {'runs': 1}}}},
                                          'actions': actions}}}
