# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Build a private, reviewed registry-to-RIMS link index from pinned observations.

The tool makes no network or tenant calls. It validates source identity and
preserves the reviewer's stated relationship; it cannot certify the review or
establish local participation, site authorisation or an approval decision.
"""
from __future__ import annotations

import argparse
from datetime import datetime
from hashlib import sha256
from html import escape
import json
from pathlib import Path
from urllib.parse import quote, urlencode, urlsplit


def _digest(data):
    return sha256(data).hexdigest()


def _url(value):
    if not isinstance(value, str) or len(value) > 2048 or value != value.strip():
        raise ValueError('A bounded HTTPS link is required')
    u = urlsplit(value)
    if u.scheme != 'https' or not u.hostname or u.username or u.password or u.fragment:
        raise ValueError('An HTTPS link without credentials or fragment is required')
    return value


def _unique(rows, key):
    result = {}
    for row in rows:
        value = row.get(key)
        if not isinstance(value, str) or not value or value in result:
            raise ValueError(f'Missing or duplicate {key}')
        result[value] = row
    return result


def build(packet, pilot, dora, studies, candidates, forms, anzctr_html):
    """Resolve explicit reviews to exact observed rows; never decide a match."""
    if packet.get('schema') != 'careops.registry-rims-review/1':
        raise ValueError('Unsupported review packet')
    if packet.get('reviewScope') != 'source identity and stated relationship only':
        raise ValueError('Review scope must exclude local authorisation')
    reviewer = packet.get('reviewer')
    if not isinstance(reviewer, str) or not reviewer.strip():
        raise ValueError('A review attribution is required')
    reviewed_at = packet.get('reviewedAt')
    try:
        if datetime.fromisoformat(reviewed_at.replace('Z', '+00:00')).utcoffset() is None:
            raise ValueError('Review time needs a timezone')
    except (AttributeError, TypeError, ValueError) as exc:
        raise ValueError('Review time needs a valid timezone') from exc

    pilot_rows = pilot['item']['data']['results']
    registry = {}
    for row in pilot_rows:
        key = row.get('RegistrySourceID')
        if not isinstance(key, str) or not key:
            raise ValueError('Missing registry source identity')
        group = registry.setdefault(key, {'name': row.get('ARCRName'), 'abbr': row.get('ARCRAbbreviation')})
        if (group['name'], group['abbr']) != (row.get('ARCRName'), row.get('ARCRAbbreviation')):
            raise ValueError('Inconsistent registry identity across sites')
    activity = _unique(dora['value'], 'DORAActivityKey')
    study = _unique(studies['value'], 'SourceKey')
    candidate_index = {}
    for row in candidates['candidates']:
        key = (row.get('resourceId'), str(row.get('sourceRow')))
        if key in candidate_index:
            raise ValueError('Duplicate DoRA candidate source row')
        candidate_index[key] = row
    display, origins = {}, set()
    for item in forms['lists']:
        matches = [f for f in item['forms'] if f['FormType'] == 4]
        if item['kind'] in display or len(matches) != 1:
            raise ValueError('An unambiguous observed RIMS display form is required')
        form = matches[0]
        relative = form.get('ServerRelativeUrl', '')
        observed = urlsplit(_url(form.get('__metadata', {}).get('id')))
        if (not relative.startswith('/personal/') or not observed.hostname.endswith('.sharepoint.com')
                or f"lists(guid'{item['id']}')" not in observed.path.lower()):
            raise ValueError('Observed form and list identity differ')
        origin = observed.scheme + '://' + observed.netloc
        origins.add(origin)
        display[item['kind']] = origin + quote(relative, safe='/')
    if set(display) != {'dora', 'anzctr'} or len(origins) != 1:
        raise ValueError('Both observed RIMS display forms are required')

    result, seen = [], set()
    for review in packet.get('reviews', []):
        required = {'registryKey', 'kind', 'rimsKey', 'rimsItemId', 'relation', 'basis'}
        if not isinstance(review, dict) or set(review) != required:
            raise ValueError('Review fields differ from the source-only contract')
        key, kind, target = review['registryKey'], review['kind'], review['rimsKey']
        if key not in registry or not isinstance(review['basis'], str) or not review['basis'].strip():
            raise ValueError('Unknown registry or missing review basis')
        identity = (key, kind, target)
        if identity in seen:
            raise ValueError('Duplicate reviewed relationship')
        seen.add(identity)
        if type(review['rimsItemId']) is not int or review['rimsItemId'] <= 0:
            raise ValueError('An exact RIMS item ID is required')
        if kind == 'dora':
            if review['relation'] not in {'registry_itself', 'programme_includes_registry', 'study_uses_registry_data'}:
                raise ValueError('Unsupported DoRA relationship')
            row = activity.get(target)
            if not row or row.get('Id') != review['rimsItemId']:
                raise ValueError('DoRA target identity is absent or changed')
            resource, number = row.get('DORAResourceID'), row.get('DORARecordID')
            # SharePoint Number fields can serialize an integer as 54.0.
            # Reject fractional or non-finite identities rather than rounding.
            if (isinstance(number, bool) or not isinstance(number, (int, float))
                    or not 0 < number < 2**53 or int(number) != number):
                raise ValueError('DoRA row identity must be a positive integer')
            number = int(number)
            candidate = candidate_index.get((resource, str(number)))
            expected_key = f'dora-activity:{resource}:{number}'
            if (target != expected_key or not candidate or key.rsplit('-', 1)[-1] not in candidate['registryCandidates']
                    or candidate['title'] != row.get('Full_x0020_Project_x0020_Title')
                    or candidate['description'] != row.get('Project_x0020_Description')
                    or candidate['projectId'] != row.get('Project_x0020_ID')):
                raise ValueError('DoRA source evidence differs from the RIMS row or candidate')
            query = urlencode({'resource_id': resource, 'filters': json.dumps({'_id': number}, separators=(',', ':'))})
            source = 'https://www.data.qld.gov.au/api/3/action/datastore_search?' + query
        elif kind == 'anzctr':
            if review['relation'] != 'registry_study':
                raise ValueError('Unsupported ANZCTR relationship')
            row = study.get(target)
            if not row or row.get('Id') != review['rimsItemId']:
                raise ValueError('Study target identity is absent or changed')
            reg_id, abbr = row.get('RegistryID'), registry[key]['abbr']
            if (not isinstance(reg_id, str) or target != 'anzctr:' + reg_id
                    or not isinstance(abbr, str) or not abbr
                    or abbr.casefold() not in str(row.get('FullStudyTitle', '')).casefold()
                    or reg_id.casefold() not in anzctr_html.casefold()
                    or abbr.casefold() not in anzctr_html.casefold()):
                raise ValueError('ANZCTR evidence does not identify the selected study and registry')
            source = _url(row.get('SourceURL'))
            if urlsplit(source).hostname != 'www.anzctr.org.au':
                raise ValueError('ANZCTR source host differs')
        else:
            raise ValueError('Unsupported RIMS source')
        result.append({**review, 'registryName': registry[key]['name'],
                       'linkScope': 'registry',
                       'rimsUrl': _url(display[kind] + '?' + urlencode({'ID': review['rimsItemId']})),
                       'sourceUrl': _url(source), 'reviewedAt': reviewed_at,
                       'reviewer': reviewer, 'reviewStatus': 'source_match_reviewed',
                       'localSiteAuthorisation': 'not assessed'})
    if not result:
        raise ValueError('At least one explicit reviewed relationship is required')
    return {'schema': 'careops.registry-rims-links/1', 'scope': packet['reviewScope'],
            'warning': 'A research match does not establish participation or local site authorisation.',
            'links': sorted(result, key=lambda x: (x['registryKey'], x['kind'], x['rimsKey']))}


def logical_rows(result, evidence_sha256):
    """Prepare typed source values, not a qualified SharePoint connector payload."""
    output, seen = [], set()
    for link in result['links']:
        identity = [link['registryKey'], link['kind'], link['rimsKey']]
        key = _digest(json.dumps(identity, ensure_ascii=False, separators=(',', ':')).encode())
        if key in seen:
            raise ValueError('Duplicate relationship key')
        seen.add(key)
        evidence_key = 'candidates' if link['kind'] == 'dora' else 'anzctr'
        evidence = evidence_sha256.get(evidence_key)
        if not isinstance(evidence, str) or len(evidence) != 64 or any(c not in '0123456789abcdef' for c in evidence):
            raise ValueError('Pinned source-evidence hash is required')
        output.append({'Title': link['registryName'], 'LinkKey': key, 'RegistrySourceID': link['registryKey'],
                       'SourceKind': link['kind'], 'RIMSKey': link['rimsKey'], 'RIMSItemLink': link['rimsUrl'],
                       'SourceLink': link['sourceUrl'], 'Relationship': link['relation'], 'ReviewBasis': link['basis'],
                       'ReviewAt': link['reviewedAt'], 'ReviewBy': link['reviewer'], 'EvidenceSHA256': evidence,
                       'RecordState': 'source_reviewed'})
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('packet', 'pilot', 'dora', 'studies', 'candidates', 'forms', 'anzctr'):
        parser.add_argument('--' + arg, required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    raw = {name: getattr(args, name).read_bytes() for name in ('pilot', 'dora', 'studies', 'candidates', 'forms', 'anzctr')}
    packet_bytes = args.packet.read_bytes()
    packet = json.loads(packet_bytes)
    if packet.get('sha256') != {key: _digest(value) for key, value in raw.items()}:
        raise ValueError('Observed evidence bytes do not match the review packet')
    values = {k: json.loads(v) for k, v in raw.items() if k != 'anzctr'}
    result = build(packet, **values, anzctr_html=raw['anzctr'].decode('utf-8'))
    result['evidenceSha256'] = packet['sha256']
    result['reviewPacketSha256'] = _digest(packet_bytes)
    rows = logical_rows(result, packet['sha256'])
    if args.output.resolve().is_relative_to(Path(__file__).resolve().parents[1]):
        raise ValueError('Private link output must be outside the source checkout')
    args.output.mkdir(parents=True, exist_ok=False, mode=0o700)
    (args.output / 'links.json').write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    (args.output / 'logical-rows.json').write_text(json.dumps(rows, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    rows = []
    for x in result['links']:
        rows.append('<tr><td>' + escape(x['registryName']) + '</td><td>' + escape(x['kind'].upper())
                    + '</td><td>' + escape(x['relation'].replace('_', ' ')) + '</td><td><a href="'
                    + escape(x['rimsUrl'], quote=True) + '">RIMS item ' + str(x['rimsItemId'])
                    + '</a> · <a href="' + escape(x['sourceUrl'], quote=True) + '">source</a></td><td>'
                    + escape(x['basis']) + '</td></tr>')
    page = ('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
            '<title>Registry research evidence links</title><style>body{font:1rem system-ui;margin:2rem;max-width:75rem}'
            'table{border-collapse:collapse}th,td{border:1px solid #777;padding:.5rem;text-align:left;vertical-align:top}'
            'a{color:#0645ad}@media(max-width:40rem){table{display:block;overflow-x:auto}}</style>'
            '<h1>Registry research evidence links</h1><p>Source identities reviewed on '
            + escape(packet['reviewedAt']) + '. A research match does not establish local site authorisation or current participation. '
            'RIMS records are on a separately permissioned site; access has not been tested for other users.</p>'
            '<table><thead><tr><th>Registry</th><th>Source</th><th>Relationship</th><th>Links</th><th>Review basis</th></tr></thead><tbody>'
            + ''.join(rows) + '</tbody></table></html>')
    (args.output / 'index.html').write_text(page, encoding='utf-8')
    print(json.dumps({'links': len(result['links']), 'output': str(args.output), 'nativeWrites': 0}))


if __name__ == '__main__':
    main()
