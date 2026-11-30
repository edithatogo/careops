# SPDX-License-Identifier: Apache-2.0
"""Retain exact ROR organisation records referenced by accepted source IDs.

CLI preparation only; no fuzzy name matching or institutional attribution.
"""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
from urllib.request import Request, urlopen

API = 'https://api.ror.org/v2/organizations/'


def reference_candidates(records, reference):
    """Exact normalised labels suggest ROR candidates; never assign a local ID."""
    from scripts.organisation_enrichment import _norm
    if not reference.get('version') or not isinstance(reference.get('units'), list):
        raise ValueError('Versioned existing organisation reference required')
    index = {}
    for row in records:
        for name in row.get('names', []):
            label = name.get('value')
            if isinstance(label, str) and _norm(label):
                index.setdefault(_norm(label), {})[row['id']] = row
    candidates = []
    for unit in reference['units']:
        matches = {}
        for label in [unit['OrganisationName'], *unit.get('Aliases', [])]:
            for identity, row in index.get(_norm(label), {}).items():
                matches.setdefault(identity, {'record': row, 'labels': []})['labels'].append(label)
        candidates.append({'OrganisationKey': unit['OrganisationKey'],
            'ReferenceVersion': reference['version'], 'state': 'candidate' if matches else 'unmatched',
            'matches': [{'RORId': identity, 'matched_labels': sorted(set(entry['labels'])),
                         'raw_record': entry['record']} for identity, entry in sorted(matches.items())],
            'identity_assignment': False})
    return candidates


def from_release(archive, metadata, ids, reference=None):
    """Select exact records from an already retained full release, without HTTP.

    The complete ZIP remains bronze; this derived reference is silver. Reuse the
    publisher-checksum/CRC/count verifier rather than downloading per-ID copies.
    """
    from zipfile import ZipFile
    from scripts.verify_ror_release_archive import verify
    if (not ids or len(ids) != len(set(ids))
            or any(not isinstance(i, str) or not re.fullmatch(r'https://ror.org/[0-9a-z]{9}', i) for i in ids)):
        raise ValueError('Nonempty unique exact ROR URLs required')
    receipt = verify(archive, metadata)
    with ZipFile(archive) as z:
        name = next(n for n in z.namelist() if n.endswith('.json'))
        with z.open(name) as stream:
            records = json.load(stream)
    wanted = set(ids)
    selected = {r['id']: r for r in records if r['id'] in wanted}
    if set(selected) != wanted:
        raise ValueError('Requested ROR identity absent from retained release')
    return {'raw_records': selected,
            'organisations': [project(selected[i], i) for i in sorted(selected)],
            'release': receipt, 'requested_ids': sorted(ids),
            'local_reference_candidates': reference_candidates(records, reference) if reference else [],
            'source': 'retained_official_release', 'provider_requests': 0}


def project(record, ror_id):
    if not re.fullmatch(r'https://ror.org/[0-9a-z]{9}', ror_id) or record.get('id') != ror_id:
        raise ValueError('Exact source ROR identity required')
    displays = [n['value'] for n in record['names'] if 'ror_display' in n['types']]
    if len(displays) != 1:
        raise ValueError('One source-designated display name required')
    return {'SourceKey': 'ror:' + ror_id.rsplit('/', 1)[1], 'RORId': ror_id,
            'Name': displays[0], 'Status': record.get('status'),
            'Types': record.get('types'), 'Names': record['names'],
            'Locations': record.get('locations'), 'Relationships': record.get('relationships'),
            'SourceVersion': record.get('admin'), 'SourceURL': ror_id}


def capture(ids, output: Path):
    if not ids or len(ids) != len(set(ids)) or any(
            not re.fullmatch(r'https://ror.org/[0-9a-z]{9}', i) for i in ids):
        raise ValueError('Nonempty unique exact ROR URLs required')
    output.mkdir(parents=True, exist_ok=False)
    manifest = {'source': 'ror', 'source_api': API, 'scope': 'exact_retained_source_ror_ids',
                'requested_ids': sorted(ids), 'captured_utc': datetime.now(timezone.utc).isoformat(),
                'files': []}
    rows = []
    for identity in sorted(ids):
        short_id = identity.rsplit('/', 1)[1]
        with urlopen(Request(API + short_id, headers={'Accept': 'application/json'}), timeout=45) as response:
            raw = response.read()
        name = short_id + '.json'
        (output / name).write_bytes(raw)
        rows.append(project(json.loads(raw), identity))
        manifest['files'].append({'name': name, 'source_url': API + short_id,
            'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw)})
    raw_rows = json.dumps(rows, ensure_ascii=False, indent=2).encode()
    (output / 'organisations.json').write_bytes(raw_rows)
    manifest.update(complete=True, count=len(rows), projection_sha256=hashlib.sha256(raw_rows).hexdigest())
    (output / 'manifest.json').write_text(json.dumps(manifest, indent=2))
    return manifest


def main(argv=None):
    import argparse
    import os
    from scripts.plan_publication_stub_restore import private_output
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--ids-file', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--release-archive', type=Path)
    p.add_argument('--release-metadata', type=Path)
    p.add_argument('--local-reference', type=Path, help='Existing versioned local organisation reference; candidate names only')
    a = p.parse_args(argv)
    os.umask(0o077)
    private_output(a.output, [a.ids_file])
    ids = json.loads(a.ids_file.read_text())['ror_ids']
    if bool(a.release_archive) != bool(a.release_metadata):
        raise ValueError('Retained release archive and official metadata required together')
    if a.local_reference and not a.release_archive:
        raise ValueError('Local reference matching requires the retained full release')
    if a.release_archive:
        result = from_release(a.release_archive, json.loads(a.release_metadata.read_text()), ids,
                              json.loads(a.local_reference.read_text()) if a.local_reference else None)
        a.output.mkdir(parents=True, exist_ok=False)
        raw = json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False).encode()
        (a.output / 'reference.json').write_bytes(raw)
        manifest = {'source': 'ror', 'layer': 'silver', 'complete': True,
                    'scope': 'exact_ids_from_retained_full_release', 'requested_ids': sorted(ids),
                    'release_sha256': result['release']['sha256'], 'provider_requests': 0,
                    'files': [{'name': 'reference.json', 'bytes': len(raw),
                               'sha256': hashlib.sha256(raw).hexdigest()}]}
        (a.output / 'manifest.json').write_text(json.dumps(manifest, indent=2))
        print(json.dumps({'complete': True, 'records': len(ids), 'provider_requests': 0}))
    else:
        result = capture(ids, a.output)
        print(json.dumps({'complete': result['complete'], 'records': result['count']}))


if __name__ == '__main__':
    main()
