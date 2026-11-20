"""Prepare publication provenance, enrichment and citation coverage for T18.

Local candidate only. Requires accepted T18 source-pair measures before deployment.
All existing queries/navigation remain; the retained detail table stays scrollable.
SPDX-License-Identifier: Apache-2.0
"""
import base64
import copy
import json

from scripts.deploy_report_definition import fingerprint, parts
from scripts.dashboard_reader_source import visual, direct
from scripts.prepare_t18_indicator_model import DISPOSITIONS, TABLE

PAGE = 'definition/pages/ReportSection/'
CITATIONS_PAGE = 'definition/pages/CrossrefObservations/'
MODEL_PART = f'definition/tables/{TABLE}.tmdl'

COVERAGE_MEASURES = {
    'T18 Source outside snapshot pairs': '''VAR FacilityFiltered = ISFILTERED(Facility) || ISFILTERED(PublicationFacility)
VAR MatchedKeys = VALUES(PublicationFacility[CanonicalKey])
VAR Works = FILTER(VALUES(Publication[CanonicalKey]),
    NOT FacilityFiltered || Publication[CanonicalKey] IN MatchedKeys)
VAR Observed = CALCULATETABLE(VALUES(PublicationSourceEvidence[CanonicalKey]),
    REMOVEFILTERS(PublicationSourceEvidence[Disposition]))
RETURN IF(HASONEFILTER(PublicationSourceEvidence[Source]),
    COALESCE(COUNTROWS(EXCEPT(Works, Observed)), 0))''',
    'T18 Crossref observed works': '''CALCULATE([Publications],
    KEEPFILTERS(NOT ISBLANK(Publication[RegisterCrossrefCitationCount])),
    KEEPFILTERS(Publication[RegisterCrossrefCitationCount] >= 0))''',
    'T18 OpenCitations observed works': '''VAR Observed = CALCULATETABLE(VALUES(OpenCitationsObservations[CanonicalKey]),
    KEEPFILTERS(OpenCitationsObservations[BindingStatus] = "Unique exact DOI"),
    KEEPFILTERS(NOT ISBLANK(OpenCitationsObservations[CitationCount])),
    KEEPFILTERS(OpenCitationsObservations[CitationCount] >= 0))
RETURN CALCULATE([Publications], KEEPFILTERS(TREATAS(Observed, Publication[CanonicalKey])))''',
}


def replace_parts(before, updates):
    result = copy.deepcopy(before)
    indexed = {part['path']: part for part in result['definition']['parts']}
    for path, data in updates.items():
        payload = base64.b64encode(data).decode()
        if path in indexed:
            indexed[path]['payload'] = payload
        else:
            result['definition']['parts'].append({'path': path, 'payloadType': 'InlineBase64', 'payload': payload})
    return result


def prepare_coverage_model(before, *, expected_sha256):
    """Add measures to the existing dictionary table without changing imports."""
    if fingerprint(before) != expected_sha256:
        raise ValueError('Complete model preimage drift')
    source = parts(before)[MODEL_PART]
    if any(name.encode() in source for name in COVERAGE_MEASURES):
        raise ValueError('Publication coverage already present')
    anchor = source.find(b'\n\tcolumn ')
    if anchor < 0:
        raise ValueError('Indicator dictionary columns missing')
    lines = ['']
    for name, expression in COVERAGE_MEASURES.items():
        lines.append(f"\tmeasure '{name}' =")
        lines.extend('\t\t\t' + line for line in expression.splitlines())
        lines.extend(['\t\tformatString: #,0', '\t\tdisplayFolder: T18 publication source coverage', ''])
    return replace_parts(before, {MODEL_PART: source[:anchor] + '\n'.join(lines).encode() + source[anchor:]})


def prepare_coverage_report(before, *, expected_sha256):
    """Extend the existing source and citations pages, retaining both page IDs."""
    if fingerprint(before) != expected_sha256:
        raise ValueError('Complete report preimage drift')
    files = parts(before)
    dispositions_path = PAGE + 'visuals/t18-provider-dispositions/visual.json'
    dispositions = json.loads(files[dispositions_path])
    projections = dispositions['visual']['query']['queryState']['Values']['projections']
    coverage = direct(TABLE, 'T18 Source outside snapshot pairs', measure=True, label='Outside snapshot')
    if any(p['queryRef'] == coverage['queryRef'] for p in projections):
        raise ValueError('Outside-snapshot coverage already present')
    projections.append(coverage)

    page_path = CITATIONS_PAGE + 'page.json'
    page = json.loads(files[page_path])
    if page.get('displayName') != 'Crossref observations' or (page['width'], page['height']) != (1200, 720):
        raise ValueError('Citation page identity or layout drift')
    page.update(displayName='Citation source observations', width=1920)
    docs = {dispositions_path: dispositions, page_path: page}
    for name in ('crossref-heading', 'crossref-scope', 'crossref-coverage', 'crossref-records'):
        path = CITATIONS_PAGE + 'visuals/' + name + '/visual.json'
        content = json.loads(files[path])
        content['position']['width'] = 924
        docs[path] = content

    left, width = 972, 924
    source = 'OpenCitationsObservations'
    visuals = [
        visual(files, 'opencitations-heading', 'textbox', (left, 8, width, 56), 'OpenCitations',
               text='OpenCitations observations'),
        visual(files, 'opencitations-scope', 'textbox', (left, 72, width, 64), 'OpenCitations scope',
               text='Retained provider observations. Canonical work coverage requires a unique exact DOI. Citation counts from different providers have different coverage.'),
        visual(files, 'opencitations-coverage', 'tableEx', (left, 144, width, 120), 'OpenCitations coverage',
               roles={'Values': [
                   direct(TABLE, 'T18 OpenCitations observed works', measure=True, label='Works with citation counts'),
                   direct(source, 'Ambiguous DOI observations', measure=True, label='Ambiguous DOIs'),
                   direct(source, 'Retained incoming citations', measure=True, label='Incoming link observations'),
               ]}),
        visual(files, 'opencitations-records', 'tableEx', (left, 280, width, 408), 'OpenCitations DOI evidence',
               roles={'Values': [direct(source, field, label=label) for field, label in (
                   ('DOI', 'DOI'), ('BindingStatus', 'Publication link'), ('CitationCount', 'Citation count'),
                   ('MetadataDisposition', 'Metadata'), ('CountObservedUTC', 'Count observed UTC'),
               )]}),
    ]
    for index, item in enumerate(visuals, start=5):
        path = CITATIONS_PAGE + 'visuals/' + item['name'] + '/visual.json'
        if path in files:
            raise ValueError('OpenCitations visual already exists')
        item['position'].update(z=index * 100, tabOrder=index * 1000)
        docs[path] = item
    return replace_parts(before, {p: (json.dumps(doc, indent=2) + '\n').encode() for p, doc in docs.items()})


def prepare(before, *, expected_sha256):
    if fingerprint(before) != expected_sha256:
        raise ValueError('Complete report preimage drift')
    files = parts(before)
    if json.loads(files[PAGE + 'page.json']).get('displayName') != 'Publication Sources & Quality':
        raise ValueError('Source-quality page identity drift')
    target = PAGE + 'visuals/t18-provider-dispositions/visual.json'
    if target in files:
        raise ValueError('Provider visual already exists')
    table_path = PAGE + 'visuals/reconciliation-register/visual.json'
    table = json.loads(files[table_path])
    if table['position']['y'] != 552 or table['position']['height'] != 352:
        raise ValueError('Source detail layout drift')
    table['position'].update(y=712, height=192)
    bindings = []
    for suffix in DISPOSITIONS:
        measure = 'T18 Source ' + suffix + ' pairs'
        bindings.append({'field': {'Measure': {'Expression': {'SourceRef': {'Entity': TABLE}},
                                             'Property': measure}},
                         'queryRef': TABLE + '.' + measure,
                         'displayName': suffix.capitalize()})
    decoded = {k: v.decode('utf-8-sig') for k, v in files.items() if k.endswith('.json')}
    chart = visual(decoded, 't18-provider-dispositions', 'tableEx', (32, 504, 1856, 192),
                   'Retained work/provider pairs by disposition; not publication totals',
                   roles={'Values': [direct('PublicationSourceEvidence', 'Source')] + bindings})
    chart['position'].update(z=850, tabOrder=8500)
    containers = chart['visual']['visualContainerObjects']
    containers['title'][0]['properties'].pop('fontSize', None)
    containers.pop('padding', None)
    containers['subTitle'] = [{'properties': {'show': {'expr': {'Literal': {'Value': 'false'}}}}}]
    containers['padding'] = [{'properties': {
        side: {'expr': {'Literal': {'Value': str(value) + 'D'}}}
        for side, value in [('top', 4), ('bottom', 4), ('left', 8), ('right', 8)]}}]
    containers['spacing'] = [{'properties': {
        key: {'expr': {'Literal': {'Value': value}}} for key, value in [
            ('customizeSpacing', 'true'), ('spaceAbovePlotArea', '0D'),
            ('spaceBelowSubTitle', '0D'), ('spaceAboveDivider', '0D'), ('verticalSpacing', '0D')]}}]
    chart['visual']['objects'] = {
        'columnHeaders': [{'properties': {
            'fontSize': {'expr': {'Literal': {'Value': '14D'}}},
            'autoSizeColumnWidth': {'expr': {'Literal': {'Value': 'true'}}},
            'columnAdjustment': {'expr': {'Literal': {'Value': "'growToFit'"}}}}}],
        'values': [{'properties': {'fontSize': {'expr': {'Literal': {'Value': '16D'}}}}}],
        'grid': [{'properties': {'rowPadding': {'expr': {'Literal': {'Value': '0D'}}}}}],
        'total': [{'properties': {'show': {'expr': {'Literal': {'Value': 'false'}}}}}],
    }
    # A native table exposes all three providers and exact counts without relying
    # on colour or a category scrollbar. Native readability is still required.
    updates = {table_path: table, target: chart}
    for name in ['source-overlap', 'dedup-method', 'facility-contributions']:
        path = PAGE + 'visuals/' + name + '/visual.json'
        if path in files:
            doc = json.loads(files[path])
            if doc['position'].get('y') != 224 or doc['position'].get('height') != 312:
                raise ValueError('Source overview layout drift: ' + name)
            doc['position']['height'] = 264
            updates[path] = doc
    return replace_parts(before, {p: (json.dumps(doc, indent=2) + '\n').encode() for p, doc in updates.items()})
