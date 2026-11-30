#!/usr/bin/env python3
"""Independently verify a saved native CSV against its committed source candidate."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import re

SOURCE_FIELDS = frozenset(('rawSourceRecordRef', 'sourceAsOfUtc', 'sourceCustodian',
                          'sourceDocumentId', 'sourceNextReviewDateRaw', 'sourceNextReviewMonth',
                          'sourceRisk', 'sourceRowNumber', 'sourceSnapshotRef', 'sourceStatus', 'sourceTitle'))


def valid_month(value):
    return (isinstance(value, str) and re.fullmatch(r'[0-9]{4}-(0[1-9]|1[0-2])', value)
            is not None and value[:4] != '0000')


def classify(month, report_month):
    if not valid_month(report_month):
        raise ValueError('Invalid report month')
    if not valid_month(month):
        return 'Date exception'
    year, number = map(int, report_month.split('-'))
    end = year * 12 + number - 1 + 3
    end_month = f'{end // 12:04d}-{end % 12 + 1:02d}'
    if month < report_month:
        return 'Overdue'
    if month == report_month:
        return 'Due this month'
    if month <= end_month:
        return 'Due next three months'
    return 'Later'


def safe_text(value):
    value = '' if value is None else str(value)
    return "'" + value if value.lstrip().startswith(('=', '+', '-', '@')) or value.startswith(('\t', '\r')) else value


def verify(candidate, rows, report_month=None):
    if (not isinstance(candidate, dict) or type(candidate.get('inputCount')) is not int
            or candidate['inputCount'] < 0):
        raise ValueError('Invalid candidate count')
    if any(not isinstance(candidate.get(key), str) or not re.fullmatch(r'[0-9a-f]{64}', candidate[key])
           for key in ('sourceSha256', 'contractHash')):
        raise ValueError('Invalid candidate provenance')
    operations, records = candidate.get('operations'), candidate.get('rawRecords')
    if (not isinstance(operations, list) or not isinstance(records, list)
            or len(operations) != candidate['inputCount'] or len(records) != candidate['inputCount']):
        raise ValueError('Incomplete candidate accounting')
    if any(not isinstance(o, dict) or not isinstance(o.get('fields'), dict)
           or set(o['fields']) != SOURCE_FIELDS or not isinstance(o.get('DocumentUID'), str)
           or not o['DocumentUID'].strip() or type(o.get('sourceRow')) is not int
           or o['sourceRow'] < 1 for o in operations):
        raise ValueError('Invalid candidate operation')
    if any(not isinstance(r, dict) or not isinstance(r.get('fields'), dict)
           or not isinstance(r.get('projectedFields'), dict) or type(r.get('sourceRow')) is not int
           or r['sourceRow'] < 1 for r in records):
        raise ValueError('Invalid raw candidate record')
    if (len({o['DocumentUID'] for o in operations}) != len(operations)
            or len({o['sourceRow'] for o in operations}) != len(operations)
            or len({r['sourceRow'] for r in records}) != len(records)):
        raise ValueError('Duplicate candidate identity or row')
    raw_records = {r['sourceRow']: r for r in records}
    if set(raw_records) != {o['sourceRow'] for o in operations}:
        raise ValueError('Candidate/raw row set mismatch')
    for operation in operations:
        record = raw_records[operation['sourceRow']]
        if (operation['fields'] != record['projectedFields']
                or operation['fields']['sourceDocumentId'] != record['fields'].get('sourceDocumentId')
                or isinstance(operation['fields']['sourceRowNumber'], bool)
                or operation['fields']['sourceRowNumber'] != operation['sourceRow']):
            raise ValueError('Candidate/raw projection mismatch')
    expected = {o['DocumentUID']: o for o in candidate['operations']}
    raw = {r['sourceRow']: r['fields'] for r in candidate['rawRecords']}
    months = {r['Report month'] for r in rows}
    if report_month:
        months.add(report_month)
    if len(months) != 1:
        raise ValueError('Missing or mixed report months; supply --month for empty reports')
    month = months.pop()
    if not valid_month(month):
        raise ValueError('Invalid report month')
    reportable = {uid for uid, op in expected.items()
                  if classify(op['fields'].get('sourceNextReviewMonth'), month) != 'Later'}
    ids = [r['DocumentUID'] for r in rows]
    if len(ids) != len(set(ids)) or set(ids) != reportable:
        raise ValueError('Missing, duplicated or unexpected report identities')
    mapped = {'Review month': 'sourceNextReviewMonth', 'Custodian': 'sourceCustodian',
              'Document ID': 'sourceDocumentId', 'Title': 'sourceTitle',
              'Source status': 'sourceStatus', 'Risk': 'sourceRisk',
              'Review date raw': 'sourceNextReviewDateRaw', 'Evidence': 'rawSourceRecordRef'}
    routes = {'Authorising officer': 'sourceAuthorisingOfficer',
              'Operational hierarchy': 'sourceExecutiveHierarchy', 'Service director': 'sourceServiceDirector',
              'Service': 'sourceServiceIndex', 'Source comments': 'sourceComments'}
    for row in rows:
        op = expected[row['DocumentUID']]
        fields = op['fields']
        facts = raw[op['sourceRow']]
        if row['Bucket'] != classify(fields.get('sourceNextReviewMonth'), month):
            raise ValueError('Incorrect month bucket')
        for column, source in mapped.items():
            if row[column] != safe_text(fields.get(source)):
                raise ValueError(f'Source mismatch: {column}')
        for column, source in routes.items():
            if row[column] != safe_text(facts.get(source)):
                raise ValueError(f'Route/source mismatch: {column}')
        if row['Source SHA256'] != candidate['sourceSha256'] or not row['Freshness'] or not row['Generated UTC']:
            raise ValueError('Missing or mismatched provenance')
    return {'rows': len(rows), 'uniqueIdentities': len(set(ids)), 'month': month,
            'buckets': dict(Counter(r['Bucket'] for r in rows)), 'allSourceAndRouteFieldsMatch': True, 'catalogueRows': candidate['inputCount'],
            'laterAccounted': candidate['inputCount'] - len(rows)}


def verify_retained(candidate, checkpoint, catalogue, rows):
    """Check every original retained field independently of the native flow."""
    from ppg_source_sync import retention_contract
    from ppg_monthly_report import SOURCE_FIELDS
    contract = retention_contract(candidate, checkpoint, catalogue)
    expected = {r['DocumentUID']:r for r in catalogue if r['DocumentUID'] in contract['retainedUIDs']}
    ids = [r['DocumentUID'] for r in rows]
    if len(ids) != len(set(ids)) or set(ids) != set(expected):
        raise ValueError('Retained identity accounting mismatch')
    for row in rows:
        for key in SOURCE_FIELDS:
            value = expected[row['DocumentUID']].get(key)
            if key == 'sourceRowNumber' and isinstance(value, (int, float)) and not isinstance(value, bool) and int(value) == value:
                value = int(value)
            if row[key] != safe_text(value):
                raise ValueError('Retained original field mismatch: ' + key)
        if row['Accounting'] != 'Retained source absence; current clinical status unresolved; original recorded fields preserved':
            raise ValueError('Retained source absence meaning missing')
    return {'activeSourceRows':len(contract['activeUIDs']), 'retainedAbsentRows':len(rows),
            'totalCatalogueIdentities':len(contract['catalogueUIDs']), 'allRetainedOriginalFieldsMatch':True}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--candidate', type=Path, required=True)
    parser.add_argument('--csv', type=Path, required=True)
    parser.add_argument('--month', help='YYYY-MM; required for an empty report')
    args = parser.parse_args()
    with args.csv.open(newline='', encoding='utf-8-sig') as stream:
        result = verify(json.loads(args.candidate.read_text()), list(csv.DictReader(stream)), args.month)
    print(json.dumps(result, indent=2))
