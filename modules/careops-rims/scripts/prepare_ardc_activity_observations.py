"""Project retained ARDC activities using the accepted generation overlay.

No provider calls, native writes, affiliation decisions or confirmed links.
SPDX-License-Identifier: Apache-2.0
"""
import hashlib
import json
import re
from xml.etree import ElementTree as ET
from scripts.ardc_activities_archive import OAI, RIF, OAI_ID_PREFIX, extract_archive_page
from scripts.ardc_generation_lineage import overlay_verified_lineage


def project_page(raw, *, expected_sha256, generation, archive_folder, filename,
                 manifest_sha256):
    if hashlib.sha256(raw).hexdigest() != expected_sha256:
        raise ValueError('Retained page differs from accepted native reconciliation')
    page = extract_archive_page(raw)
    accepted = {r['id']: r['key'] for r in page['activities']}
    root = ET.fromstring(raw)
    rows = []
    for position, record in enumerate(root.findall('./' + OAI + 'ListRecords/' + OAI + 'record')):
        identity = record.findtext(OAI + 'header/' + OAI + 'identifier', '')
        identity = identity.removeprefix(OAI_ID_PREFIX)
        if identity not in accepted:
            continue
        obj = record.find('./' + OAI + 'metadata/' + RIF + 'registryObjects/' + RIF + 'registryObject')
        activity = obj.find(RIF + 'activity')
        names = activity.findall(RIF + 'name')
        primary = next((n for n in names if n.get('type') == 'primary'), names[0] if names else None)
        title = ' '.join(t.strip() for t in primary.itertext() if t.strip()) if primary is not None else accepted[identity]
        rows.append({'SourceKey': 'ardc-activity:' + identity, 'SourceID': identity,
                     'RegistryKey': accepted[identity], 'Title': title, 'Source': 'ARDC',
                     'ActivityTypeRaw': activity.get('type'),
                     'SourceDatestampRaw': record.findtext(OAI + 'header/' + OAI + 'datestamp'),
                     'RegistryObjectXML': ET.tostring(obj, encoding='unicode'),
                     'SourceArchiveFolder': archive_folder, 'SourcePage': filename,
                     'SourceRecordIndex': position, 'SourcePageSHA256': expected_sha256,
                     'SourceManifestSHA256': manifest_sha256, 'Generation': generation,
                     'AffiliationConfirmed': False, 'BusinessRelationshipConfirmed': False,
                     'CurrentProviderSnapshotVerified': False,
                     'OriginalTransportBytesVerified': False,
                     'PerRecordVersionOrderVerified': False})
    if {r['SourceID']: r['RegistryKey'] for r in rows} != accepted:
        raise ValueError('Activity metadata and accepted identity projection differ')
    return rows


def prepare(baseline, incremental, baseline_raw, incremental_raw, read):
    """Read each accepted page once; retain overlay occurrences and all metadata."""
    lineage = overlay_verified_lineage(baseline, incremental, baseline_raw, incremental_raw)
    selected = {}
    pages = 0
    for label, result, raw_manifest in [('baseline', baseline, baseline_raw),
                                        ('increment', incremental, incremental_raw)]:
        manifest = json.loads(raw_manifest)
        expected = {r['id']: r['key'] for r in result['activities']}
        found = {}
        for page in result['pages']:
            filename = page['file']
            if not isinstance(filename, str) or not re.fullmatch(r'page-[0-9]+\.xml', filename):
                raise ValueError('Accepted checkpoint page filename required')
            rows = project_page(read(label, filename), expected_sha256=page['sha256'],
                                generation=label, archive_folder=manifest['archive_folder'],
                                filename=filename, manifest_sha256=result['manifest_sha256'])
            pages += 1
            for row in rows:
                identity = row['SourceID']
                if identity in found:
                    raise ValueError('Duplicate activity within accepted generation')
                found[identity] = row['RegistryKey']
                prior = selected.get(identity)
                occurrence = {k: row[k] for k in ['Generation', 'SourceArchiveFolder', 'SourcePage',
                              'SourceRecordIndex', 'SourcePageSHA256', 'SourceManifestSHA256',
                              'SourceDatestampRaw']}
                row['RetainedOccurrences'] = ([] if prior is None else prior['RetainedOccurrences']) + [occurrence]
                selected[identity] = row
        if found != expected:
            raise ValueError('Complete generation activity membership differs')
    expected = {r['id']: r['key'] for r in lineage['activities']}
    if {i: r['RegistryKey'] for i, r in selected.items()} != expected:
        raise ValueError('Complete overlay membership differs')
    return {'format': 'rims-ardc-activity-observations-v1', 'records': len(selected),
            'source_pages_verified': pages, 'as_of': lineage['as_of'],
            'baseline_manifest_sha256': lineage['baseline_manifest_sha256'],
            'incremental_manifest_sha256': lineage['incremental_manifest_sha256'],
            'source_xml_serialization': 'namespace-normalized XML; original page hash/index retained',
            'current_provider_snapshot_verified': False, 'confirmed_relationships': 0,
            'downstream_deletions_authorized': False, 'native_admission': False,
            'rows': [selected[i] for i in sorted(selected)]}
