"""Create-only WHO retained CSV observations; never infer study/bridge admission.

SPDX-License-Identifier: Apache-2.0
"""
import base64
import csv
import hashlib
import io
import json
import re
from scripts.source_assertion_persistence import FIELDS, encode

FORMAT = 'who-retained-csv-observation-v1'


def observations(proof):
    if set(proof) != {'csv_base64', 'sha256', 'manifest'}:
        raise ValueError('Exact retained CSV proof required')
    raw = base64.b64decode(proof['csv_base64'], validate=True)
    if hashlib.sha256(raw).hexdigest() != proof['sha256']:
        raise ValueError('Retained CSV hash differs')
    manifest = proof['manifest']
    if (manifest.get('format') != 'rims-who-ictrp-public-export-v1'
            or manifest.get('query') != 'Cairns'
            or manifest.get('capture_complete') is not True
            or manifest.get('csv_wire_bytes_readback_verified') is not True
            or manifest.get('all_registry_records_complete') is not False
            or manifest.get('canonical_promotion') is not False
            or manifest.get('portal_trial_count') != 13
            or manifest.get('portal_registration_count') != 14):
        raise ValueError('Accepted bounded WHO default-query manifest required')
    reader = csv.DictReader(io.StringIO(raw.decode('utf-8-sig'), newline=''))
    if len(reader.fieldnames or []) != 58 or len(set(reader.fieldnames)) != 58:
        raise ValueError('Complete 58-field CSV required')
    rows = list(reader)
    if len(rows) != 13 or len({r['TrialID'] for r in rows}) != 13:
        raise ValueError('Thirteen unique primary trial representatives required')
    result = {}
    for row in rows:
        ident = row['TrialID']
        if (not re.fullmatch(r'(?:ACTRN[0-9]{14}|NCT[0-9]{8})', ident)
                or set(row) != set(reader.fieldnames)
                or not all(isinstance(v, str) for v in row.values())):
            raise ValueError('Exact primary identifiers and complete string cells required')
        projection = {'format': FORMAT, 'record': row, 'review_state': 'not reviewed',
                      'canonical_admission': False, 'confirmed_relationship': False,
                      'registration_coverage_complete': False}
        provenance = {'format': FORMAT, 'csv_sha256': proof['sha256'],
                      'manifest': manifest, 'primary_id': ident}
        fields = dict(SourceKey='who-ictrp:' + ident, Source='WHO ICTRP',
                      ContextKind='who_primary_trial_observation', SourceID=ident,
                      RelatedID='', SourceURL='https://trialsearch.who.int/Trial2.aspx?TrialID=' + ident,
                      FullSummary=row['Public title'], SourceProjectionJSON=encode(projection),
                      SourceProvenanceJSON=encode(provenance))
        for name, kind in FIELDS.items():
            maximum = 255 if kind == 'Text' else 60000
            if len(fields[name].encode('utf-16-le')) // 2 > maximum:
                raise ValueError('Field capacity exceeded: ' + name)
        result[fields['SourceKey']] = fields
    return result


def prepare(proof, source_key):
    return validate({'format': FORMAT, 'operation': 'create', 'item_id': None,
                     'etag': None, 'before': None, 'proof': proof,
                     'after': observations(proof)[source_key]})


def validate(plan):
    if (set(plan) != {'format', 'operation', 'item_id', 'etag', 'before', 'after', 'proof'}
            or plan['format'] != FORMAT or plan['operation'] != 'create'
            or any(plan[k] is not None for k in ('item_id', 'etag', 'before'))):
        raise ValueError('Create-only WHO observation envelope required')
    fields = plan['after']
    if observations(plan['proof']).get(fields.get('SourceKey')) != fields:
        raise ValueError('Observation differs from exact retained CSV row')
    return plan


def request(plan, current):
    validate(plan)
    if current is not None:
        if current['fields'] == plan['after']:
            return {'outcome': 'unchanged_replay', 'write': None}
        raise ValueError('Existing source identity changed; preserve edits and exclusions')
    title = plan['after']['FullSummary'][:250]
    return {'outcome': 'prepared', 'write': {'method': 'POST', 'path': '/items',
            'headers': {'Content-Type': 'application/json;odata=nometadata'},
            'body': {**plan['after'], 'Title': title}, 'retries': 0, 'redirects': 0}}


def reconcile(plan, current):
    validate(plan)
    return {'outcome': 'candidate_present' if current and current['fields'] == plan['after']
            else 'preimage_present' if current is None else 'conflict', 'retry_allowed': False}
