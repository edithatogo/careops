# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Validate fictional registry participation records and generate offline import files.

No tenant calls, production input, operational export, or new dependencies.
"""
from __future__ import annotations

import argparse
import csv
import math
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
from uuid import UUID
from xml.etree.ElementTree import Element, SubElement, tostring
from zipfile import ZIP_STORED, ZipFile, ZipInfo

import standard_bootstrap as boot

MODULE = 'careops-registry-participation'
MANIFEST = 'portfolio/registry-participation.sharepoint.v1.json'
FIXTURES = 'portfolio/registry-participation.fixtures.v1.json'
CODE = re.compile(r'[a-z0-9][a-z0-9._-]*\Z')
UTC = re.compile(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z\Z')
NS = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
REL = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
PKG = 'http://schemas.openxmlformats.org/package/2006/relationships'
CT = 'http://schemas.openxmlformats.org/package/2006/content-types'


def uuid_text(value):
    if not isinstance(value, str) or str(UUID(value)) != value or UUID(value).int == 0:
        raise ValueError('Canonical non-nil UUID required')


def instant(value):
    if not isinstance(value, str) or not UTC.fullmatch(value):
        raise ValueError('UTC ISO instant required')
    result = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if result.year < 1901:
        raise ValueError('Date cannot be represented safely as Excel serial')
    return result


def code(value):
    if not isinstance(value, str) or not CODE.fullmatch(value):
        raise ValueError('Canonical lowercase source/facility/service code required')
    return value


def validate_rows(fields, rows):
    if not isinstance(rows, list) or not 1 <= len(rows) <= 5000:
        raise ValueError('Expected 1–5000 fictional import rows')
    by_name = {f['name']: f for f in fields}
    ids, keys = set(), set()
    for row in rows:
        if not isinstance(row, dict) or set(row) != set(by_name):
            raise ValueError('Record fields must match the canonical schema exactly')
        for name, f in by_name.items():
            v, kind = row[name], f['type']
            if v is None:
                if f.get('required'):
                    raise ValueError('Missing required field')
                continue
            if kind in {'Text', 'Note', 'Choice', 'URL'}:
                boot.text(v, limit=2048 if kind in {'Note', 'URL'} else 255)
                if kind == 'Choice' and v not in f['options']:
                    raise ValueError('Invalid choice')
                if kind == 'URL':
                    parsed = urlsplit(v)
                    if parsed.scheme not in {'http', 'https'} or not parsed.hostname or parsed.username or parsed.password:
                        raise ValueError('Expected an HTTP(S) link without userinfo')
            elif kind == 'Number':
                if type(v) not in (int, float) or not math.isfinite(v) or v < 0:
                    raise ValueError('Nonnegative finite number required')
            elif kind == 'DateTime':
                instant(v)
            elif kind == 'Boolean':
                if type(v) is not bool:
                    raise ValueError('Boolean required')
            else:
                raise ValueError('Unsupported field type')
        uuid_text(row['ParticipationID'])
        if row['DatasetID'] is not None:
            uuid_text(row['DatasetID'])
        key = '|'.join(code(row[n]) for n in ('RegistrySourceID', 'FacilityCode', 'ServiceCode'))
        if row['ParticipationKey'] != key or len(key) > 255:
            raise ValueError('Invalid business key')
        if row['ParticipationID'] in ids or key in keys:
            raise ValueError('Duplicate domain ID or participation key')
        ids.add(row['ParticipationID']); keys.add(key)
        status, evidence = row['ParticipationStatus'], row['EvidenceStatus']
        expected = {'active': 'positive-confirmed', 'inactive': 'negative-confirmed',
                    'ceased': 'negative-confirmed', 'not-participating': 'negative-confirmed',
                    'not-applicable': 'applicability-confirmed'}
        if status in expected and evidence != expected[status]:
            raise ValueError('Participation not supported by evidence')
        if status == 'unconfirmed' and evidence not in {'unreviewed', 'no-evidence-found', 'conflicting'}:
            raise ValueError('Resolve affirmative evidence and participation consistently')
        if evidence != 'unreviewed' and (not (row['EvidenceReference'] or row['EvidenceURL']) or not row['LastVerifiedUTC']):
            raise ValueError('Evidence reference and observation time required')
        if status == 'active' and not row['OwnerRole']:
            raise ValueError('Active participation requires accountable owner role')
        if row['JoiningDecision'] in {'approved', 'declined'} and not row['DecisionReference']:
            raise ValueError('Human decision reference required')
        eligible, submitted = row['EligiblePatients'], row['SubmittedPatients']
        start, end = row['CapturePeriodStart'], row['CapturePeriodEnd']
        if any(v is not None for v in (eligible, submitted, start, end)):
            if type(eligible) is not int or type(submitted) is not int or not start or not end:
                raise ValueError('Counts and common period required')
            if submitted > eligible or instant(start) >= instant(end):
                raise ValueError('Invalid capture counts or period')
        if row['AssuranceStatus'] in {'green', 'amber', 'red'}:
            if status != 'active' or not row['AssuranceReference'] or not row['LastReviewDate']:
                raise ValueError('RAG requires active participation and reviewed evidence')
        if row['GovernanceStatus'] == 'current' and not row['GovernanceReference']:
            raise ValueError('Current governance requires an evidence reference')
        if row['VariationStatus'] in {'warranted', 'unwarranted', 'closed-remeasured'} and not row['ImprovementReference']:
            raise ValueError('Variation interpretation requires review/improvement reference')
        if row['LastReviewDate'] and row['NextReviewDate'] and instant(row['NextReviewDate']) < instant(row['LastReviewDate']):
            raise ValueError('Review dates out of order')
    return rows


def _letter(index):
    result = ''
    while index:
        index, rem = divmod(index - 1, 26)
        result = chr(65 + rem) + result
    return result


def _xml(tag, attrs=None):
    return Element(tag, {'xmlns': NS, **(attrs or {})})


def _rels(values):
    root = Element('Relationships', {'xmlns': PKG})
    for i, kind, target in values:
        SubElement(root, 'Relationship', {'Id': i, 'Type': REL + '/' + kind, 'Target': target})
    return root


def _put(zip_file, path, node):
    # Fixed archive metadata; no real source paths or system/user identity.
    info = ZipInfo(path, (1980, 1, 1, 0, 0, 0))
    info.compress_type = ZIP_STORED
    zip_file.writestr(info, tostring(node, encoding='utf-8', xml_declaration=True))


def write_xlsx(path, fields, rows, *, table_name='RegistryImport', sheet_name='RegistryImport'):
    """Minimal deterministic OOXML workbook with a named table and literal values.

    This is an offline interchange writer, not an Excel or Lists runtime.
    Choice sets, defaults, uniqueness and field IDs remain in the JSON schema.
    """
    if (not table_name or not sheet_name or len(sheet_name) > 31 or not all(c.isalnum() or c == '_' for c in table_name) or not table_name[0].isalpha()):
        raise ValueError('Invalid dictionary/table name')
    names = [f['name'] for f in fields]
    ref = f'A1:{_letter(len(names))}{len(rows) + 1}'
    # All strings use inlineStr (never formulas); dates are genuine numeric serials.
    sheet = _xml('worksheet', {'xmlns:r': REL})
    SubElement(sheet, 'dimension', {'ref': ref})
    views = SubElement(sheet, 'sheetViews')
    view = SubElement(views, 'sheetView', {'workbookViewId': '0'})
    SubElement(view, 'pane', {'ySplit': '1', 'topLeftCell': 'A2', 'activePane': 'bottomLeft', 'state': 'frozen'})
    cols = SubElement(sheet, 'cols')
    for i, f in enumerate(fields, 1):
        width = 34 if f['name'] in {'Title', 'ParticipationID', 'ParticipationKey', 'Notes'} else 22
        SubElement(cols, 'col', {'min': str(i), 'max': str(i), 'width': str(width), 'customWidth': '1'})
    data = SubElement(sheet, 'sheetData')
    for r, values in enumerate([names] + [[row[n] for n in names] for row in rows], 1):
        rr = SubElement(data, 'row', {'r': str(r)})
        for i, (f, value) in enumerate(zip(fields, values), 1):
            if value is None:
                continue
            cell = SubElement(rr, 'c', {'r': f'{_letter(i)}{r}'})
            if r == 1 or f['type'] in {'Text', 'Note', 'Choice', 'URL'}:
                cell.set('t', 'inlineStr')
                cell.set('s', '2' if r == 1 else '3')
                node = SubElement(SubElement(cell, 'is'), 't', {'xml:space': 'preserve'})
                node.text = value
            elif f['type'] == 'DateTime':
                cell.set('t', 'n'); cell.set('s', '1')
                serial = (instant(value) - datetime(1899, 12, 30, tzinfo=timezone.utc)).total_seconds() / 86400
                SubElement(cell, 'v').text = format(serial, '.15g')
            elif f['type'] == 'Boolean':
                cell.set('t', 'b'); SubElement(cell, 'v').text = '1' if value else '0'
            else:
                cell.set('t', 'n'); SubElement(cell, 'v').text = str(value)
    SubElement(SubElement(sheet, 'tableParts', {'count': '1'}), 'tablePart', {'r:id': 'rId1'})
    table = _xml('table', {'id': '1', 'name': table_name, 'displayName': table_name, 'ref': ref, 'totalsRowShown': '0'})
    SubElement(table, 'autoFilter', {'ref': ref})
    table_cols = SubElement(table, 'tableColumns', {'count': str(len(names))})
    for i, name in enumerate(names, 1):
        SubElement(table_cols, 'tableColumn', {'id': str(i), 'name': name})
    SubElement(table, 'tableStyleInfo', {'name': 'TableStyleMedium2', 'showFirstColumn': '0', 'showLastColumn': '0', 'showRowStripes': '1', 'showColumnStripes': '0'})
    workbook = _xml('workbook', {'xmlns:r': REL})
    SubElement(SubElement(workbook, 'bookViews'), 'workbookView')
    SubElement(SubElement(workbook, 'sheets'), 'sheet', {'name': sheet_name, 'sheetId': '1', 'r:id': 'rId1'})
    style = _xml('styleSheet')
    numfmts = SubElement(style, 'numFmts', {'count': '1'})
    SubElement(numfmts, 'numFmt', {'numFmtId': '164', 'formatCode': 'yyyy-mm-dd hh:mm:ss'})
    fonts = SubElement(style, 'fonts', {'count': '2'})
    for bold in (False, True):
        font = SubElement(fonts, 'font')
        if bold: SubElement(font, 'b')
        SubElement(font, 'sz', {'val': '11'}); SubElement(font, 'name', {'val': 'Calibri'})
    fills = SubElement(style, 'fills', {'count': '2'})
    for pattern in ('none', 'gray125'):
        SubElement(SubElement(fills, 'fill'), 'patternFill', {'patternType': pattern})
    SubElement(SubElement(style, 'borders', {'count': '1'}), 'border')
    attrs = {'numFmtId': '0', 'fontId': '0', 'fillId': '0', 'borderId': '0'}
    SubElement(SubElement(style, 'cellStyleXfs', {'count': '1'}), 'xf', attrs)
    xfs = SubElement(style, 'cellXfs', {'count': '4'})
    for change in ({}, {'numFmtId': '164', 'applyNumberFormat': '1'}, {'fontId': '1', 'applyFont': '1'}, {'numFmtId': '49', 'applyNumberFormat': '1'}):
        SubElement(xfs, 'xf', {**attrs, 'xfId': '0', **change})
    SubElement(SubElement(style, 'cellStyles', {'count': '1'}), 'cellStyle', {'name': 'Normal', 'xfId': '0', 'builtinId': '0'})
    types = Element('Types', {'xmlns': CT})
    for ext, kind in [('rels', 'application/vnd.openxmlformats-package.relationships+xml'), ('xml', 'application/xml')]:
        SubElement(types, 'Default', {'Extension': ext, 'ContentType': kind})
    for part, kind in [('workbook.xml', 'sheet.main'), ('worksheets/sheet1.xml', 'worksheet'), ('styles.xml', 'styles'), ('tables/table1.xml', 'table')]:
        SubElement(types, 'Override', {'PartName': '/xl/' + part, 'ContentType': 'application/vnd.openxmlformats-officedocument.spreadsheetml.' + kind + '+xml'})
    with ZipFile(path, 'x') as z:
        for name, node in [('[Content_Types].xml', types), ('_rels/.rels', _rels([('rId1', 'officeDocument', 'xl/workbook.xml')])),
                           ('xl/workbook.xml', workbook), ('xl/_rels/workbook.xml.rels', _rels([('rId1', 'worksheet', 'worksheets/sheet1.xml'), ('rId2', 'styles', 'styles.xml')])),
                           ('xl/worksheets/sheet1.xml', sheet), ('xl/worksheets/_rels/sheet1.xml.rels', _rels([('rId1', 'table', '../tables/table1.xml')])),
                           ('xl/tables/table1.xml', table), ('xl/styles.xml', style)]:
            _put(z, name, node)


def load_fixture(root=boot.ROOT):
    manifest = boot.read_json(root / MANIFEST)
    fields = manifest['core']['lists'][0]['columns']
    fixture = boot.read_json(root / FIXTURES)
    if fixture.get('schemaVersion') != 1 or fixture.get('syntheticOnly') is not True:
        raise ValueError('Fictional fixture only')
    return fields, validate_rows(fields, fixture['rows'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    fields, rows = load_fixture()
    args.output.mkdir(parents=True, exist_ok=False)
    write_xlsx(args.output / 'registry-fixture.xlsx', fields, rows)
    with (args.output / 'registry-fixture.csv').open('x', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream)
        names = [f['name'] for f in fields]; writer.writerow(names)
        for row in rows:
            writer.writerow(["'" + v if isinstance(v, str) and v.lstrip().startswith(('=', '+', '-', '@')) else v for v in (row[n] for n in names)])
    (args.output / 'registry-fixture.json').write_text(boot.canonical({'schemaVersion': 1, 'syntheticOnly': True, 'rows': rows}), encoding='utf-8')
    print('Fictional import package generated; verify native schema and date handling separately.')


if __name__ == '__main__':
    main()
