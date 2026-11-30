# SPDX-License-Identifier: Apache-2.0
"""Splice the accepted serialized delivery worker around the guarded digest sender.

Pure source preparation: no authentication, activation, save, run or email.
The existing authorization/content graph and sender are retained verbatim.
"""
from __future__ import annotations

import copy
import hashlib
import json

from scripts.prepare_grants_delivery_worker import build


PREFIX = 'DigestRecovery_'
SENDER = 'Send_verified_digest_email'
AUTHORITY = 'Require_authorized_consistent_digest_delivery'


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     ensure_ascii=False).encode()).hexdigest()


def _namespace(value, names):
    if isinstance(value, dict):
        return {PREFIX + k if k in names else k: _namespace(v, names)
                for k, v in value.items()}
    if isinstance(value, list):
        return [_namespace(v, names) for v in value]
    if isinstance(value, str):
        for name in sorted(names, key=len, reverse=True):
            for fn in ('body', 'outputs', 'actions'):
                value = value.replace(f"{fn}('{name}')", f"{fn}('{PREFIX}{name}')")
    return value


def prepare(flow, context, *, expected_sha256):
    """Return a stopped candidate and exact inverse, bound to a supplied preimage.

    A stable edition/recipient key suppresses another send after a claim. The
    full rendered message and source context are stored in EventIdentity, so
    replay content drift fails closed without an unsupported native hash.
    Serialized sole-writer scope is required: the existing Title is not unique.
    """
    if fingerprint(flow) != expected_sha256:
        raise ValueError('Exact preimage fingerprint required')
    p = flow['properties']
    if p.get('state') != 'Stopped':
        raise ValueError('Prepare only the stopped digest')
    d = p['definition']
    triggers = d.get('triggers', {})
    if len(triggers) != 1 or next(iter(triggers.values())).get('type') != 'Request':
        raise ValueError('Existing manual-only digest required; no schedule conversion')
    a = d['actions']
    required = {SENDER, AUTHORITY, 'Parse_digest_delivery_inputs',
                'Compose_digest_edition_window', 'Select_current_pubmed_source_manifest',
                'Compose_digest_publication_model_freshness_status'}
    if not required <= a.keys() or any(k.startswith(PREFIX) for k in a):
        raise ValueError('Exact unmodified digest action contract required')
    sender = a[SENDER]
    if (sender.get('type') != 'OpenApiConnection'
            or sender['inputs']['host'].get('operationId') != 'SendEmailV2'
            or sender.get('runAfter') != {AUTHORITY: ['Succeeded']}
            or sender['inputs'].get('retryPolicy') != {'type': 'none'}):
        raise ValueError('Existing guarded no-retry Outlook sender required')
    if a['Parse_digest_delivery_inputs']['inputs']['content'].get('sendAuthorityQualified') is not False:
        raise ValueError('Preparation must preserve the closed send-authority gate')
    for name, action in a.items():
        if name != SENDER and f"'{SENDER}'" in json.dumps(action):
            raise ValueError('Sender output has dependants; reconcile their contract first')
        if name != SENDER and SENDER in action.get('runAfter', {}):
            raise ValueError('Sender has dependants; reconcile their contract first')

    # Reuse the already-qualified worker graph, not another delivery engine.
    body = '<p><strong>TEST ONLY</strong></p>'
    revision = hashlib.sha256(body.encode()).hexdigest()
    identity = json.dumps(['SYSTEM:DIGEST', context['operator_email'].lower(), revision,
                           'email'], separators=(',', ':'))
    seed = {'Scope': 'digest', 'Channel': 'email', 'Recipient': context['operator_email'],
            'OpportunityKey': 'SYSTEM:DIGEST', 'EventType': 'digest_test',
            'Revision': revision, 'EventIdentity': identity,
            'EventKey': 'EVENT:' + hashlib.sha256(identity.encode()).hexdigest(),
            'Subject': '[TEST] RIMS digest: source preparation', 'BodyHtml': body}
    worker = build(context, seed)['properties']
    w = worker['definition']['actions']
    rendered = "body('Parse_digest_delivery_inputs')?['renderedEmail']"
    window = "outputs('Compose_digest_edition_window')"
    edition_key = ("string(createArray('digest-v1',toLower(" + rendered + "?['to']),"
                   + window + "?['editionStartISO']," + window
                   + "?['editionEndExclusiveISO']," + rendered + "?['test_mode']))")
    full_identity = ("string(createArray('SYSTEM:DIGEST:PRODUCTION:v1'," + rendered + ','
                     + window + ",outputs('Select_current_pubmed_source_manifest'),"
                     "outputs('Compose_digest_publication_model_freshness_status')))")
    w['Event']['inputs'] = {
        'EventKey': "@concat('DIGEST:',base64(" + edition_key + '))',
        'EventIdentity': '@' + full_identity,
        'OpportunityKey': 'SYSTEM:DIGEST', 'EventType': 'digest_edition',
        'Revision': '@' + rendered + "?['snapshot_as_of']",
        'Recipient': '@' + rendered + "?['to']",
        'Subject': '@' + rendered + "?['subject']",
        'BodyHtml': '@' + rendered + "?['body']", 'ReceiptOnly': False,
    }
    w['Event']['runAfter'] = {AUTHORITY: ['Succeeded']}
    # Bounds match existing Text/Note storage; reject rather than truncate.
    w['Guard_event_storage'] = {
        'type': 'Compose', 'runAfter': {'Event': ['Succeeded']},
        'inputs': "@if(and(lessOrEquals(length(outputs('Event')?['EventKey']),255),"
                  "lessOrEquals(length(outputs('Event')?['EventIdentity']),60000),"
                  "lessOrEquals(length(outputs('Event')?['Revision']),255),"
                  "not(empty(outputs('Event')?['Revision']))),true,json('DIGEST_STORAGE_BOUND_EXCEEDED'))"}
    w['Caller']['runAfter'] = {'Guard_event_storage': ['Succeeded']}
    for label, read in [('Guard_unique', 'Read_event'), ('Guard_claim', 'Read_claim')]:
        condition = w[label]['inputs']
        # A partial page is never a uniqueness/one-claim proof.
        condition = condition.replace('@if(', '@if(and(', 1).replace(
            ',true,json(', ",empty(body('" + read + "')?['odata.nextLink']),"
            "empty(body('" + read + "')?['@odata.nextLink'])),true,json(", 1)
        w[label]['inputs'] = condition
    # Keep the actual sender's recipient routing/body/subject exactly intact.
    w['If_unclaimed']['actions']['Send_once'] = copy.deepcopy(sender)
    w['If_unclaimed']['actions']['Send_once']['runAfter'] = {'Claim_event': ['Succeeded']}
    # Claim failures/ambiguous sends still reconcile; they never lead to resending.
    w['Read_claim']['runAfter'] = {'If_unclaimed': ['Succeeded', 'Failed', 'TimedOut']}
    _receipt_contract(w)
    names = set(w) | {'Claim_event', 'Send_once'}
    additions = _namespace(w, names)
    # AUTHORITY is an existing action, not a worker action to rename.
    candidate = copy.deepcopy(flow)
    target = candidate['properties']['definition']
    del target['actions'][SENDER]
    target['actions'].update(additions)
    next(iter(target['triggers'].values())).setdefault('runtimeConfiguration', {})['concurrency'] = {'runs': 1}
    refs = candidate['properties']['connectionReferences']
    sp = worker['connectionReferences']['shared_sharepointonline']
    if 'shared_sharepointonline' in refs and refs['shared_sharepointonline'] != sp:
        raise ValueError('Existing SharePoint reference differs; preserve and reconcile')
    refs.setdefault('shared_sharepointonline', sp)
    # Existing Outlook logical reference is deliberately preserved, never replaced.
    if 'shared_office365' not in refs:
        raise ValueError('Existing Outlook reference required')
    return {'kind': 'digest_production_recovery_source_v1',
            'preimage_sha256': expected_sha256, 'candidate_sha256': fingerprint(candidate),
            'candidate': candidate, 'inverse': copy.deepcopy(flow),
            'native_saved': False, 'activation_authorized': False,
            'send_authorized': False, 'requires_serialized_sole_writer': True}


def _receipt_contract(w):
    """Narrow subject-only template receipts to claim time and exact recipient.

    Sent-only is submitted, never confirmed delivery to another mailbox. Owner
    delivery requires one received copy sharing the Sent copy's Message-ID.
    """
    w['Read_receipt']['inputs']['parameters']['Uri'] = (
        "@concat('https://graph.microsoft.com/v1.0/me/messages?$select=id,subject,"
        "parentFolderId,toRecipients,internetMessageId,isDraft,createdDateTime&$top=10&$filter=subject eq ''',"
        "uriComponent(replace(outputs('Event')?['Subject'],'''','''''')),"
        "''' and createdDateTime ge ',first(body('Read_claim')?['value'])?['Created'])")
    recipient = ("if(equals(length(item()?['toRecipients']),1),and("
                 "equals(toLower(first(item()?['toRecipients'])?['emailAddress']?['address']),"
                 "toLower(outputs('Event')?['Recipient'])),equals(item()?['isDraft'],false),"
                 "not(empty(item()?['internetMessageId']))),false)")
    for name in ('Exact_receipt', 'Sent_receipt'):
        old = w[name]['inputs']['where'].removeprefix('@')
        w[name]['inputs']['where'] = '@and(' + old + ',' + recipient + ')'
    owner = "equals(toLower(outputs('Event')?['Recipient']),toLower(body('Caller')?['Email']))"
    matched = ("if(and(" + owner + ",equals(length(body('Exact_receipt')),1),"
               "equals(length(body('Sent_receipt')),1)),"
               "equals(first(body('Exact_receipt'))?['internetMessageId'],"
               "first(body('Sent_receipt'))?['internetMessageId']),false)")
    status = "if(" + matched + ",'succeeded',if(equals(length(body('Sent_receipt')),1),'submitted','unknown'))"
    update = w['Record_outcome']['inputs']['parameters']['parameters/body']
    update['Status'] = '@' + status
    update['ProviderID'] = "@if(equals(length(body('Sent_receipt')),1),first(body('Sent_receipt'))?['internetMessageId'],null)"
    # Retain old history and an explicit latest observation without invented success.
    update['AttemptHistory'] = (
        "@string(union(json(coalesce(first(body('Read_claim')?['value'])?['AttemptHistory'],'[]')),"
        "createArray(setProperty(setProperty(setProperty(json('{}'),'attempt',1),"
        "'status'," + status + "),'observed_utc',utcNow()))))")
    w['Result']['inputs'].update({'Recipient': "@outputs('Event')?['Recipient']",
                                 'ReceiptMatched': '@' + matched,
                                 'Status': '@' + status})
