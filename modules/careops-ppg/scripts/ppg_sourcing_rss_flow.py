"""Fixed public-feed manual reader using the Standard RSS action only."""
from __future__ import annotations

import re

from scripts.ppg_integrated_acquisition import _native_projection
from scripts.ppg_sourcing_preflight import validate as standard_gate

API = '/providers/Microsoft.PowerApps/apis/shared_rss'
URL = 'https://www.safetyandquality.gov.au/rss.xml'


def build(reference):
    if (not isinstance(reference, dict) or set(reference) != {'id', 'connectionName', 'source'}
            or reference['id'] != API or reference['source'] != 'Embedded'
            or not isinstance(reference['connectionName'], str)
            or not re.fullmatch('[A-Za-z0-9_-]{1,160}', reference['connectionName'])):
        raise ValueError('one exact embedded Standard RSS connection required')
    actions = {
        'Require_selected_feed': {'type': 'If', 'runAfter': {},
            'expression': "@equals(triggerBody()?['sourceKey'],'nsqhs-rss')", 'actions': {},
            'else': {'actions': {'Hold_unknown_feed': {'type': 'Terminate', 'runAfter': {},
                'inputs': {'runStatus': 'Failed', 'runError': {'code': 'SourceNotSelected',
                    'message': 'Only the selected public Commission feed is allowed.'}}}}}},
        'Read_selected_feed': {'type': 'OpenApiConnection', 'runAfter': {'Require_selected_feed': ['Succeeded']},
            'inputs': {'host': {'apiId': API, 'connectionName': 'shared_rss', 'operationId': 'ListFeedItems'},
                       'parameters': {'feedUrl': URL}, 'retryPolicy': {'type': 'none'}}},
        'Report_feed': {'type': 'Compose', 'runAfter': {'Read_selected_feed': ['Succeeded']},
            'inputs': {'kind': 'ppg-native-rss-observations-v1', 'sourceURL': URL,
                       'workflowId': "@workflow()?['name']", 'runId': "@workflow()?['run']?['name']",
                       'items': "@body('Read_selected_feed')", 'sinceFilterApplied': False,
                       'sourceHistoryComplete': False, 'publicationIdentityAssigned': False,
                       'checkpointAdvanced': False, 'catalogueWrites': 0, 'scheduledOperationEnabled': False,
                       'clinicalApplicabilityAccepted': False}}}
    flow = {'properties': {'displayName': 'PPG | Manual NSQHS RSS discovery', 'state': 'Stopped',
        'flowFailureAlertSubscribed': False, 'connectionReferences': {'shared_rss': dict(reference)},
        'definition': {'$schema': 'https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2016-06-01/workflowdefinition.json#',
            'contentVersion': '1.0.0.0', 'parameters': {
                '$authentication': {'type': 'SecureObject', 'defaultValue': {}},
                '$connections': {'type': 'Object', 'defaultValue': {}}},
            'triggers': {'manual': {'type': 'Request', 'kind': 'Button', 'inputs': {'schema': {
                'type': 'object', 'additionalProperties': False, 'properties': {'sourceKey': {
                    'type': 'string', 'title': 'Source key', 'enum': ['nsqhs-rss'],
                    'x-ms-dynamically-added': True, 'x-ms-content-hint': 'TEXT'}}, 'required': ['sourceKey']}}}},
            'actions': actions, 'outputs': {}}}}
    if standard_gate(flow): raise ValueError('Standard RSS surface differs')
    return flow


def validate(flow, reference):
    try:
        return [] if (not standard_gate(flow) and _native_projection(flow) == _native_projection(build(reference))
            and flow['properties'].get('state') == 'Stopped'
            and flow['properties'].get('flowFailureAlertSubscribed') is False) else ['exact-stopped-RSS-reader-required']
    except (ValueError, KeyError, TypeError, AttributeError):
        return ['exact-stopped-RSS-reader-required']
