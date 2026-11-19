"""Lossless bronze intake for the independently published IVI4 state workbook.

SPDX-License-Identifier: Apache-2.0
No formula execution, statistical calculation, native writes or HHS joins.
"""
import argparse
from collections import Counter
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
import hashlib
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import posixpath
import re
import shutil
import tempfile
from urllib.parse import unquote, urljoin, urlparse
from urllib.request import Request
from zipfile import ZipFile
import xml.etree.ElementTree as ET
from ppg_workbook_xml import CheckedXmlStream, checked_xml_bytes

import polars as pl
from ppg_bronze_utilisation import open_no_redirect

NS = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
REL = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'
MONTHS = {name: n for n, name in enumerate(('january', 'february', 'march', 'april',
    'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december'), 1)}
JSA_HOST = 'www.jobsandskills.gov.au'
JSA_LANDING_URLS = frozenset('https://' + JSA_HOST + path for path in (
    '/data/internet-vacancy-index', '/data/employment-projections',
    '/data/occupation-shortage', '/data/total-new-vacancies'))


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False)


def digest(value):
    return hashlib.sha256(value).hexdigest()


def projection_window(contract, url):
    filename = unquote(urlparse(url).path.rsplit('/', 1)[-1])
    match = re.fullmatch(re.escape(contract['filename_prefix']) + r'([a-z]+)_([0-9]{4})_to_([a-z]+)_([0-9]{4})(?:_[0-9]+)?\.xlsx', filename.lower())
    if not match or match[1] not in MONTHS or match[3] not in MONTHS:
        raise ValueError('Wrong projection workbook family')
    start, end = date(int(match[2]), MONTHS[match[1]], 1), date(int(match[4]), MONTHS[match[3]], 1)
    if end.year - start.year != 10 or end.month != start.month:
        raise ValueError('Unqualified projection horizon')
    return start, end


def qualified_jsa_url(url):
    """Qualify the publisher and decoded path before any network request."""
    if not isinstance(url, str) or any(ord(c) < 33 or ord(c) == 127 or c == '\\' for c in url):
        raise ValueError('Unqualified source URL')
    parsed = urlparse(url)
    if (parsed.scheme != 'https' or parsed.netloc != JSA_HOST or parsed.params or parsed.query or parsed.fragment
            or (url not in JSA_LANDING_URLS and not parsed.path.startswith('/sites/default/files/'))):
        raise ValueError('Unqualified source URL')
    path = parsed.path
    for _ in range(5):
        if (re.search(r'%(?![0-9a-fA-F]{2})', path) or '\\' in path or '//' in path
                or any(ord(c) < 32 or ord(c) == 127 or c in '?#' for c in path)
                or any(part in ('.', '..') for part in path.split('/'))):
            raise ValueError('Unqualified source URL path')
        decoded = unquote(path, errors='strict')
        if decoded == path:
            break
        if decoded.count('/') != path.count('/'):
            raise ValueError('Unqualified source URL path')
        path = decoded
    else:
        raise ValueError('Excessive source URL encoding')
    return parsed


def source_release(contract, url):
    parsed = qualified_jsa_url(url)
    if contract.get('download_host') != JSA_HOST or not parsed.path.startswith('/sites/default/files/'):
        raise ValueError('Unqualified source URL')
    filename = unquote(parsed.path.rsplit('/', 1)[-1])
    if contract.get('release_precision') == 'projection_window':
        return filename, projection_window(contract, url)[0]
    if contract.get('release_precision') == 'year':
        match = re.fullmatch(r'([0-9]{4})' + re.escape(contract['annual_filename_suffix']) + r'(?:_[0-9]+)?\.xlsx', filename.lower())
        if not match:
            raise ValueError('Wrong annual workbook family')
        return filename, date(int(match[1]), 1, 1)
    match = re.fullmatch(re.escape(contract['filename_prefix']) + r'([a-z]+)_([0-9]{4})(?:_[0-9]+)?\.xlsx', filename.lower())
    if not match or match[1] not in MONTHS:
        raise ValueError('Wrong workbook family')
    return filename, date(int(match[2]), MONTHS[match[1]], 1)


class Links(HTMLParser):
    def __init__(self):
        super().__init__(); self.links = []

    def handle_starttag(self, tag, attrs):
        if tag == 'a':
            self.links.extend(v for k, v in attrs if k == 'href' and v)


def select_release(contract, body):
    parser = Links(); parser.feed(body.decode('utf-8'))
    candidates = {}
    for href in parser.links:
        url = urljoin(contract['landing_url'], href)
        try:
            _, period = source_release(contract, url)
        except ValueError:
            continue
        candidates[url] = period
    if not candidates:
        raise ValueError('No current workbook discovered')
    latest = max(candidates.values())
    urls = [u for u, d in candidates.items() if d == latest]
    if len(urls) != 1:
        raise ValueError('Ambiguous latest workbook; preserve discovery for review')
    return urls[0]


def get(url, maximum):
    qualified_jsa_url(url)
    with open_no_redirect(Request(url, headers={'User-Agent': 'PPG-Bronze-Intake/0.1', 'Accept': '*/*'}), timeout=60) as response:
        if response.status != 200 or response.url != url:
            raise ValueError('Unexpected publisher response')
        body = response.read(maximum + 1)
        if len(body) > maximum:
            raise ValueError('Acquisition bound exceeded')
        return body


def column(reference):
    match = re.fullmatch(r'([A-Z]+)([1-9][0-9]*)', reference)
    if not match:
        raise ValueError('Invalid cell reference')
    number = 0
    for char in match[1]:
        number = number * 26 + ord(char) - 64
    return number


def xml(element):
    return ET.tostring(element, encoding='unicode') if element is not None else None


def string_text(element):
    parts = []
    for child in element:
        if child.tag == '{' + NS['m'] + '}t':
            parts.append(child.text or '')
        elif child.tag == '{' + NS['m'] + '}r':
            parts.extend(t.text or '' for t in child.findall('m:t', NS))
    return ''.join(parts)


def cell_value(cell, strings):
    if cell is None:
        return None, None
    value = cell.find('m:v', NS)
    raw = value.text if value is not None else None
    kind = cell.attrib.get('t', 'n')
    if kind == 's' and raw is not None:
        index = int(raw)
        if not 0 <= index < len(strings):
            raise ValueError('Shared-string reference outside source')
        return raw, strings[index]
    if kind == 'inlineStr':
        inline = cell.find('m:is', NS)
        return raw, string_text(inline) if inline is not None else None
    return raw, raw


def serial_date(text, date1904):
    value = Decimal(text)
    if value != value.to_integral_value() or value < 0 or value > 100000:
        raise ValueError('Unqualified monthly date header')
    serial = int(value)
    if not date1904 and serial == 60:
        raise ValueError('Fictional Excel leap-day cannot be silently mapped')
    base = date(1904, 1, 1) if date1904 else date(1899, 12, 31) if serial < 60 else date(1899, 12, 30)
    result = base + timedelta(days=serial)
    if result.day != 1:
        raise ValueError('Expected first-of-month publisher header')
    return result


def prepare(contract, body, source_url, output):
    return prepare_wide(contract, body, source_url, output,
        expected_dataset='jsa_ivi_anzsco4_state',
        dimension_names=('AnzscoCode', 'AnzscoTitle', 'State'), state_index=2)


def prepare_wide(contract, body, source_url, output, *, expected_dataset, dimension_names, state_index, layout="wide_months"):
    # Stateless wide-month workbook grammar; callers pin their own identity and
    # dimension mapping. Runtime, original namespace and batch remain per product.
    if contract['dataset_id'] != expected_dataset or contract['flow_name'] != 'bronze_' + expected_dataset + '_intake':
        raise ValueError('Exact independent IVI dataset required')
    count = len(dimension_names)
    if len(contract['dimension_headers']) != count or (state_index is not None and not 0 <= state_index < count) or layout not in {'wide_months', 'rows', 'projection_rows'}:
        raise ValueError('Exact publisher dimension mapping required')
    filename, release = source_release(contract, source_url)
    formats = {'year': release.year}
    window = None
    if contract.get('release_precision') == 'projection_window':
        start, end = projection_window(contract, source_url)
        middle = date(start.year + 5, start.month, 1)
        window = {'start': start.isoformat(), 'end': end.isoformat()}
        formats.update(month=next(k for k,v in MONTHS.items() if v==start.month).title(),
            start_year=start.year, mid_year=middle.year, end_year=end.year,
            start_serial=str((start-date(1899,12,30)).days),
            mid_serial=str((middle-date(1899,12,30)).days), end_serial=str((end-date(1899,12,30)).days))
    data_sheet = contract['data_sheet'].format(**formats)
    header_labels = [label.format(**formats) if isinstance(label,str) else label for label in contract['dimension_headers']]
    root = Path(output); root.mkdir(parents=True, exist_ok=True)
    source_sha = digest(body); original = root / 'originals' / source_sha / filename
    original.parent.mkdir(parents=True, exist_ok=True)
    if original.exists():
        if digest(original.read_bytes()) != source_sha:
            raise ValueError('Immutable original drift')
    else:
        with original.open('xb') as stream:
            stream.write(body)
        original.chmod(0o600)
    # Every validation failure leaves the complete original intact.
    with ZipFile(original) as archive:
        members = archive.namelist()
        if len(members) != len(set(members)) or len(members) > 10000 or sum(i.file_size for i in archive.infolist()) > 256 * 1024 * 1024:
            raise ValueError('Unqualified workbook archive')
        if archive.testzip() or any('vbaproject' in name.lower() for name in members):
            raise ValueError('Archive corruption or unexpected macro payload; nothing executed')
        workbook = checked_xml_bytes(archive.read('xl/workbook.xml'))
        properties = workbook.find('m:workbookPr', NS)
        date1904 = properties is not None and properties.attrib.get('date1904', '0').lower() in ('1', 'true')
        relationships = {r.attrib['Id']: r for r in checked_xml_bytes(archive.read('xl/_rels/workbook.xml.rels'))}
        shared_xml = archive.read('xl/sharedStrings.xml').decode('utf-8') if 'xl/sharedStrings.xml' in members else None
        strings = [string_text(e) for e in checked_xml_bytes(shared_xml).findall('m:si', NS)] if shared_xml else []
        sheets = workbook.findall('m:sheets/m:sheet', NS)
        sheet_names = [s.attrib['name'] for s in sheets]
        if len(sheet_names) != len(set(sheet_names)) or set(sheet_names) != {name.format(**formats) for name in contract.get('workbook_sheets', [contract['data_sheet'], contract['context_sheet']])}:
            raise ValueError('Workbook sheets changed')
        parsed = {}
        for sheet in sheets:
            relation = relationships[sheet.attrib[REL]]
            if relation.attrib.get('TargetMode') == 'External':
                raise ValueError('External worksheet is not source data')
            target = relation.attrib['Target']
            target = posixpath.normpath(target.lstrip('/') if target.startswith('/') else 'xl/' + target)
            if not target.startswith('xl/worksheets/'):
                raise ValueError('Worksheet target outside qualified package')
            parsed[sheet.attrib['name']] = checked_xml_bytes(archive.read(target))
        context = {'dataset_id': contract['dataset_id'], 'source_url': source_url,
            'source_sha256': source_sha, 'filename': filename, 'date1904': date1904,
            'workbook_xml': archive.read('xl/workbook.xml').decode('utf-8'),
            'styles_xml': archive.read('xl/styles.xml').decode('utf-8') if 'xl/styles.xml' in members else None,
            'shared_strings_xml': shared_xml, 'worksheet_context': {},
            'package_parts': [{'name': i.filename, 'bytes': i.file_size, 'crc32': i.CRC} for i in archive.infolist()],
            'licence_reference': contract['licence_reference'], 'licence_statement': contract['licence_statement'],
            'attribution': contract['attribution'], 'macros_executed': False}
        if window is not None:
            context['reference_window'] = window
        data_rows = parsed[data_sheet].findall('m:sheetData/m:row', NS)
        for reference, expected in contract.get('required_title_cells', {}).items():
            matches = [cell for row in data_rows for cell in row.findall('m:c', NS) if cell.attrib.get('r') == reference]
            if len(matches) != 1 or cell_value(matches[0], strings)[1] != expected.format(**formats):
                raise ValueError('Publisher year/classification title changed')
        if contract.get('release_precision') == 'year':
            context['release_year'] = release.year

        if not data_rows:
            raise ValueError('No source data rows')
        header_number = contract.get('header_row', int(data_rows[0].attrib['r']))
        header_rows = [row for row in data_rows if int(row.attrib['r']) == header_number]
        if len(header_rows) != 1:
            raise ValueError('Exact source header row required')
        header_row = header_rows[0]
        required = contract.get('required_dimension_indexes', list(range(count)))
        if not required or any(type(i) is not int or not 0 <= i < count for i in required):
            raise ValueError('Qualified required source columns needed')
        header = {column(c.attrib['r']): c for c in header_row.findall('m:c', NS)}
        if [cell_value(header.get(n), strings)[1] for n in range(1, count + 1)] != header_labels:
            raise ValueError('Dimension headers changed')
        periods = {}
        for number, cell in sorted(header.items()):
            if number <= count:
                continue
            raw, text = cell_value(cell, strings)
            if text is not None:
                if layout != 'wide_months':
                    raise ValueError('Unexpected flat-table column')
                if cell.attrib.get('t', 'n') != 'n':
                    raise ValueError('Unqualified period header type')
                periods[number] = (serial_date(text, date1904), raw)
        dates = [d for d, _ in periods.values()]
        if layout == 'wide_months' and (not dates or dates != sorted(set(dates)) or max(dates) != release):
            raise ValueError('Release/header period mismatch or duplicate periods')
        observations, support = [], []
        occurrence = Counter(); source_rows = 0
        for sheet_name, tree in parsed.items():
            context['worksheet_context'][sheet_name] = [xml(e) for e in tree if e.tag != '{' + NS['m'] + '}sheetData']
            for row in tree.findall('m:sheetData/m:row', NS):
                cells = {column(c.attrib['r']): c for c in row.findall('m:c', NS)}
                is_data = (sheet_name == data_sheet and int(row.attrib['r']) > header_number
                    and any(cell_value(cell, strings)[1] is not None for cell in cells.values()))
                if is_data and layout == 'projection_rows':
                    label = cell_value(cells.get(contract['label_column']), strings)[1]
                    measured = any(cell_value(cells.get(n), strings)[1] is not None for n in range(contract['measure_start_column'], count + 1))
                    texts = [cell_value(c, strings)[1] for c in cells.values() if cell_value(c, strings)[1] is not None]
                    footer = not measured and len(texts)==1 and cell_value(cells.get(1), strings)[1] is not None and any(str(t).startswith(tuple(contract['footer_prefixes'])) for t in texts)
                    if footer:
                        is_data = False
                    elif not measured:
                        raise ValueError('Unqualified empty projection row or footer')
                    elif label is None:
                        raise ValueError('Projection data label missing or unrecognized footer')
                for number, cell in cells.items():
                    if not is_data or number not in periods:
                        raw, text = cell_value(cell, strings)
                        support.append({'Sheet': sheet_name, 'Cell': cell.attrib['r'], 'RawValue': raw,
                            'ValueText': text, 'CellXml': xml(cell), 'RowAttributesJson': canonical(row.attrib)})
                if not is_data:
                    continue
                dims = [cell_value(cells.get(n), strings)[1] for n in range(1, count + 1)]
                if any(dims[i] is None for i in required) or (state_index is not None and dims[state_index] not in contract['states']):
                    raise ValueError('Missing or unqualified publisher dimensions')
                if any(n > count and n not in periods and cell_value(c, strings)[1] is not None for n, c in cells.items()):
                    raise ValueError('Nonempty source cell outside period contract')
                source_rows += 1
                if layout != 'wide_months':
                    payload = []
                    for number in range(1, count + 1):
                        cell = cells.get(number); raw, text = cell_value(cell, strings)
                        payload.append({'header': header_labels[number - 1],
                            'raw': raw, 'text': text, 'present': cell is not None,
                            'type': cell.attrib.get('t', 'n') if cell is not None else None,
                            'formula_xml': xml(cell.find('m:f', NS)) if cell is not None else None})
                    fingerprint = digest(canonical(payload).encode())
                    ordinal = occurrence[fingerprint]; occurrence[fingerprint] += 1
                    key = digest(canonical([contract['dataset_id'], source_sha, fingerprint, ordinal]).encode())
                    observations.append({'DatasetId': contract['dataset_id'], 'SourceKey': key,
                        **dict(zip(dimension_names, dims)), 'SourceRecordJson': canonical(payload),
                        'SourceRow': int(row.attrib['r']), 'RowAttributesJson': canonical(row.attrib),
                        'DuplicateOccurrence': ordinal})
                for number, (period, serial) in periods.items():
                    cell = cells.get(number); raw, text = cell_value(cell, strings)
                    kind = cell.attrib.get('t', 'n') if cell is not None else None
                    formula = cell.find('m:f', NS) if cell is not None else None
                    fingerprint = digest(canonical([dims, period.isoformat(), kind, raw, text, xml(formula)]).encode())
                    ordinal = occurrence[fingerprint]; occurrence[fingerprint] += 1
                    key = digest(canonical([contract['dataset_id'], source_sha, fingerprint, ordinal]).encode())
                    observations.append({'DatasetId': contract['dataset_id'], 'SourceKey': key,
                        **dict(zip(dimension_names, dims)),
                        'Period': period, 'PeriodSerialText': serial, 'SourceRow': int(row.attrib['r']),
                        'SourceCell': cell.attrib['r'] if cell is not None else None,
                        'CellPresent': cell is not None, 'CellType': kind, 'RawValue': raw,
                        'ValueText': text, 'FormulaXml': xml(formula), 'CellXml': xml(cell),
                        'RowAttributesJson': canonical(row.attrib), 'DuplicateOccurrence': ordinal})
    batch = digest(canonical([contract, source_sha]).encode())
    target = root / 'batches' / batch; target.parent.mkdir(exist_ok=True)
    if target.exists():
        manifest = json.loads((target / 'manifest.json').read_text())
        if manifest['row_count'] != len(observations) or manifest['source_sha256'] != source_sha:
            raise ValueError('Existing immutable batch drift')
        for name, sha in manifest['artifacts'].items():
            if digest((target / name).read_bytes()) != sha:
                raise ValueError('Existing immutable artifact drift')
        return {'manifest': str(target / 'manifest.json'), 'original': str(original), 'batch_id': batch, 'row_count': len(observations), 'replayed': True, 'source_url': source_url}
    stage = Path(tempfile.mkdtemp(prefix='.prepare-', dir=target.parent))
    try:
        observations.sort(key=lambda row: row['SourceKey'])
        frame = pl.DataFrame(observations, infer_schema_length=None)
        frame.write_parquet(stage / 'records.parquet')
        if not frame.equals(pl.read_parquet(stage / 'records.parquet')):
            raise ValueError('Observation Parquet roundtrip drift')
        support_frame = pl.DataFrame(support, infer_schema_length=None)
        support_frame.write_parquet(stage / 'context.parquet')
        if not support_frame.equals(pl.read_parquet(stage / 'context.parquet')):
            raise ValueError('Context Parquet roundtrip drift')
        (stage / 'workbook-context.json').write_text(canonical(context) + '\n')
        artifacts = {name: digest((stage / name).read_bytes()) for name in ('records.parquet', 'context.parquet', 'workbook-context.json')}
        manifest = {'dataset_id': contract['dataset_id'], 'batch_id': batch, 'schema_version': contract['schema_version'],
            'source_url': source_url, 'source_filename': filename, 'source_sha256': source_sha,
            'original_path': str(original.resolve()), 'release_month': None if contract.get('release_precision') in {'year','projection_window'} else release.isoformat(),
            'source_rows': source_rows, 'period_columns': len(periods), 'row_count': len(observations),
            'context_cells': len(support), 'duplicate_occurrences': sum(v - 1 for v in occurrence.values()),
            'numeric_policy': 'Original numeric lexemes retained as text; no binary float conversion or source formula execution',
            'artifacts': artifacts, 'licence_reference': contract['licence_reference'],
            'licence_statement': contract['licence_statement'], 'attribution': contract['attribution'],
            'status': 'prepared_local', 'native_verified': False, 'macros_executed': False}
        if window is not None:
            manifest['reference_window'] = window
        if contract.get('release_precision') == 'year':
            manifest['release_year'] = release.year
        (stage / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
        os.rename(stage, target)
    finally:
        if stage.exists():
            shutil.rmtree(stage)
    return {'manifest': str(target / 'manifest.json'), 'original': str(original), 'batch_id': batch, 'row_count': len(observations), 'replayed': False, 'source_url': source_url}


def run_cli(default_contract, prepare):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--contract', type=Path, default=Path(default_contract))
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--capture', type=Path)
    parser.add_argument('--source-url')
    args = parser.parse_args(); contract = json.loads(args.contract.read_text())
    if contract.get('landing_url') not in JSA_LANDING_URLS or contract.get('download_host') != JSA_HOST:
        raise ValueError('Unqualified publisher contract')
    if args.capture:
        if not args.source_url:
            raise ValueError('Original source URL required for offline recovery')
        source_url, body = args.source_url, args.capture.read_bytes()
    else:
        landing = get(contract['landing_url'], 2000000)
        args.output.mkdir(parents=True, exist_ok=True)
        discovery = args.output / ('discovery-' + digest(landing) + '.html')
        if not discovery.exists():
            discovery.write_bytes(landing)
        source_url = select_release(contract, landing)
        body = get(source_url, contract['acquisition_max_bytes'])
    print(json.dumps(prepare(contract, body, source_url, args.output)))


def main():
    run_cli('config/bronze/jsa_ivi_anzsco4_state.json', prepare)


if __name__ == '__main__':
    main()
