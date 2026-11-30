"""Verify supplied native fixed-source replay receipts without invoking a flow."""
from __future__ import annotations


def verify(before, after, prior_runs, runs, actions, original_before, original_after):
    """Require one new successful reuse run, exact graph/bindings and file pins."""
    first, last = before['properties'], after['properties']
    if before['name'] != after['name']:
        raise ValueError('Flow identity changed')
    for properties in (first, last):
        if properties['state'] != 'Stopped' or properties.get('flowFailureAlertSubscribed') is not False:
            raise ValueError('Stopped state and actual owner alerts Off required')
    for key in ('definition', 'connectionReferences', 'creator'):
        if first[key] != last[key]:
            raise ValueError('Flow graph, bindings or creator changed')
    for page in (prior_runs, runs):
        if not isinstance(page.get('value'), list) or any('nextlink' in k.lower() for k in page):
            raise ValueError('Complete bounded run history required')
        if len({r['name'] for r in page['value']}) != len(page['value']):
            raise ValueError('Duplicate run identity')
    old = {r['name']: r for r in prior_runs['value']}
    current = {r['name']: r for r in runs['value']}
    if not old.keys() <= current.keys() or len(current) != len(old) + 1:
        raise ValueError('Exactly one new run required')
    for name, run in old.items():
        if current[name]['properties']['status'] != run['properties']['status']:
            raise ValueError('Prior run status changed')
    name = next(iter(current.keys() - old.keys()))
    if current[name]['properties']['status'] != 'Succeeded' or actions['runName'] != name:
        raise ValueError('Successful exact replay run required')
    records = actions['actions']
    by_name = {a['name']: a for a in records}
    if len(by_name) != len(records):
        raise ValueError('Duplicate action identity')
    expected = {'Probe_stage': 'Succeeded', 'Existing_stage': 'Succeeded',
                'Upload_fixed_source': 'Skipped', 'Read_content': 'Succeeded',
                'Metadata_before': 'Succeeded', 'Metadata_after': 'Succeeded',
                'Report_candidate': 'Succeeded'}
    for action, status in expected.items():
        if by_name.get(action, {}).get('properties', {}).get('status') != status:
            raise ValueError('Replay action state differs: ' + action)
    for key in ('bytes', 'sha256', 'uniqueId', 'version', 'etag', 'sourceEditionKey'):
        if original_before[key] != original_after[key]:
            raise ValueError('Original bytes or native identity/history changed')
    if any(p.get('metadataStable') is not True for p in (original_before, original_after)):
        raise ValueError('Stable independent byte readback required')
    return dict(replayVerified=True, newRuns=1, uploadSkipped=True,
                originalBytes=original_after['bytes'], sha256=original_after['sha256'],
                originalIdentityAndVersionUnchanged=True, graphAndBindingsUnchanged=True,
                terminalState='Stopped', actualOwnerAlertsOff=True,
                evidenceScope='Supplied native receipts; caller must retain authenticated reads',
                integratedNativeHashingQualified=False, fullSourcingTrackComplete=False)
