"""Merge retained discovery signals without promoting identities or decisions."""
from __future__ import annotations

import hashlib
import json
import os
from urllib.parse import urlsplit

from scripts.ppg_source_discovery import (
    reconcile_rss, reconcile_sitemaps, compare_sitemaps, parse_resource_index, _url,
)

FEED_URL = 'https://www.safetyandquality.gov.au/rss.xml'


def native_feed_snapshot(report):
    """Fingerprint supplied native FeedItem projections; retain raw values.

    Authenticated run/action artifacts must accompany persistence. The returned
    snapshot is independent of run time, so unchanged runs reuse one snapshot;
    their distinct occurrence receipts remain separate.
    """
    if (not isinstance(report, dict) or report.get('kind') != 'ppg-native-rss-observations-v1'
            or report.get('sourceURL') != FEED_URL
            or report.get('sinceFilterApplied') is not False
            or report.get('sourceHistoryComplete') is not False
            or report.get('publicationIdentityAssigned') is not False
            or report.get('checkpointAdvanced') is not False
            or type(report.get('catalogueWrites')) is not int or report['catalogueWrites'] != 0
            or report.get('scheduledOperationEnabled') is not False
            or report.get('clinicalApplicabilityAccepted') is not False
            or any(not isinstance(report.get(k), str) or not 0 < len(report[k]) <= 160
                   for k in ('workflowId', 'runId'))):
        raise ValueError('fixed-feed observation report and false decision flags required')
    items = report.get('items')
    if not isinstance(items, list) or len(items) > 5000:
        raise ValueError('bounded native feed projection required')
    observations, groups = [], {}
    keys = {'id', 'title', 'primaryLink', 'links', 'updatedOn', 'publishDate', 'summary', 'copyright', 'categories'}
    for ordinal, row in enumerate(items):
        if not isinstance(row, dict) or set(row) != keys:
            raise ValueError('complete native FeedItem projection required')
        for key in keys - {'links', 'categories'}:
            if not isinstance(row[key], str) or len(row[key]) > 500000:
                raise ValueError('bounded native feed text required')
        if not row['id'] or not row['title'] or len(row['id']) > 4096:
            raise ValueError('native GUID and title required')
        for key in ('links', 'categories'):
            if (not isinstance(row[key], list) or len(row[key]) > 1000
                    or any(not isinstance(x, str) or len(x) > 8192 for x in row[key])):
                raise ValueError('bounded native feed arrays required')
        url = _url(row['primaryLink'], ['https://www.safetyandquality.gov.au'])
        for link in row['links']:
            _url(link, ['https://www.safetyandquality.gov.au'])
        fingerprint = hashlib.sha256(json.dumps(row, ensure_ascii=False, sort_keys=True,
                         separators=(',', ':'), allow_nan=False).encode()).hexdigest()
        observations.append({'ordinal': ordinal, 'feedGUID': row['id'], **url,
                             'projectionSHA256': fingerprint, 'raw': row})
        groups.setdefault(row['id'], []).append(fingerprint)
    encoded = json.dumps({'sourceURL': FEED_URL, 'method': 'native-FeedItem-canonical-JSON-v1',
                          'items': items}, ensure_ascii=False, sort_keys=True,
                          separators=(',', ':'), allow_nan=False).encode()
    if len(encoded) > 5 * 1024 * 1024:
        raise ValueError('native feed byte limit exceeded')
    return {'kind': 'ppg-rss-projection-snapshot-v1', 'sourceURL': FEED_URL,
            'snapshotKey': hashlib.sha256(encoded).hexdigest(), 'observations': observations,
            'itemCount': len(items), 'GUIDGroups': [{'feedGUID': key, 'occurrences': len(hashes),
                'conflictingProjections': len(set(hashes)) > 1} for key, hashes in sorted(groups.items())],
            'fingerprintRepresentation': 'complete native FeedItem canonical JSON, not raw RSS XML',
            'nativeProvenanceAuthenticated': False, 'sourceHistoryComplete': False,
            'publicationIdentityAssigned': False, 'checkpointAdvanced': False,
            'clinicalApplicabilityAccepted': False}


def reconcile(current, previous, allowed_origins, path_terms):
    """Consume exact source bytes, retaining all source/occurrence provenance.

    Missing feed items, failed maps and absent index links are observations,
    never withdrawal decisions. Stable literal URL keys only merge discovery
    leads; they do not assign publication, edition or local PPG identity.
    """
    if not isinstance(current, dict) or set(current) != {'rss', 'sitemap', 'indexes'}:
        raise ValueError('exact current RSS/sitemap/index snapshot required')
    if previous is not None and (not isinstance(previous, dict) or set(previous) != set(current)):
        raise ValueError('matching prior snapshot contract required')
    rss = current['rss']; maps = current['sitemap']
    old_rss = previous['rss'] if previous else None
    old_maps = previous['sitemap'] if previous else maps
    if old_rss and old_rss['sourceURL'] != rss['sourceURL']:
        raise ValueError('same-feed comparison required')
    if old_maps['sourceURL'] != maps['sourceURL']:
        raise ValueError('same-index comparison required')
    feed = reconcile_rss(old_rss['raw'] if old_rss else None, rss['raw'], rss['sourceURL'], allowed_origins)
    inventory = reconcile_sitemaps(maps['raw'], maps['children'], maps['sourceURL'], allowed_origins)
    delta = compare_sitemaps(old_maps['raw'], old_maps['children'], maps['raw'], maps['children'],
                            maps['sourceURL'], allowed_origins, path_terms)
    if not previous:
        delta['baselineSupplied'] = False
        delta['declaredScopeInventoryComparable'] = False
        for row in delta['comparisons']: row['status'] = 'baseline-not-supplied'
    else:
        delta['baselineSupplied'] = True
    indexes = current['indexes']
    if not isinstance(indexes, list) or len(indexes) > 16:
        raise ValueError('bounded explicit authoritative index captures required')
    if len({r['sourceURL'] for r in indexes}) != len(indexes):
        raise ValueError('duplicate authoritative index input')
    index_results, failures = [], []
    for row in indexes:
        try:
            result = parse_resource_index(row['raw'], row['sourceURL'], allowed_origins, row['expectedTitle'])
        except ValueError as exc:
            failures.append({'sourceURL': row['sourceURL'], 'reason': str(exc)})
        else:
            index_results.append(result)
    selected = lambda url: any(term in urlsplit(url).path.lower() for term in path_terms)
    merged = {}

    def retain(url, channel, source_url, digest, ordinal, payload):
        if not selected(url): return
        key = hashlib.sha256(url.encode()).hexdigest()
        row = merged.setdefault(url, {'fetchURL': url, 'discoveryKey': key, 'occurrences': []})
        occurrence = {'channel': channel, 'sourceURL': source_url, 'sourceSHA256': digest,
                      'ordinal': ordinal, 'observation': payload}
        occurrence['occurrenceKey'] = hashlib.sha256(json.dumps(occurrence, sort_keys=True,
                    ensure_ascii=False, separators=(',', ':')).encode()).hexdigest()
        row['occurrences'].append(occurrence)

    for item in feed['current']['items']:
        retain(item['fetchURL'], 'rss', rss['sourceURL'], feed['current']['sourceSHA256'], item['ordinal'], item)
    for item in inventory['observations']:
        for occurrence in item['occurrences']:
            retain(item['fetchURL'], 'sitemap', occurrence['discoveredIn'], occurrence['discoverySHA256'],
                   occurrence['ordinal'], occurrence)
    for index in index_results:
        for item in index['links']:
            if item['status'] == 'allowed-link-observation':
                retain(item['fetchURL'], 'authoritative-index', index['sourceURL'], index['sourceSHA256'],
                       item['ordinal'], item)
    rows = []
    for url, row in sorted(merged.items()):
        row['channels'] = sorted({o['channel'] for o in row['occurrences']})
        row['signalState'] = 'needs-authoritative-verification'
        rows.append(row)
    inputs = [{'sourceURL': rss['sourceURL'], 'sha256': feed['current']['sourceSHA256']},
              {'sourceURL': maps['sourceURL'], 'sha256': inventory['index']['sourceSHA256']}]
    inputs += [{'sourceURL': c['sourceURL'], 'sha256': c['sourceSHA256']} for c in inventory['children']]
    inputs += [{'sourceURL': row['sourceURL'], 'sha256': hashlib.sha256(row['raw']).hexdigest()} for row in indexes]
    snapshot_key = hashlib.sha256(json.dumps({'inputs': sorted(inputs, key=lambda x:x['sourceURL']),
        'pathTerms': path_terms, 'method': 'ppg-discovery-merge-v1'}, sort_keys=True,
        separators=(',', ':')).encode()).hexdigest()
    report = {'kind': 'ppg-discovery-merge-v1', 'snapshotKey': snapshot_key,
            'scope': {'pathTerms': path_terms, 'literalURLKeysOnly': True}, 'inputs': inputs,
            'rss': feed, 'sitemap': inventory, 'sitemapDelta': delta,
            'authoritativeIndexes': index_results, 'indexFailures': failures,
            'leads': rows, 'uniqueLeadCount': len(rows),
            'leadOccurrenceCount': sum(len(r['occurrences']) for r in rows),
            'allDeclaredSitemapChildrenParsed': inventory['allDeclaredChildrenParsed'],
            'authoritativeIndexPaginationComplete': False,
            'publicationIdentityAssigned': False, 'editionInferred': False,
            'catalogueCoverageComplete': False, 'removalDecisionsAllowed': False,
            'checkpointAdvanced': False, 'sourceWrites': False,
            'clinicalApplicabilityAccepted': False}
    # snapshotKey identifies the current source inputs, not this entire
    # reconciliation: prior inputs and validation results can differ. Bind
    # the complete report separately before a consumer treats it as a receipt.
    report['reconciliationKey'] = hashlib.sha256(json.dumps(
        report, sort_keys=True, ensure_ascii=False, separators=(',', ':'),
        allow_nan=False).encode('utf-8')).hexdigest()
    return report


def main(argv=None):
    import argparse
    from pathlib import Path
    from scripts.ppg_acquisition_handoff import read_json
    parser = argparse.ArgumentParser(description='Prepare a canonical native RSS projection snapshot; no network or native writes.')
    parser.add_argument('--native-feed-report', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    snapshot = native_feed_snapshot(read_json(args.native_feed_report))
    data = json.dumps(snapshot, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
    fd = os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, 'wb') as stream: stream.write(data)
    print(json.dumps({'output': str(args.output), 'snapshotKey': snapshot['snapshotKey'],
                      'items': snapshot['itemCount'], 'nativeWrites': 0,
                      'nativeProvenanceAuthenticated': False, 'checkpointAdvanced': False}))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
