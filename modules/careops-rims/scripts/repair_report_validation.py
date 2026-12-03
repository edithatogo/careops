"""Repair PBIR validation metadata without changing fields or calculations.
SPDX-License-Identifier: Apache-2.0
"""
import copy
import math
import re

SCHEMAS = {
    '/report/3.4.0/': '/report/3.3.0/',
    '/visualContainer/2.14.0/': '/visualContainer/2.13.0/',
}


def repair(files):
    """Return parsed-file edits; retain all queries, styling and bindings.

    The total.show -> total.totals mapping is qualified by the installed
    tableEx capability. Theme identity follows the existing registered resource.
    """
    result = copy.deepcopy(files)
    changes = []
    for path, value in result.items():
        schema = value.get('$schema', '')
        for missing, published in SCHEMAS.items():
            if missing in schema:
                value['$schema'] = schema.replace(missing, published)
                changes.append({'path': path, 'kind': 'published-schema'})
        if not path.endswith('/visual.json'):
            continue
        visual = value.get('visual', {})
        for role, state in visual.get('query', {}).get('queryState', {}).items():
            for projection in state.get('projections', []):
                if not projection.get('nativeQueryRef'):
                    label = projection.get('displayName') or projection.get('queryRef')
                    if not isinstance(label, str) or not label.strip():
                        raise ValueError('Missing projection identity; reconcile instead of guessing')
                    projection['nativeQueryRef'] = label
                    changes.append({'path': path, 'kind': 'nativeQueryRef', 'role': role})
        if visual.get('visualType') == 'tableEx':
            for instance in visual.get('objects', {}).get('total', []):
                properties = instance.get('properties', {})
                if 'show' in properties:
                    if 'totals' in properties and properties['totals'] != properties['show']:
                        raise ValueError('Conflicting total visibility properties')
                    properties['totals'] = properties.pop('show')
                    changes.append({'path': path, 'kind': 'total.totals'})
        if visual.get('visualType') == 'textbox':
            paragraphs = visual.get('objects', {}).get('general', [{}])[0].get('properties', {}).get('paragraphs', [])
            fonts = []
            for paragraph in paragraphs:
                for run in paragraph.get('textRuns', []):
                    match = re.match(r'^[+-]?(?:\d+(?:\.\d*)?|\.\d+)', str(run.get('textStyle', {}).get('fontSize', '0')))
                    if match:
                        fonts.append(float(match[0]))
            if fonts and 'position' in value:
                # Qualified installed CLI's single-line text sizing floor.
                floor = max(18, math.ceil(max(fonts) * 25 / 16))
                vco = visual.get('visualContainerObjects', {})
                padding = vco.get('padding', [{'properties': {}}])[0].get('properties', {})
                def pixels(side):
                    return float(str(padding.get(side, {}).get('expr', {}).get('Literal', {}).get('Value', '8D')).removesuffix('D'))
                if value['position']['height'] < floor + pixels('top') + pixels('bottom'):
                    vco = visual.setdefault('visualContainerObjects', {})
                    props = vco.setdefault('padding', [{'properties': {}}])[0].setdefault('properties', {})
                    for side in ('top', 'bottom'):
                        props[side] = {'expr': {'Literal': {'Value': '0D'}}}
                    value['position']['height'] = max(value['position']['height'], floor)
                    changes.append({'path': path, 'kind': 'textbox-fit'})
    report = result['definition/report.json']
    theme = report.get('themeCollection', {}).get('customTheme')
    if theme:
        package = next(p for p in report['resourcePackages'] if p['name'] == theme['type'])
        item = next(i for i in package['items'] if i['name'] == theme['name'])
        path = 'StaticResources/'+package['name']+'/'+item['path']
        payload = result[path]
        if payload.get('name') != theme['name']:
            payload['name'] = theme['name']
            changes.append({'path': path, 'kind': 'registered-theme-name'})
    return result, changes
