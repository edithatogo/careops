# SPDX-License-Identifier: Apache-2.0
"""Verify a downloaded native ROR release against official metadata (offline)."""
import hashlib
import json
from pathlib import Path
import re
from zipfile import ZipFile


def verify(archive, metadata):
    archive = Path(archive)
    files = metadata.get('files', [])
    if len(files) != 1 or metadata.get('conceptrecid') != '6347574':
        raise ValueError('Exact official ROR release metadata required')
    source = files[0]
    if archive.stat().st_size != source['size']:
        raise ValueError('Native archive size differs from official release')
    md5, sha = hashlib.md5(), hashlib.sha256()
    with archive.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1048576), b''):
            md5.update(chunk); sha.update(chunk)
    if source['checksum'] != 'md5:' + md5.hexdigest():
        raise ValueError('Native archive differs from official checksum')
    with ZipFile(archive) as z:
        if z.testzip() is not None:
            raise ValueError('ZIP CRC verification failed')
        names = [n for n in z.namelist() if n.endswith('.json')]
        if len(names) != 1:
            raise ValueError('One complete JSON-format-of-record file required')
        with z.open(names[0]) as stream:
            records = json.load(stream)
    if not isinstance(records, list) or not records:
        raise ValueError('Nonempty full release required')
    ids = [r.get('id') for r in records]
    if any(not isinstance(i, str) or not re.fullmatch(r'https://ror.org/[a-z0-9]{9}', i) for i in ids) or len(set(ids)) != len(ids):
        raise ValueError('Unique canonical ROR identities required')
    description = metadata.get('metadata', {}).get('description', '')
    count = re.search(r'contains ROR IDs and metadata for ([\d,]+) research organizations', description)
    if not count or int(count[1].replace(',', '')) != len(records):
        raise ValueError('Full record count must reconcile to published release description')
    australian = [r['id'] for r in records if any(
        loc.get('geonames_details', {}).get('country_code') == 'AU'
        for loc in r.get('locations', []))]
    return {'status': 'PASS_COMPLETE_NATIVE_RELEASE', 'record_id': metadata['id'],
            'version_doi': metadata['doi'], 'bytes': archive.stat().st_size,
            'publisher_checksum': source['checksum'], 'sha256': sha.hexdigest(),
            'zip_crc_valid': True, 'all_records': len(records), 'australian_records': len(australian),
            'all_australian_raw_records_retained': True,
            'australian_id_set_sha256': hashlib.sha256('\n'.join(sorted(australian)).encode()).hexdigest(),
            'native_projection_or_regular_updates_inferred': False}
