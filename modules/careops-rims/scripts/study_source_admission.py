"""Create-only exact ClinicalTrials capture admission to the existing Studies register.

SPDX-License-Identifier: Apache-2.0
"""
import base64
import hashlib
import json
import sys
from scripts.clinicaltrials_source import project, register_fields

FORMAT = 'exact-study-source-admission-v1'


def encode(value):
    return json.dumps(value, ensure_ascii=False, separators=(',', ':'), allow_nan=False).encode()


def material(proof, archive_folder_url):
    if set(proof) != {'raw_base64', 'manifest'}:
        raise ValueError('Complete exact capture proof required')
    raw = base64.b64decode(proof['raw_base64'], validate=True)
    m = proof['manifest']
    if (m.get('complete') is not True or m.get('source') != 'clinicaltrials.gov'
            or m.get('count') != 1 or len(m.get('requested_ids', [])) != 1
            or len(m.get('files', [])) != 1 or len(raw) > 2_000_000):
        raise ValueError('Complete one-study source generation required')
    ident = m['requested_ids'][0]
    row = project(json.loads(raw), ident)
    f = m['files'][0]
    digest = hashlib.sha256(raw).hexdigest()
    if (f.get('name') != ident + '.json' or f.get('http') != 200
            or f.get('source_url') != 'https://clinicaltrials.gov/api/v2/studies/' + ident
            or f.get('bytes') != len(raw) or f.get('sha256') != digest):
        raise ValueError('Exact successful source identity/bytes required')
    if not archive_folder_url.startswith('https://') or archive_folder_url.endswith('/'):
        raise ValueError('Exact existing archive folder URL required')
    # Original raw bytes are embedded verbatim as the response body. Existing
    # JSON Study reader expects this envelope; provenance is kept alongside it.
    data = b'{"requested_id":' + encode(ident) + b',"response":{"statusCode":200,"body":' + raw + b'},"capture_manifest":' + encode(m) + b'}'
    name = 'study-' + ident + '-' + hashlib.sha256(data).hexdigest() + '.json'
    fields = register_fields(row, digest, m['captured_utc'], archive_folder_url + '/' + name)
    fields.update(RegistrySource='ClinicalTrials.gov', RegistryID=ident, RegistrationAsDisplayed=ident)
    if any(len(v.encode('utf-16-le')) // 2 > 60000 for v in fields.values()):
        raise ValueError('Study field capacity exceeded')
    return fields, {'name': name, 'sha256': hashlib.sha256(data).hexdigest(),
                    'bytes': len(data), 'base64': base64.b64encode(data).decode()}


def prepare(proof, archive_folder_url):
    fields, archive = material(proof, archive_folder_url)
    return {'format': FORMAT, 'operation': 'create', 'proof': proof,
            'archive_folder_url': archive_folder_url, 'after': fields, 'archive': archive}


def validate(plan):
    if (set(plan) != {'format', 'operation', 'proof', 'archive_folder_url', 'after', 'archive'}
            or plan['format'] != FORMAT or plan['operation'] != 'create'
            or prepare(plan['proof'], plan['archive_folder_url']) != plan):
        raise ValueError('Create-only exact study plan required')
    return plan


def schema(fields):
    by = {f['InternalName']: f for f in fields}
    text = ('Title', 'SourceKey', 'NCTId', 'SourceURL', 'SourcePayloadSHA256',
            'RegistrySource', 'RegistryID', 'RegistrationAsDisplayed', 'OverallStatus', 'StudyType', 'SourceObservedUTC')
    notes = ('FullStudyTitle', 'OfficialTitle', 'LeadSponsor', 'StartDateSource',
             'CompletionDateSource', 'LastUpdateSource', 'ArchiveFileURL')
    for name in text + notes:
        f = by[name]
        if f.get('ReadOnlyField') or f.get('TypeAsString') != ('Text' if name in text else 'Note'):
            raise ValueError('Writable exact study schema required: ' + name)
        if f.get('TypeAsString') == 'Note' and (f.get('RichText') or f.get('AppendOnly')):
            raise ValueError('Plain replaceable source fields required')
    if by['SourceKey'].get('EnforceUniqueValues') is not True or by['SourceKey'].get('Indexed') is not True:
        raise ValueError('Unique indexed source identity required')
    return {'schema': 'pass'}


if __name__ == '__main__':
    if sys.version_info[:3] != (3, 15, 1):
        raise RuntimeError('Qualified Python 3.15.1 required')
    payload = json.load(sys.stdin)
    if sys.argv[1] == 'validate': result = validate(payload)
    elif sys.argv[1] == 'schema': result = schema(payload)
    else: raise ValueError('Unsupported offline study operation')
    print(json.dumps(result, allow_nan=False))
