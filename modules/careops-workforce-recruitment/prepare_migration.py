"""Prepare reviewed Excel CSV exports for offline migration; never write to a tenant.
Inputs, outputs and identity ledgers may contain restricted records: keep them in the
approved private environment. All counts refer to the normalized export, not the
original workbook. Source mapping and coverage require separate human evidence.
"""
import argparse
import csv
import hashlib
import io
import json
import re
from datetime import date
from decimal import Decimal
from pathlib import Path

from automation.offline_rules import fte_milli
from sync.reconcile import local_key, norm_time

ROOT = Path(__file__).resolve().parent
LEGACY_TABLES = ('reference', 'establishment', 'candidates', 'applications', 'allocations', 'tasks', 'history')
TABLES = (*LEGACY_TABLES, 'clauses')
SCHEMAS = {t['id']: {f['name']: f for f in t['fields']}
           for t in json.loads((ROOT/'reference/list-contract.json').read_text())['lists']
           if t['id'] in (*TABLES, 'offers')}
META = {'SourceRecordRef', 'Disposition', 'Reason'}
ERRORS = {'#REF!', '#VALUE!', '#N/A', '#DIV/0!', '#NUM!', '#NAME?', '#NULL!', '#SPILL!', '#CALC!'}


class ValidationError(ValueError):
    """Error code containing no source values."""


def require(ok, code):
    if not ok:
        raise ValidationError(code)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def json_digest(data):
    return digest(json.dumps(data, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode())


def nonblank(value):
    return isinstance(value, str) and bool(value.strip())


def typed(value, field):
    if value is None or value == '':
        require(not field['required'], 'missing-required-field')
        return None
    kind = field['type']
    if kind == 'Number':
        require(type(value) in (str, int, float) and re.fullmatch(r'-?\d+(?:\.\d+)?', str(value))
                and len(str(value)) <= 32, 'invalid-number')
        number = Decimal(str(value))
        # A decimal string retains exact source precision across export/readback.
        require(number == number.quantize(Decimal(1).scaleb(-field.get('decimals', 0))), 'excess-precision')
        require('min' not in field or number >= field['min'], 'number-below-minimum')
        require('max' not in field or number <= field['max'], 'number-above-maximum')
        return int(number) if field.get('decimals', 0) == 0 else format(number.normalize(), 'f')
    require(nonblank(value) and value not in ERRORS, 'invalid-text-or-excel-error')
    if field['name'] == 'jmow_key' or field.get('relation'):
        return local_key(value)
    if kind == 'DateTime':
        if field.get('dateOnly'):
            parsed = date.fromisoformat(value).isoformat()
            require(parsed == value, 'noncanonical-date')
            return parsed
        return norm_time(value)
    if kind == 'Choice':
        require(value in field['choices'], 'invalid-choice')
    elif kind == 'Text':
        require(len(value) <= field.get('maxLength', 254), 'text-too-long')
    elif kind == 'Note':
        require(len(value.encode('utf-16-le')) // 2 <= 63999, 'note-too-long')
    else:
        raise ValueError('unsupported-type')
    return value


def normalized(table, row):
    fields = SCHEMAS[table]
    require(isinstance(row, dict) and set(row) <= set(fields) | {'Title'}, 'unknown-field')
    record = {name: typed(row.get(name), field) for name, field in fields.items()}
    require('Title' not in row or row['Title'] == record['jmow_key'], 'title-key-mismatch')
    record['Title'] = record['jmow_key']
    for start, end in [('StartDate','EndDate'), ('ContractStart','ContractEnd'),
                       ('ActualStart','ActualEnd'), ('EffectiveFrom','EffectiveTo')]:
        if record.get(start) and record.get(end):
            require(record[start] <= record[end], 'inverted-dates')
    if table == 'allocations':
        require(record['FteMilli'] == fte_milli(record['HoursPerFN'], record['FullTimeHoursPerFN']), 'fte-mismatch')
    if table == 'clauses' and (record['ClauseState'] == 'Approved' or record['ContentDigest'] is not None):
        require(record['ContentDigest'] == digest(record['ClauseText'].encode('utf-8')), 'clause-digest-mismatch')
    return record


def validate_history_and_clauses(records):
    notes = [r['SourceRef'] for r in records['history'].values() if r['EventKind'] == 'Note']
    require(len(notes) == len(set(notes)), 'duplicate-note-source')
    editions, approved = set(), {}
    for r in records.get('clauses', {}).values():
        code = r['ClauseCode'].strip().casefold()
        edition = (code, r['Edition'].strip().casefold())
        require(edition not in editions, 'duplicate-clause-edition')
        editions.add(edition)
        if r['ClauseState'] == 'Approved':
            approved.setdefault(code, []).append((r['EffectiveFrom'], r['EffectiveTo'] or '9999-12-31'))
    for intervals in approved.values():
        ordered = sorted(intervals)
        require(all(a[1] < b[0] for a,b in zip(ordered, ordered[1:])), 'overlapping-approved-clause-editions')


def prepare(folder, manifest):
    receipt = {'tables': {}, 'errors': []}
    records = {}
    ledger = {}
    try:
        require(isinstance(manifest, dict) and type(manifest.get('version')) is int and manifest['version'] in (1, 2), 'invalid-manifest')
        tables = LEGACY_TABLES if manifest['version'] == 1 else TABLES
        require(nonblank(manifest.get('sourceVersion')) and nonblank(manifest.get('mappingReviewRef')), 'missing-provenance')
        scope = manifest['scope']
        require(set(scope) == {'facility','service','year'} and nonblank(scope['facility']) and nonblank(scope['service'])
                and type(scope['year']) is int and 2000 <= scope['year'] <= 2100, 'invalid-scope')
        require(set(manifest['tables']) == set(tables), 'incomplete-table-inventory')
        for table in tables:
            receipt['tables'][table] = counts = dict(input=0, staged=0, held=0, excluded=0)
            rows, provenance = {}, []
            source_refs = set()
            spec = manifest['tables'][table]
            require(type(spec['rows']) is int and 0 <= spec['rows'] <= 5000, 'invalid-row-count')
            # ponytail: bounded batch; partition larger migrations before using this tool.
            with (Path(folder)/(table+'.csv')).open('rb') as f:
                raw = f.read(16*1024*1024+1)
            require(len(raw) <= 16*1024*1024 and digest(raw) == spec['sha256'], 'source-digest-or-size')
            counts['sha256'] = spec['sha256']
            reader = csv.DictReader(io.StringIO(raw.decode('utf-8-sig'), newline=''), strict=True)
            headers = reader.fieldnames or []
            require(len(headers) == len(set(headers)) and META <= set(headers)
                    and set(headers) <= META | set(SCHEMAS[table]), 'invalid-csv-headers')
            require({k for k,f in SCHEMAS[table].items() if f['required']} <= set(headers), 'required-column-missing')
            for line, row in enumerate(reader, 2):
                counts['input'] += 1
                require(counts['input'] <= spec['rows'], 'row-count-mismatch')
                try:
                    require(None not in row and None not in row.values(), 'malformed-csv-row')
                    source_ref, disposition, reason = (row.pop(k) for k in ('SourceRecordRef','Disposition','Reason'))
                    require(nonblank(source_ref) and source_ref not in source_refs, 'missing-or-duplicate-source-reference')
                    source_refs.add(source_ref)
                    require(disposition in ('Stage','Hold','Exclude'), 'invalid-disposition')
                    if disposition != 'Stage':
                        require(nonblank(reason), 'missing-disposition-reason')
                        counts['held' if disposition == 'Hold' else 'excluded'] += 1
                        provenance.append({'sourceRef':source_ref,'disposition':disposition,'reason':reason})
                        continue
                    r = normalized(table,row)
                    key = r['jmow_key']
                    require(key not in rows, 'duplicate-stable-key')
                    for field, attr in [('Facility','facility'),('Service','service'),('ClinicalYear','year')]:
                        require(r.get(field) is None or r[field] == scope[attr], 'outside-scope')
                    rows[key] = r
                    counts['staged'] += 1
                    provenance.append({'sourceRef':source_ref,'disposition':'Stage','key':key})
                except (ValueError, TypeError, KeyError, ArithmeticError) as exc:
                    counts['held'] += 1
                    code = str(exc) if isinstance(exc, ValidationError) else 'row-validation-failed'
                    receipt['errors'].append({'table':table,'recordOrdinal':line-1,'code':code})
            require(counts['input'] == spec['rows'], 'row-count-mismatch')
            records[table] = rows
            ledger[table] = provenance
        for table, rows in records.items():
            for row in rows.values():
                for name, field in SCHEMAS[table].items():
                    relation = field.get('relation')
                    if relation and row.get(name) and row[name] not in records.get(relation, {}):
                        receipt['errors'].append({'table':table,'code':'unresolved-reference'})
                if table == 'allocations':
                    app = records['applications'].get(row['ApplicationKey'])
                    if app and row['CandidateKey'] != app['CandidateKey']:
                        receipt['errors'].append({'table':table,'code':'allocation-candidate-mismatch'})
                    est = records['establishment'].get(row['EstablishmentKey'])
                    if est and (row['TermRef'] != est['TermRef'] or not
                                est['StartDate'] <= row['StartDate'] <= row['EndDate'] <= est['EndDate']):
                        receipt['errors'].append({'table':table,'code':'allocation-establishment-mismatch'})
        validate_history_and_clauses(records)
        require(not receipt['errors'] and not any(c['held'] for c in receipt['tables'].values()), 'unresolved-holds')
        prepared = {table: [rows[key] for key in sorted(rows)] for table, rows in records.items()}
        receipt.update(manifestDigest=json_digest(manifest), recordsDigest=json_digest(prepared), ledgerDigest=json_digest(ledger),
                       manifestVersion=manifest['version'], scope=scope.copy(), sourceVersion=manifest['sourceVersion'])
        return {'status':'Prepared','receipt':receipt,'records':prepared,'ledger':ledger,'manifest':manifest}
    except (OSError, ValueError, TypeError, KeyError, AttributeError, ArithmeticError, csv.Error) as exc:
        # No raw data or values in diagnostics. Input/receipt counts may be partial.
        receipt['reason'] = str(exc) if isinstance(exc, ValidationError) else 'invalid-input-or-unavailable-file'
        return {'status':'Hold','receipt':receipt,'records':{},'ledger':{}}


def reconcile(prepared, observed, *, complete=False):
    """Compare complete, independently exported normalized receiving Lists records."""
    report = {'status':'Hold','tables':{}}
    try:
        require(complete is True and prepared['status'] == 'Prepared', 'incomplete-readback')
        expected = prepared['records']
        require(json_digest(expected) == prepared['receipt']['recordsDigest'], 'staging-digest-mismatch')
        require(json_digest(prepared['ledger']) == prepared['receipt']['ledgerDigest'], 'ledger-digest-mismatch')
        version = prepared['receipt'].get('manifestVersion', 1)
        require(type(version) is int and version in (1,2), 'invalid-manifest-version')
        tables = LEGACY_TABLES if version == 1 else TABLES
        require(set(expected) == set(observed) == set(tables), 'incomplete-readback-tables')
        require(set(prepared['ledger']) == set(prepared['receipt']['tables']) == set(tables), 'incomplete-provenance')
        if version == 2:
            manifest = prepared['manifest']; receipt = prepared['receipt']
            require(json_digest(manifest) == receipt['manifestDigest'] and manifest['version'] == version
                    and manifest['scope'] == receipt['scope'] and manifest['sourceVersion'] == receipt['sourceVersion']
                    and set(manifest['tables']) == set(tables), 'manifest-receipt-mismatch')
        for table in tables:
            entries = prepared['ledger'][table]
            counts = prepared['receipt']['tables'][table]
            staged = [e['key'] for e in entries if e['disposition'] == 'Stage']
            excluded = sum(e['disposition'] == 'Exclude' for e in entries)
            require(len(entries)==len(staged)+excluded and len(entries)==counts['input']
                    and len(staged)==counts['staged'] and excluded==counts['excluded'] and counts['held']==0
                    and sorted(staged)==sorted(r['jmow_key'] for r in expected[table]), 'ledger-count-or-key-mismatch')
            if version==2:
                require(counts['input']==manifest['tables'][table]['rows'] and counts['sha256']==manifest['tables'][table]['sha256'],
                        'manifest-count-or-digest-mismatch')
            maps = []
            for rows in (expected[table], observed[table]):
                require(isinstance(rows,list) and len(rows)<=5000, 'invalid-readback')
                result = {}
                for row in rows:
                    require(isinstance(row,dict) and set(row) == set(SCHEMAS[table]) | {'Title'}, 'incomplete-readback-fields')
                    r = normalized(table,row)
                    k = r['jmow_key']
                    require(k not in result,'duplicate-readback-key')
                    result[k]=r
                maps.append(result)
            a,b=maps
            common=a.keys() & b.keys()
            report['tables'][table] = {'expected':len(a),'observed':len(b), 'missing':len(a.keys()-b.keys()),
                                      'extra':len(b.keys()-a.keys()),'changed':sum(a[k]!=b[k] for k in common)}
        if not any(c['missing'] or c['extra'] or c['changed'] for c in report['tables'].values()):
            report['status']='Matched'
    except (ValueError, TypeError, KeyError, AttributeError, ArithmeticError) as exc:
        report['reason'] = str(exc) if isinstance(exc, ValidationError) else 'invalid-readback'
    return report


def template(folder):
    """Create a fresh blank private staging template, deliberately unapproved."""
    folder = Path(folder)
    folder.mkdir(mode=0o700, exist_ok=False)
    manifest = {'version':2, 'scope':{'facility':'','service':'','year':None},
                'sourceVersion':'','mappingReviewRef':'','tables':{}}
    for table in TABLES:
        path = folder/(table+'.csv')
        with path.open('x',encoding='utf-8',newline='') as f:
            csv.writer(f).writerow(['SourceRecordRef','Disposition','Reason',*SCHEMAS[table]])
        manifest['tables'][table] = {'rows':0,'sha256':digest(path.read_bytes())}
    with (folder/'manifest.json').open('x',encoding='utf-8') as f:
        json.dump(manifest,f,indent=2); f.write('\n')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest='command', required=True)
    blank = commands.add_parser('template'); blank.add_argument('folder',type=Path)
    stage = commands.add_parser('prepare'); stage.add_argument('folder',type=Path); stage.add_argument('manifest',type=Path)
    readback = commands.add_parser('reconcile'); readback.add_argument('prepared',type=Path); readback.add_argument('observed',type=Path)
    readback.add_argument('--complete',action='store_true',help='Explicit attestation of independently established readback coverage')
    for sub in (stage,readback): sub.add_argument('output',type=Path,help='New file within approved restricted storage')
    a=p.parse_args()
    try:
        if a.command=='template':
            template(a.folder); print('Blank template created; not approved for staging'); return 0
        if a.command=='prepare': result=prepare(a.folder,json.loads(a.manifest.read_text(encoding='utf-8')))
        else: result=reconcile(json.loads(a.prepared.read_text(encoding='utf-8')),json.loads(a.observed.read_text(encoding='utf-8')),complete=a.complete)
        with a.output.open('x',encoding='utf-8') as f:
            json.dump(result,f,ensure_ascii=False,indent=2); f.write('\n')
        print(result['status'])
        return 2 if result['status']=='Hold' else 0
    except (OSError, ValueError):
        print('Hold: input or output unavailable or invalid'); return 2


if __name__=='__main__':
    raise SystemExit(main())
