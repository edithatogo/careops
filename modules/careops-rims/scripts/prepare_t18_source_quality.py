"""Prepare publication provenance, enrichment and citation coverage for T18.

Local candidate only. Requires accepted T18 source-pair measures before deployment.
All existing queries/navigation remain; the retained detail table stays scrollable.
SPDX-License-Identifier: Apache-2.0
"""
import base64
import copy
import hashlib
import json
from uuid import NAMESPACE_URL, uuid5

from scripts.dashboard_reader_source import direct, visual
from scripts.deploy_report_definition import fingerprint, parts
from scripts.prepare_crossref_registered_reader import CROSSREF_COVERAGE_EXPRESSION
from scripts.prepare_t18_indicator_model import DISPOSITIONS, TABLE

PAGE = 'definition/pages/ReportSection/'
CITATIONS_PAGE = 'definition/pages/CrossrefObservations/'
MODEL_PART = f'definition/tables/{TABLE}.tmdl'

# Source fields are JSON scalars. Decode the optional escaped slash in provider
# identifiers and keep the entire selected observation together.
REACH_PROJECTION = '''VAR FacilityFiltered = ISFILTERED(Facility) || ISFILTERED(PublicationFacility)
VAR FacilityKeys = VALUES(PublicationFacility[CanonicalKey])
VAR VisibleWorks = FILTER(VALUES(Publication[CanonicalKey]),
    NOT FacilityFiltered || Publication[CanonicalKey] IN FacilityKeys)
VAR Matches =
    CALCULATETABLE(VALUES(PublicationSourceEvidence[CanonicalKey]),
        REMOVEFILTERS(PublicationSourceEvidence),
        PublicationSourceEvidence[Source] = "OpenAlex",
        PublicationSourceEvidence[Disposition] = "matched",
        TREATAS(VisibleWorks, PublicationSourceEvidence[CanonicalKey]))
VAR Fields =
    CALCULATETABLE(PublicationSourceFields,
        REMOVEFILTERS(PublicationSourceFields),
        PublicationSourceFields[Source] = "OpenAlex",
        PublicationSourceFields[ValueType] = "scalar",
        PublicationSourceFields[FieldPath] IN {"id", "fwci", "publication_year", "type", "primary_topic.subfield.id"},
        TREATAS(Matches, PublicationSourceFields[CanonicalKey]))
VAR Observations = GROUPBY(Fields, PublicationSourceFields[CanonicalKey], PublicationSourceFields[ObservedUTC],
    "PathRows", COUNTX(CURRENTGROUP(), 1),
    "ProviderID", MAXX(CURRENTGROUP(), IF(PublicationSourceFields[FieldPath] = "id", PublicationSourceFields[ValueJSON])),
    "YearValue", MAXX(CURRENTGROUP(), IF(PublicationSourceFields[FieldPath] = "publication_year", PublicationSourceFields[ValueJSON])),
    "Type", MAXX(CURRENTGROUP(), IF(PublicationSourceFields[FieldPath] = "type", PublicationSourceFields[ValueJSON])),
    "Subfield", MAXX(CURRENTGROUP(), IF(PublicationSourceFields[FieldPath] = "primary_topic.subfield.id", PublicationSourceFields[ValueJSON])),
    "FWCIValue", MAXX(CURRENTGROUP(), IF(PublicationSourceFields[FieldPath] = "fwci", PublicationSourceFields[ValueJSON])))
VAR Scores = ADDCOLUMNS(Observations, "Score",
    VAR WorkKey = PublicationSourceFields[CanonicalKey]
    VAR CanonicalYear = LOOKUPVALUE(Publication[PublicationYear], Publication[CanonicalKey], WorkKey)
    VAR ProviderYear = IFERROR(VALUE([YearValue]), BLANK())
    VAR FWCI = IFERROR(VALUE([FWCIValue]), BLANK())
    VAR WorkID = SUBSTITUTE([ProviderID], UNICHAR(92) & "/", "/")
    VAR SubfieldID = SUBSTITUTE([Subfield], UNICHAR(92) & "/", "/")
    VAR Stamp = PublicationSourceFields[ObservedUTC]
    VAR Observed = IFERROR(DATE(VALUE(LEFT(Stamp, 4)), VALUE(MID(Stamp, 6, 2)), VALUE(MID(Stamp, 9, 2))), BLANK())
    RETURN IF([PathRows] = 5
        && LEFT(WorkID, 23) = UNICHAR(34) & "https://openalex.org/W"
        && LEN([Type]) > 2 && LEFT([Type], 1) = UNICHAR(34) && RIGHT([Type], 1) = UNICHAR(34)
        && LEFT(SubfieldID, LEN(UNICHAR(34) & "https://openalex.org/subfields/")) = UNICHAR(34) & "https://openalex.org/subfields/" && RIGHT(SubfieldID, 1) = UNICHAR(34)
        && NOT ISBLANK(ProviderYear) && ProviderYear = CanonicalYear
        && NOT ISBLANK(Observed) && FORMAT(Observed, "yyyy-MM-dd") = LEFT(Stamp, 10)
        && (RIGHT(Stamp, 1) = "Z" || RIGHT(Stamp, 6) = "+00:00")
        && YEAR(Observed) > ProviderYear + 3
        && NOT ISBLANK(FWCI) && FWCI >= 0, FWCI))
VAR Works = GROUPBY(Scores, PublicationSourceFields[CanonicalKey],
    "Candidates", COUNTX(CURRENTGROUP(), 1),
    "FWCI", MAXX(CURRENTGROUP(), [Score]))
VAR Eligible = FILTER(Works, [Candidates] = 1 && NOT ISBLANK([FWCI]))'''
REACH_MEASURES = {
    'K03 OpenAlex works with complete citation windows': (
        REACH_PROJECTION + '\nRETURN IF(COUNTROWS(VisibleWorks) > 0, COALESCE(COUNTROWS(Eligible), 0))',
        '#,0'),
    'K03 OpenAlex median field-weighted citation impact': (
        REACH_PROJECTION + '\nRETURN MEDIANX(Eligible, [FWCI])',
        '0.00'),
    'K03 OpenAlex citation evidence coverage': (
        REACH_PROJECTION + '\nRETURN DIVIDE(COALESCE(COUNTROWS(Eligible), 0), COUNTROWS(VisibleWorks))',
        '0.0%'),
    'T18 Retained source field paths': ('''VAR Provider = SELECTEDVALUE(PublicationSourceEvidence[Source])
VAR Matched = CALCULATETABLE(VALUES(PublicationSourceEvidence[CanonicalKey]),
    REMOVEFILTERS(PublicationSourceEvidence[Disposition]),
    PublicationSourceEvidence[Disposition] = "matched",
    TREATAS(VALUES(Publication[CanonicalKey]), PublicationSourceEvidence[CanonicalKey]))
RETURN IF(NOT ISBLANK(Provider), CALCULATE(DISTINCTCOUNT(PublicationSourceFields[FieldPath]),
    PublicationSourceFields[Source] = Provider,
    TREATAS(Matched, PublicationSourceFields[CanonicalKey])))''', '#,0'),
}


def prepare_publication_reach_model(before, *, expected_sha256):
    """Add provider-qualified reach and coverage without changing publication rows."""
    if fingerprint(before) != expected_sha256:
        raise ValueError('Complete model preimage drift')
    files = parts(before)
    for table, names in {
        'Publication': ('CanonicalKey', 'PublicationYear'),
        'PublicationSourceEvidence': ('Source', 'Disposition', 'CanonicalKey'),
        'PublicationSourceFields': ('CanonicalKey', 'Source', 'ObservedUTC', 'FieldPath', 'ValueJSON', 'ValueType'),
        'PublicationFacility': ('CanonicalKey',),
    }.items():
        source = files[f'definition/tables/{table}.tmdl'].decode()
        if any(f'\tcolumn {name}\n' not in source and f'\tcolumn {name} =' not in source for name in names):
            raise ValueError('Publication reach source changed: ' + table)
    source = files[MODEL_PART]
    anchor = source.find(b'\n\tcolumn ')
    if anchor < 0 or any(name.encode() in source for name in REACH_MEASURES):
        raise ValueError('Publication reach measure insertion cannot be reconciled')
    lines = ['']
    for name, (expression, number_format) in REACH_MEASURES.items():
        lines.append(f"\tmeasure '{name}' =")
        lines.extend('\t\t\t' + line for line in expression.splitlines())
        lines.extend([f'\t\tformatString: {number_format}', '\t\tdisplayFolder: T18 publication evidence', ''])
    return replace_parts(before, {MODEL_PART: source[:anchor] + '\n'.join(lines).encode() + source[anchor:]})


def prepare_publication_reach_report(before, *, expected_sha256):
    """Use the existing citation and source-quality pages and retain their bindings."""
    if fingerprint(before) != expected_sha256:
        raise ValueError('Complete report preimage drift')
    files = parts(before)
    citation_page = CITATIONS_PAGE + 'page.json'
    page = json.loads(files[citation_page])
    if page.get('displayName') != 'Citation source observations' or page['width'] < 1200:
        raise ValueError('Citation page identity or width changed')
    dispositions_path = PAGE + 'visuals/t18-provider-dispositions/visual.json'
    dispositions = json.loads(files[dispositions_path])
    projections = dispositions['visual']['query']['queryState']['Values']['projections']
    field_paths = direct(TABLE, 'T18 Retained source field paths', measure=True, label='Retained field paths')
    if any(p['queryRef'] == field_paths['queryRef'] for p in projections):
        raise ValueError('Source field coverage already present')
    projections.append(field_paths)

    y = page['height'] + 16
    width = (page['width'] - 96) // 3
    page['height'] = y + 216
    docs = {citation_page: page, dispositions_path: dispositions}
    note = ('OpenAlex field-weighted citation impact. Works need a matching publication year, '
            'a provider type and subfield, and an observation after the publication year plus '
            'three full years. Coverage uses the selected canonical publications. '
            'Use each retained observation generation on its own.')
    new = [visual(files, 'openalex-normalised-reach-scope', 'textbox',
                  (24, y, page['width'] - 48, 76), 'OpenAlex normalised citation reach', text=note)]
    labels = ('Eligible OpenAlex works', 'Median OpenAlex FWCI', 'OpenAlex evidence coverage')
    for index, (measure, label) in enumerate(zip(list(REACH_MEASURES)[:3], labels, strict=True)):
        new.append(visual(files, 'openalex-reach-' + str(index), 'card',
                          (24 + index * (width + 24), y + 88, width, 108), label,
                          roles={'Values': [direct(TABLE, measure, measure=True)]}))
    existing = [json.loads(raw)['position'] for path, raw in files.items()
                if path.startswith(CITATIONS_PAGE + 'visuals/') and path.endswith('/visual.json')]
    if any(position['y'] + position['height'] > y for position in existing):
        raise ValueError('Existing citation visual extends below the native canvas')
    last_order = max((position.get('tabOrder', 0) for position in existing), default=0)
    for index, item in enumerate(new, 1):
        path = CITATIONS_PAGE + 'visuals/' + item['name'] + '/visual.json'
        if path in files:
            raise ValueError('Publication reach visual already present')
        item['position'].update(z=100 * index, tabOrder=last_order + 1000 * index)
        docs[path] = item
    return replace_parts(before, {p: (json.dumps(doc, indent=2) + '\n').encode() for p, doc in docs.items()})

OUTSIDE_SNAPSHOT_WORK_FILTER = (
    'NOT ISBLANK(Publication[CanonicalKey]) && (NOT FacilityFiltered || Publication[CanonicalKey] IN MatchedKeys)'
)
COVERAGE_MEASURES = {
    'T18 Source outside snapshot pairs': f'''VAR FacilityFiltered = ISFILTERED(Facility) || ISFILTERED(PublicationFacility)
VAR MatchedKeys = VALUES(PublicationFacility[CanonicalKey])
VAR Works = FILTER(VALUES(Publication[CanonicalKey]),
    {OUTSIDE_SNAPSHOT_WORK_FILTER})
VAR Observed = CALCULATETABLE(VALUES(PublicationSourceEvidence[CanonicalKey]),
    REMOVEFILTERS(PublicationSourceEvidence[Disposition]))
RETURN IF(HASONEFILTER(PublicationSourceEvidence[Source]),
    COALESCE(COUNTROWS(EXCEPT(Works, Observed)), 0))''',
    'T18 Crossref observed works': CROSSREF_COVERAGE_EXPRESSION,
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


EXPRESSION_PATH = "definition/expressions.tmdl"
EXPRESSION = "PublicationEnrichmentSupplement"
SOURCE_TABLES = (
    "PublicationSourceEvidence",
    "PublicationSourceRecordChunks",
    "PublicationSourceArchiveChunks",
    "PublicationSourceFields",
)
PROVIDERS = frozenset({"Europe PMC", "OpenAlex", "Semantic Scholar"})


def append_enrichment_supplement(before, page, *, expected_sha256, expected_pairs):
    """Keep the registered archive readers and admit only the supplied new pairs."""
    if fingerprint(before) != expected_sha256:
        raise ValueError("Complete model preimage drift")
    if not 0 < len(page) <= 2 * 1024 * 1024:
        raise ValueError("Expected a bounded supplemental page")
    entries = json.loads(page)
    pairs = {(row["key"], row["source"]) for row in entries}
    works = {key for key, _ in pairs}
    if (not works or pairs != {(key, provider) for key in works for provider in PROVIDERS}
            or len(entries) != len(pairs) or pairs != expected_pairs
            or any(not row["key"] or not row["identifier"] or row["status"] != "matched"
                   or len(row["versions"]) != 1 or not row["versions"][0]["record"]
                   or not row["versions"][0]["observed"] for row in entries)):
        raise ValueError("The supplement must contain the exact matched provider/work pairs")

    files = parts(before)
    expressions = files[EXPRESSION_PATH].decode()
    if f"expression {EXPRESSION} " in expressions:
        raise ValueError("A previously admitted supplement must be reconciled")
    digest = hashlib.sha256(page).hexdigest()
    name = "publication-enrichment-" + digest[:16] + ".json"
    encoded = base64.b64encode(page).decode()
    chunks = ",\n\t\t\t".join(
        json.dumps(encoded[offset:offset + 8000]) for offset in range(0, len(encoded), 8000)
    )
    expression = (
        f"\n\nexpression {EXPRESSION} =\n"
        f"\t\tBinary.FromText(Text.Combine({{\n\t\t\t{chunks}\n\t\t}}, \"\"), BinaryEncoding.Base64)\n"
        f"\tlineageTag: {uuid5(NAMESPACE_URL, 'rims/publication/enrichment-supplement')}\n"
    )
    updates = {EXPRESSION_PATH: (expressions.rstrip("\n") + expression).encode()}

    base_union = "Table.Combine({Selected,SilverSelected})"
    add_page = (
        f'if Binary.Length({EXPRESSION})={len(page)} then '
        f'#table(type table [Name=text,Content=binary], {{{{"{name}",{EXPRESSION}}}}}) '
        'else error "Enrichment supplement length mismatch"'
    )
    for table in SOURCE_TABLES:
        path = f"definition/tables/{table}.tmdl"
        text = files[path].decode()
        if text.count(base_union) != 1:
            raise ValueError("Existing archive union changed")
        expected_guards = 0 if table == "PublicationSourceArchiveChunks" else 2
        if text.count("=4032") != expected_guards:
            raise ValueError("Existing publication pair count changed")
        text = text.replace(base_union, f"Table.Combine({{Selected,SilverSelected,{add_page}}})")
        text = text.replace("=4032", f"={4032 + len(pairs)}")
        updates[path] = text.encode()
    return replace_parts(before, updates)
