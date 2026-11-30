"""Generate a guarded native signal-receipt binding for a new producer graph.

Generation only. A caller must independently qualify the exact native file,
new receipt namespace and runtime before saving or invoking this candidate.
"""
from __future__ import annotations

import base64
import copy
import hashlib
import re
from urllib.parse import urlsplit

from scripts.ppg_cloud_observation import API, PINS, SLOT, _binding, _pin
from scripts.ppg_page_integrated_acquisition import _run_after_scope_errors, build
from scripts.ppg_sourcing_signal_receipt import _canonical


def build_with_signal(profile, runtime, persistence, page, receipt, pin):
    """Bind an exact existing receipt to a fresh observation; perform no I/O."""
    binding = _binding(persistence)
    _pin(pin)
    fields = {'kind', 'reconciliationKey', 'snapshotKey', 'lead',
              'allDeclaredSitemapChildrenParsed', 'authoritativeIndexPaginationComplete',
              'sourceInputsAuthenticated', 'nativePersistenceQualified',
              'nativeAcquisitionQualified', 'catalogueWrites', 'checkpointAdvanced',
              'clinicalApplicabilityAccepted', 'receiptKey'}
    if not isinstance(receipt, dict) or set(receipt) != fields:
        raise ValueError('Exact signal receipt required')
    unsigned = {key: value for key, value in receipt.items() if key != 'receiptKey'}
    if (receipt['kind'] != 'ppg-discovery-signal-receipt-v1'
            or hashlib.sha256(_canonical(unsigned)).hexdigest() != receipt['receiptKey']
            or not isinstance(receipt['lead'], dict)
            or receipt['lead'].get('fetchURL') != page['pageURL']
            or not isinstance(receipt['lead'].get('occurrences'), list)
            or not receipt['lead']['occurrences']
            or any(receipt[k] is not False for k in ('sourceInputsAuthenticated',
                'nativePersistenceQualified', 'nativeAcquisitionQualified',
                'checkpointAdvanced', 'clinicalApplicabilityAccepted'))
            or type(receipt['catalogueWrites']) is not int or receipt['catalogueWrites'] != 0):
        raise ValueError('Exact selected-page signal receipt required')
    lead = receipt['lead']
    if (set(lead) != {'fetchURL', 'discoveryKey', 'occurrences', 'channels', 'signalState'}
            or lead['discoveryKey'] != hashlib.sha256(page['pageURL'].encode('utf-8')).hexdigest()
            or lead['signalState'] != 'needs-authoritative-verification'
            or any(type(receipt[k]) is not bool for k in ('allDeclaredSitemapChildrenParsed',
                                                           'authoritativeIndexPaginationComplete'))
            or any(not isinstance(receipt[k], str) or not re.fullmatch('[0-9a-f]{64}', receipt[k])
                   for k in ('reconciliationKey', 'snapshotKey'))):
        raise ValueError('Valid discovery lead and reconciliation keys required')
    channels = set()
    for occurrence in lead['occurrences']:
        expected = {'channel', 'sourceURL', 'sourceSHA256', 'ordinal', 'observation', 'occurrenceKey'}
        if not isinstance(occurrence, dict) or set(occurrence) != expected:
            raise ValueError('Complete originating occurrence required')
        channel = occurrence['channel']
        source = urlsplit(occurrence['sourceURL']) if isinstance(occurrence['sourceURL'], str) else None
        preimage = {key: value for key, value in occurrence.items() if key != 'occurrenceKey'}
        if (channel not in ('rss', 'sitemap', 'authoritative-index')
                or source is None or source.scheme != 'https' or not source.hostname
                or source.username or source.password or source.fragment
                or type(occurrence['ordinal']) is not int or occurrence['ordinal'] < 0
                or not isinstance(occurrence['observation'], dict)
                or not isinstance(occurrence['sourceSHA256'], str)
                or not re.fullmatch('[0-9a-f]{64}', occurrence['sourceSHA256'])
                or hashlib.sha256(_canonical(preimage)).hexdigest() != occurrence['occurrenceKey']):
            raise ValueError('Valid originating occurrence required')
        observation = occurrence['observation']
        if (observation.get('fetchURL') != lead['fetchURL']
                or type(observation.get('ordinal')) is not int
                or observation['ordinal'] != occurrence['ordinal']
                or (channel == 'sitemap' and
                    (observation.get('discoveredIn') != occurrence['sourceURL']
                     or observation.get('discoverySHA256') != occurrence['sourceSHA256']))
                or (channel == 'authoritative-index' and
                    observation.get('status') != 'allowed-link-observation')):
            raise ValueError('Occurrence does not match its lead and source')
        channels.add(channel)
    if lead['channels'] != sorted(channels):
        raise ValueError('Discovery channel summary differs from occurrences')
    raw = _canonical(receipt)
    path = pin['ServerRelativeUrl']
    if (len(raw) > 1024 * 1024 or pin['Length'] != str(len(raw))
            or pin['UIVersionLabel'] != '1.0'
            or not path.startswith(binding['folder'] + '/')
            or any(c in path for c in ("'", '%', '?', '#', '\\'))
            or any(part in ('', '.', '..') for part in path.split('/')[1:])):
        raise ValueError('Exact bounded immutable receipt pin required')
    flow = build(profile, runtime, persistence, page)
    actions = flow['properties']['definition']['actions']['Select_fixed_source']['actions']['Require_ready']['actions']['Require_expected_metadata']['actions']['Require_stable_metadata']['actions']['Require_integrated_integrity']['actions']
    if actions['Expected_observation']['runAfter'] != {'Read_existing_observation': ['Succeeded']}:
        raise ValueError('Unexpected observation dependency')
    site = binding['site']
    uri = "_api/web/GetFileById('" + pin['UniqueId'] + "')?$select=" + ','.join(PINS)

    def http(previous):
        return {'type': 'OpenApiConnection', 'runAfter': {previous: ['Succeeded']},
                'inputs': {'host': {'apiId': API, 'connectionName': SLOT, 'operationId': 'HttpRequest'},
                           'parameters': {'dataset': site, 'parameters/method': 'GET',
                                          'parameters/uri': uri,
                                          'parameters/headers': {'Accept': 'application/json;odata=nometadata'}},
                           'retryPolicy': {'type': 'none'}}}

    actions['Signal_read_before'] = http('Read_existing_observation')
    actions['Signal_read_content'] = {'type': 'OpenApiConnection',
        'runAfter': {'Signal_read_before': ['Succeeded']},
        'inputs': {'host': {'apiId': API, 'connectionName': SLOT, 'operationId': 'GetFileContentByPath'},
                   'parameters': {'dataset': site, 'path': path[len(urlsplit(site).path):],
                                  'inferContentType': False}, 'retryPolicy': {'type': 'none'}}}
    actions['Signal_read_after'] = http('Signal_read_content')
    quote = lambda value: "'" + value.replace("'", "''") + "'"
    conditions = ["equals(body('Signal_read_content')?['$content']," +
                  quote(base64.b64encode(raw).decode('ascii')) + ')']
    for key in PINS:
        conditions.append("equals(string(body('Signal_read_before')?['" + key + "'])," + quote(pin[key]) + ')')
        conditions.append("equals(string(body('Signal_read_after')?['" + key + "'])," + quote(pin[key]) + ')')
    actions['Signal_require_exact'] = {'type': 'If', 'runAfter': {'Signal_read_after': ['Succeeded']},
        'expression': '@and(' + ','.join(conditions) + ')', 'actions': {},
        'else': {'actions': {'Hold_signal_receipt': {'type': 'Terminate', 'runAfter': {},
            'inputs': {'runStatus': 'Failed', 'runError': {'code': 'SignalReceiptChanged',
                       'message': 'Preserve the signal receipt and reconcile its exact pin and bytes.'}}}}}}
    observation = actions['Expected_observation']
    observation['runAfter'] = {'Signal_require_exact': ['Succeeded']}
    observation['inputs']['discoverySignal'] = "@json(base64ToString(body('Signal_read_content')?['$content']))"
    # Recheck after the observation write and before its report or association
    # writes, so a concurrent edit cannot turn a stale read into completion.
    actions['Signal_final_before'] = http('Require_saved_observation')
    actions['Signal_final_content'] = copy.deepcopy(actions['Signal_read_content'])
    actions['Signal_final_content']['runAfter'] = {'Signal_final_before': ['Succeeded']}
    actions['Signal_final_after'] = http('Signal_final_content')
    final_expression = actions['Signal_require_exact']['expression']
    for old, new in (('Signal_read_content', 'Signal_final_content'),
                     ('Signal_read_before', 'Signal_final_before'),
                     ('Signal_read_after', 'Signal_final_after')):
        final_expression = final_expression.replace(old, new)
    actions['Signal_require_final'] = copy.deepcopy(actions['Signal_require_exact'])
    actions['Signal_require_final']['runAfter'] = {'Signal_final_after': ['Succeeded']}
    actions['Signal_require_final']['expression'] = final_expression
    actions['Signal_require_final']['else']['actions']['Hold_signal_receipt_final'] = (
        actions['Signal_require_final']['else']['actions'].pop('Hold_signal_receipt'))
    for name in ('Report_persisted_observation', 'Association_observation_bytes'):
        if actions[name]['runAfter'] != {'Require_saved_observation': ['Succeeded']}:
            raise ValueError('Unexpected post-observation dependency')
        actions[name]['runAfter'] = {'Signal_require_final': ['Succeeded']}
    if _run_after_scope_errors(flow['properties']['definition']['actions']):
        raise ValueError('Invalid signal graph dependency')
    return copy.deepcopy(flow)
