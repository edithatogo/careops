"""Add discovery and exclusion-audit pages to the existing report, locally.

SPDX-License-Identifier: Apache-2.0
"""
import base64
import copy
import json
from scripts.deploy_report_definition import parts, fingerprint
from scripts.prepare_dashboard_overview import projection, literal

TABLE = 'DiscoveryRecords'
PAGES = ('SourceDiscovery', 'ExcludedSourceRecords')


def prepare(report, *, expected_sha256, model_packet):
    if fingerprint(report) != expected_sha256 or report.get('definition', {}).get('format') != 'PBIR':
        raise ValueError('Exact current modern PBIR preimage required')
    if ('definition/tables/DiscoveryRecords.tmdl' not in parts(model_packet['candidate'])
            or model_packet.get('confirmed_tables_changed') is not False):
        raise ValueError('Separate source discovery model dependency required')
    original = parts(report)
    order = json.loads(original['definition/pages/pages.json'])
    if any(page in order['pageOrder'] for page in PAGES):
        raise ValueError('Existing discovery pages require reconciliation')
    templates = {}
    for path, payload in original.items():
        if path.endswith('/visual.json'):
            value = json.loads(payload)
            kind = value.get('visual', {}).get('visualType')
            if kind in ('textbox', 'tableEx', 'slicer'):
                templates.setdefault(kind, value)
    if len(templates) != 3:
        raise ValueError('Existing table, slicer and text templates required')
    result = copy.deepcopy(report)
    changed = []

    def emit(path, value):
        payload = base64.b64encode((json.dumps(value, ensure_ascii=False, indent=2)+'\n').encode()).decode()
        part = next((p for p in result['definition']['parts'] if p['path'] == path), None)
        if part is None:
            part = {'path': path, 'payloadType': 'InlineBase64'}
            result['definition']['parts'].append(part)
        part['payload'] = payload
        changed.append(path)

    def category_filter(state):
        return {'name': 'discovery-relevance-'+state.lower(), 'type': 'Categorical',
                'field': projection(TABLE, 'RelevanceState')['field'],
                'filter': {'Version': 2, 'From': [{'Name': 'd', 'Entity': TABLE, 'Type': 0}],
                           'Where': [{'Condition': {'In': {'Expressions': [{'Column': {'Expression': {'SourceRef': {'Source': 'd'}}, 'Property': 'RelevanceState'}}],
                                                         'Values': [[{'Literal': {'Value': "'"+state+"'"}}]]}}}]}}

    for page, title, state in zip(PAGES, ('Discover source records', 'Excluded source records'), ('Included', 'Excluded')):
        root = 'definition/pages/'+page
        emit(root+'/page.json', {'$schema': 'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json',
                                'name': page, 'displayName': title, 'width': 1920, 'height': 1080, 'displayOption': 'FitToPage',
                                'filterConfig': {'filters': [category_filter(state)]}})
        def visual(name, kind, rect, columns=None, words=None):
            value = copy.deepcopy(templates[kind])
            value['name'] = page+'-'+name
            value['position'] = dict(zip(('x', 'y', 'width', 'height'), rect), z=len(changed), tabOrder=len(changed)*100)
            value.pop('filterConfig', None)
            value['visual'] = {'visualType': kind}
            if columns:
                role = 'Values'
                values = [projection(TABLE, column, label=label) for column, label in columns]
                if kind == 'slicer':
                    for item in values:
                        item['active'] = True
                value['visual']['query'] = {'queryState': {role: {'projections': values}}}
            if words:
                value['visual']['objects'] = {'general': [{'properties': {'paragraphs': [{'textRuns': [{'value': words, 'textStyle': {'fontFamily': 'Segoe UI', 'fontSize': '16pt'}}]}]}}]}
            if kind == 'slicer':
                value['visual']['objects'] = {'data': [{'properties': {'mode': literal("'Dropdown'")}}]}
            if kind == 'tableEx':
                value['visual']['objects'] = {'columnHeaders': [{'properties': {
                    'autoSizeColumnWidth': literal('true'), 'columnAdjustment': literal("'growToFit'")}}]}
            emit(root+'/visuals/'+name+'/visual.json', value)
        visual('heading', 'textbox', (32, 16, 1856, 64), words=title)
        visual('guidance', 'textbox', (32, 88, 1856, 112), words=(
            'Records appear before relevance review. Source status and dates describe the retained evidence; they do not establish current availability. Candidate links remain separate from confirmed relationship totals. Exclusions persist across refreshes and can be undone.'
            if state == 'Included' else
            'These records were explicitly excluded from discovery. The source records and decision history remain retained. Undo the relevance decision to include a record again; source refreshes do not reset it.'))
        visual('source', 'slicer', (32, 216, 592, 112), [('Source', 'Source')])
        visual('status', 'slicer', (656, 216, 592, 112), [('SourceStatus', 'Source status')])
        visual('title', 'slicer', (1280, 216, 608, 112), [('Title', 'Record title')])
        visual('records', 'tableEx', (32, 352, 1856, 696), [(c, label) for c, label in [
            ('Title', 'Record'), ('Source', 'Source'), ('SourceStatus', 'Source status'), ('ReviewStatus', 'Review status'),
            ('Verification', 'Evidence status'), ('ObservedUTC', 'Observed UTC'), ('SourceURL', 'Source link'),
            ('RecordScope', 'Record type'), ('RecordKey', 'Stable record key'), ('RelevanceReason', 'Relevance reason')]])
        order['pageOrder'].append(page)
    emit('definition/pages/pages.json', order)
    return {'candidate': result, 'recovery': report, 'changed_paths': changed,
            'native_acceptance': False, 'rendering_verified': False, 'original_pages_preserved': True}
